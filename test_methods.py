"""Profile parsing, engine discovery, live edits and a real table engine."""
import json
from pathlib import Path
import select
import subprocess
import tempfile
import time
import unittest

import backend

SRC = Path(__file__).resolve().parent


class Methods(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.profile = self.home / '.config/fcitx5/profile'
        self.profile.parent.mkdir(parents=True)

    def test_sort_and_filter(self):
        self.profile.write_text("""[Groups/0]
Name=First
[Groups/0/Items/0]
Name=other
[Groups/1]
Name=Second
[Groups/1/Items/10]
Name=beta
[Groups/1/Items/2]
Name=alpha
[Groups/1/Items/11]
Name=beta
[Groups/1/Items/12]
Name=missing
[GroupOrder]
0=Second
""")
        entries = [(x, x.title(), '', '', '', 'en', False)
                   for x in ('beta', 'other', 'alpha', 'keyboard-us', 'keyboard-fr')]
        result = backend.catalog(entries, backend.group_methods(self.profile))
        self.assertEqual([(x['id'], x['enabled']) for x in result],
                         [('alpha', True), ('beta', True), ('other', False)])
        self.assertEqual(result[0]['label'], 'en')
        self.assertEqual(backend.catalog([], []), [])

    def test_disabled_provider(self):
        (self.profile.parent / 'config').write_text('[Behavior/DisabledAddons]\n0=mozc\n')
        addons = backend.engine_addons(self.profile.parent, '/usr/share')
        self.assertNotIn('mozc', addons)
        self.assertNotIn('waylandim', addons)
        self.assertNotIn('clipboard', addons)
        self.assertNotIn('cloudpinyin', addons)

    def test_private_controller(self):
        self.profile.write_text((SRC / 'profile').read_text())
        definitions = self.home / '.local/share/fcitx5/inputmethod'
        definitions.mkdir(parents=True)
        example = Path('/usr/share/fcitx5/inputmethod/wbx.conf').read_text()
        (definitions / 'test-local-table.conf').write_text(example)
        tablet = self.home / 'tablet'
        (tablet / '.config/fcitx5').mkdir(parents=True)
        env = dict(HOME=str(self.home), PATH='/usr/bin:/bin', LANG='C.UTF-8',
                   XDG_RUNTIME_DIR=str(self.home), MALIIT_FCITX_HOME=str(tablet))
        with subprocess.Popen(['dbus-run-session', '--', '/usr/bin/python3', '-I', SRC / 'backend.py'],
                              env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, bufsize=0) as p:
            def receive(kind):
                deadline = time.monotonic() + 8
                while time.monotonic() < deadline:
                    if not select.select([p.stdout], [], [], .5)[0]:
                        continue
                    line = p.stdout.readline()
                    self.assertTrue(line, 'worker exited early')
                    message = json.loads(line)
                    if kind in message and (kind != 'candidates' or message[kind]):
                        return message[kind]
                self.fail('No ' + kind)

            def send(**args):
                p.stdin.write((json.dumps(dict(g=1, **args)) + '\n').encode())

            def enabled(items):
                return [x['id'] for x in items if x['enabled']]

            first = receive('methods')
            self.assertEqual(enabled(first), ['pinyin', 'mozc'])
            self.assertIn('test-local-table', [item['id'] for item in first])
            self.assertIn('wbx', [item['id'] for item in first])
            saved = self.profile.read_text().replace('Name=pinyin', 'Name=shuangpin').replace('Name=mozc', 'Name=missing')
            temp = self.profile.with_suffix('.new')
            temp.write_text(saved)
            temp.replace(self.profile)
            self.assertEqual(enabled(receive('methods')), ['shuangpin'])
            send(mode='wbx', sensitive=False)
            send(key=ord('w'))
            self.assertIn('人', receive('candidates'))
            send(mode='keyboard-us', sensitive=False)
        self.assertEqual(self.profile.read_text(), saved)


if __name__ == '__main__':
    unittest.main()
