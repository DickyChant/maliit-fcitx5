"""Optional tests on an isolated virtual display, invoked by session_client."""
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, HTTPServer
import os
from pathlib import Path
import subprocess
from threading import Thread
from urllib.parse import unquote

from Xlib import X, XK
from Xlib.ext import xtest

home = Path.home()


@contextmanager
def program(label, command, **env):
    with (home / (label + '.log')).open('wb') as log:
        process = subprocess.Popen(command, env=dict(os.environ, **env),
                                   stdout=log, stderr=subprocess.STDOUT)
        try:
            yield process
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()


class Page(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        if self.path == '/':
            page = b"""<!doctype html><meta charset="utf-8">
            <textarea autofocus style="width:95%;height:180px;font-size:32px"
              oninput="fetch('/text/'+encodeURIComponent(this.value))"></textarea>
            <input type="password" autocomplete="new-password"
              oninput="if(this.value==='nihao ') fetch('/literal')">
            <script>fetch('/ready')</script>"""
            self.send_response(200)
            self.send_header('Content-Type', 'text/html')
            self.end_headers()
            self.wfile.write(page)
        else:
            if self.path == '/literal':
                self.server.literal = True
            if self.path == '/ready':
                self.server.ready = True
            if self.path.startswith('/text/'):
                self.server.values.add(unquote(self.path[6:]))
            self.send_response(204)
            self.end_headers()


def run(names, x, wait, snap, click, typeword, force):
    def hotkey(*symbols):
        keys = [x.keysym_to_keycode(XK.string_to_keysym(s)) for s in symbols]
        for code in keys:
            xtest.fake_input(x, X.KeyPress, code)
        for code in reversed(keys):
            xtest.fake_input(x, X.KeyRelease, code)
        x.sync()
        wait(500)

    def type_sample(label):
        force()
        wait(1300)
        snap(label + '-start')
        click(90, 540, 700)
        typeword('nihao')
        snap(label + '-preedit')
        click(702, 814, 750)
        snap(label + '-commit')

    failures = []
    for name in names:
        wait(900)
        print('Testing', name)
        if name == 'kitty':
            raw = home / 'raw'
            command = ['kitty', '--config', 'NONE', '-o', 'linux_display_server=wayland',
                       '-o', 'shell_integration=disabled', '/usr/bin/python3', '-c',
                       'import shutil,sys,tty,os;os.chdir(os.environ["HOME"]);tty.setraw(0);'
                       'shutil.copyfileobj(sys.stdin.buffer.raw,open("raw","wb",buffering=0))']
            with program(name, command):
                for _ in range(100):
                    if raw.exists():
                        break
                    wait(100)
                type_sample(name)
                for left in [959, 1040, 1115, 1170, 1225, 1280, 1333, 1390]:
                    click(left, 541)
                data = raw.read_bytes() if raw.exists() else b''
                print('kitty bytes', data)
                if data != '你好'.encode() + b'\x03\x02\x1b\t\x1b[D\x1b[A\x1b[B\x1b[C':
                    failures.append(name)
        elif name == 'dolphin':
            with program(name, ['dolphin', str(home)]):
                wait(4000)
                hotkey('Control_L', 'l')
                hotkey('Control_L', 'a')
                type_sample(name)
                print('Inspect dolphin-commit.png for 你好 in the location field')
        elif name in ('firefox', 'brave'):
            with HTTPServer(('127.0.0.1', 0), Page) as server:
                server.ready = server.literal = False
                server.values = set()
                url = f'http://127.0.0.1:{server.server_port}/'
                if name == 'firefox':
                    profile = home / 'ff'
                    profile.mkdir()
                    command = ['firefox-esr', '--no-remote', '--profile', str(profile), url]
                else:
                    command = ['brave-browser', '--ozone-platform=wayland', '--enable-wayland-ime',
                               '--wayland-text-input-version=3', '--no-first-run',
                               '--no-default-browser-check', '--disable-background-networking',
                               '--user-data-dir=' + str(home / 'brave'), url]
                thread = Thread(target=server.serve_forever, daemon=True)
                thread.start()
                try:
                    with program(name, command, MOZ_ENABLE_WAYLAND='1') as process:
                        for _ in range(200):
                            if server.ready or process.poll() is not None:
                                break
                            wait(100)
                        wait(1800)
                        type_sample(name)
                        click(149, 540, 900)
                        typeword('kana')
                        click(1383, 541, 500)
                        click(1350, 817, 700)
                        snap(name + '-kana')
                        hotkey('Tab')
                        type_sample(name + '-protected')
                        print(name, 'kana:', '你好カナ' in server.values,
                              'literal password sample:', server.literal)
                        if not {'你好', '你好カナ'} <= server.values or not server.literal:
                            failures.append(name)
                        print(name, 'committed 你好:', '你好' in server.values)
                finally:
                    server.shutdown()
                    thread.join()
        else:
            raise ValueError(name)
    if failures:
        raise SystemExit('Failed: ' + ', '.join(failures))
