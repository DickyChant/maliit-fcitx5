#!/usr/bin/python3
"""Fcitx5 input context for the Maliit QML extension, on a private bus."""
import configparser
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import sys
import time

import dbus
from dbus.mainloop.glib import DBusGMainLoop
from gi.repository import GLib

NAME = 'org.fcitx.Fcitx5'
IC = 'org.fcitx.Fcitx.InputContext1'
# Preedit, FormattedPreedit, ClientSideInputPanel. No surrounding text.
CAPS = 2 | 16 | (1 << 39)
SENSITIVE = 1 << 36
NATIVE = 'keyboard-us'


def read_ini(path):
    conf = configparser.ConfigParser(interpolation=None, strict=False, delimiters=('=',))
    try:
        conf.read(path, encoding='utf-8')
    except (configparser.Error, UnicodeError):
        return None
    return conf


def group_methods(path):
    """The first entry in GroupOrder is Fcitx5's last saved active group."""
    profile = read_ini(path)
    if profile is None:
        return None
    groups = [s for s in profile if re.fullmatch(r'Groups/\d+', s)]
    if not groups:
        return []
    current = profile.get('GroupOrder', '0', fallback='')
    group = next((s for s in groups if profile[s].get('Name') == current), groups[0])
    items = [s for s in profile if re.fullmatch(group + r'/Items/\d+', s)]
    return [profile[s].get('Name') for s in sorted(items, key=lambda s: int(s.split('/')[-1]))]


def data_directories(staging):
    """Let Fcitx see user-installed descriptors without inheriting desktop learning."""
    dirs = os.environ.get('XDG_DATA_DIRS') or '/usr/local/share:/usr/share'
    data = Path(os.getenv('XDG_DATA_HOME') or Path.home() / '.local/share') / 'fcitx5'
    if not data.is_absolute():
        return dirs
    target = Path(staging) / 'fcitx5'
    for directory, pattern in [('addon', '*.conf'), ('inputmethod', '*.conf'),
                               ('table', '*.main.dict')]:
        for item in (data / directory).glob(pattern):
            if item.is_file():
                (target / directory).mkdir(parents=True, exist_ok=True)
                (target / directory / item.name).symlink_to(item)
    return f'{staging}:{dirs}' if target.exists() else dirs


def engine_addons(config_dir, dirs):
    """Enable input method providers and required modules, never extra frontends."""
    addons = {}
    for base in dirs.split(':'):
        if not Path(base).is_absolute():
            continue
        for path in (Path(base) / 'fcitx5/addon').glob('*.conf'):
            if path.stem not in addons and re.fullmatch(r'[a-zA-Z0-9_.+-]+', path.stem):
                conf = read_ini(path)
                if conf and 'Addon' in conf:
                    addons[path.stem] = conf
    settings = read_ini(config_dir / 'config') or {}
    disabled = set(settings['Behavior/DisabledAddons'].values()) if 'Behavior/DisabledAddons' in settings else set()
    enabled = set(settings['Behavior/EnabledAddons'].values()) if 'Behavior/EnabledAddons' in settings else set()
    allow = {'dbus', 'dbusfrontend', 'keyboard'}

    def include(name):
        if name in allow or name in disabled or name not in addons:
            return
        info = addons[name]
        if info['Addon'].get('Category') not in ('Module', 'InputMethod'):
            return
        if info['Addon'].get('Enabled', 'True').lower() == 'false' and name not in enabled:
            return
        allow.add(name)
        if 'Addon/Dependencies' in info:
            for dependency in info['Addon/Dependencies'].values():
                include(dependency.split(':')[0])

    for name, conf in addons.items():
        if conf['Addon'].get('Category') == 'InputMethod':
            include(name)
    return sorted(allow)


def catalog(entries, order):
    # XKB layouts need a physical keycode map. This view uses native Maliit keys.
    engines = {}
    for ident, name, local, icon, label, language, configurable in entries:
        ident = str(ident)
        if not ident or ident.startswith('keyboard-'):
            continue
        title = str(name or local or ident)
        engines[ident] = dict(id=ident, name=title, label=str(label or language[:2] or title[:2]),
                              space=str(local or title))
    active = list(dict.fromkeys(key for key in order if key in engines))
    extra = sorted(engines.keys() - set(active), key=lambda key: engines[key]['name'].casefold())
    return [dict(engines[key], enabled=key in active) for key in active + extra]


def send(**data):
    print(json.dumps(data, ensure_ascii=False), flush=True)


