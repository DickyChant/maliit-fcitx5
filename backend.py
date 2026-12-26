#!/usr/bin/python3
"""Fcitx5 input context for the Maliit QML extension, on a private bus."""
import json
import os
from pathlib import Path
import subprocess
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
METHODS = ('keyboard-us', 'pinyin', 'mozc')


def send(**data):
    print(json.dumps(data, ensure_ascii=False), flush=True)


class Context:
    def __init__(self, bus, owner):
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

    def reset(self, generation, mode, sensitive):
        if self.ic:
            self.match.remove()
            self.ic.DestroyIC()
            self.ic = None
        self.generation = generation
        if mode == 'keyboard-us':
            return
        path, _ = self.im.CreateInputContext([('program', 'maliit-keyboard')])
        self.ic = dbus.Interface(self.bus.get_object(self.owner, path), IC)
        self.match = self.bus.add_signal_receiver(
            self.signal, dbus_interface=IC, path=path, bus_name=self.owner,
            member_keyword='member')
        self.ic.SetCapability(CAPS | (SENSITIVE if sensitive else 0))
        self.ic.FocusIn()
        self.controller.SetCurrentIM(mode)
        if self.controller.CurrentInputMethod() != mode:
            raise RuntimeError('Fcitx5 input method unavailable')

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
            if data['mode'] not in METHODS:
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
    env = dict(os.environ, HOME=str(root))
    for key in ('DISPLAY', 'WAYLAND_DISPLAY', 'WAYLAND_SOCKET', 'XDG_DATA_HOME',
                'XDG_CACHE_HOME', 'XDG_CONFIG_HOME', 'QT_WAYLAND_SHELL_INTEGRATION'):
        env.pop(key, None)
    with subprocess.Popen(['/usr/bin/fcitx5', '--keep', '--disable=all',
                           '--enable=dbus,dbusfrontend,keyboard,punctuation,pinyin,mozc'],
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
            context = Context(bus, owner)
            GLib.io_add_watch(0, GLib.IO_IN | GLib.IO_HUP, context.receive)
            bus.watch_name_owner(NAME, lambda current: loop.quit() if current != owner else None)
            send(ready=True)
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