class Context:
    def __init__(self, bus, owner, profile):
        self.bus = bus
        self.owner = owner
        self.controller = dbus.Interface(bus.get_object(owner, '/controller'),
                                         'org.fcitx.Fcitx.Controller1')
        self.im = dbus.Interface(bus.get_object(owner, '/org/freedesktop/portal/inputmethod'),
                                 'org.fcitx.Fcitx.InputMethod1')
        self.generation = -1
        self.ic = None
        self.buffer = b''
        self.match = None
        self.profile = profile
        self.methods = []
        self.unavailable = set()
        self.entries = list(self.controller.AvailableInputMethods())
        self.ids = {item['id'] for item in catalog(self.entries, [])}
        # Register the available engines on the private bus only. Fcitx5
        # rejects SetCurrentIM for engines outside its current group.
        group = self.controller.CurrentInputMethodGroup()
        items = [(name, '') for name in [NATIVE] + sorted(self.ids)]
        self.controller.SetInputMethodGroupInfo(group, 'us', items)
        self.profile_stamp = None

    def refresh(self, initial=False):
        try:
            stat = self.profile.stat()
            stamp = (stat.st_ino, stat.st_size, stat.st_mtime_ns)
        except OSError:
            stamp = ()
        if stamp == self.profile_stamp and not initial:
            return True
        order = group_methods(self.profile)
        if order is None and not initial:
            return True
        self.profile_stamp = stamp
        methods = [item for item in catalog(self.entries, order or [])
                   if item['id'] not in self.unavailable]
        if initial or self.methods != methods:
            self.methods = methods
            send(ready=True, methods=methods)
        return True

    def reset(self, generation, mode, sensitive):
        if self.ic:
            self.match.remove()
            self.ic.DestroyIC()
            self.ic = None
        self.generation = generation
        if mode == NATIVE:
            return
        path, _ = self.im.CreateInputContext([('program', 'maliit-keyboard')])
        self.ic = dbus.Interface(self.bus.get_object(self.owner, path), IC)
        self.match = self.bus.add_signal_receiver(
            self.signal, dbus_interface=IC, path=path, bus_name=self.owner,
            member_keyword='member')
        self.ic.SetCapability(CAPS | (SENSITIVE if sensitive else 0))
        self.ic.FocusIn()
        try:
            self.controller.SetCurrentIM(mode)
            if self.controller.CurrentInputMethod() == mode:
                return
        except dbus.DBusException:
            pass
        self.unavailable.add(mode)
        self.reset(generation, NATIVE, True)
        self.refresh(initial=True)

    def signal(self, *args, member):
        if member == 'UpdateClientSideUI':
            send(g=self.generation, candidates=[str(x[1]).strip() for x in args[4]],
                 selected=int(args[5]), prev=bool(args[7]), next=bool(args[8]))
        elif member == 'UpdateFormattedPreedit':
            text = ''.join(str(part[0]) for part in args[0])
            send(g=self.generation, preedit=text, cursor=int(args[1]))
        elif member == 'CommitString':
            send(g=self.generation, commit=str(args[0]))

    def request(self, data):
        generation = data['g']
        if 'mode' in data:
            if data['mode'] != NATIVE and data['mode'] not in self.ids:
                raise ValueError('Unknown mode')
            self.reset(generation, data['mode'], data.get('sensitive', True))
        elif self.ic and generation == self.generation:
            if 'choose' in data:
                self.ic.SelectCandidate(data['choose'])
            elif 'page' in data:
                (self.ic.NextPage if data['page'] > 0 else self.ic.PrevPage)()
            else:
                key = data['key']
                def pressed(handled):
                    if not handled:
                        send(g=generation, fallback=key)
                self.ic.ProcessKeyEvent(key, 0, 0, False, 0,
                                        reply_handler=pressed, error_handler=fail)
                self.ic.ProcessKeyEvent(key, 0, 0, True, 0,
                                        reply_handler=lambda _: None, error_handler=fail)

    def receive(self, fd, _):
        try:
            block = os.read(fd, 16384)
            if not block:
                loop.quit()
                return False
            self.buffer += block
            while b'\n' in self.buffer:
                line, self.buffer = self.buffer.split(b'\n', 1)
                self.request(json.loads(line))
            return True
        except Exception as exc:
            fail(exc)
            return False


def fail(exc):
    # Neither diagnostics nor the journal should include typed text.
    print('Fcitx5 bridge stopped:', type(exc).__name__, file=sys.stderr)
    loop.quit()


def main():
    DBusGMainLoop(set_as_default=True)
    bus = dbus.SessionBus()
    if bus.name_has_owner(NAME):
        raise RuntimeError('Expected an empty private bus')
    root = Path(os.environ['MALIIT_FCITX_HOME'])
    config = Path(os.getenv('MALIIT_FCITX_DESKTOP_CONFIG') or Path.home() / '.config/fcitx5')
    with tempfile.TemporaryDirectory(prefix='maliit-engines-') as staging:
        dirs = data_directories(staging)
        run_engine(bus, config, root, dirs)


def run_engine(bus, config, root, dirs):
    addons = engine_addons(config, dirs)
    env = dict(os.environ, HOME=str(root), XDG_DATA_DIRS=dirs)
    for key in ('DISPLAY', 'WAYLAND_DISPLAY', 'WAYLAND_SOCKET', 'XDG_DATA_HOME',
                'XDG_CACHE_HOME', 'XDG_CONFIG_HOME', 'QT_WAYLAND_SHELL_INTEGRATION'):
        env.pop(key, None)
    with subprocess.Popen(['/usr/bin/fcitx5', '--keep', '--disable=all',
                           '--enable=' + ','.join(addons)],
                          env=env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                          stderr=subprocess.DEVNULL) as child:
        try:
            for _ in range(100):
                if bus.name_has_owner(NAME):
                    break
                if child.poll() is not None:
                    raise RuntimeError('Fcitx5 failed to start')
                time.sleep(.03)
            owner = bus.get_name_owner(NAME)
            context = Context(bus, owner, config / 'profile')
            GLib.io_add_watch(0, GLib.IO_IN | GLib.IO_HUP, context.receive)
            bus.watch_name_owner(NAME, lambda current: loop.quit() if current != owner else None)
            context.refresh(initial=True)
            GLib.timeout_add_seconds(2, context.refresh)
            loop.run()
        finally:
            if child.poll() is None:
                child.terminate()
                try:
                    child.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    child.kill()


if __name__ == '__main__':
    loop = GLib.MainLoop()
    main()
