"""Test with synthetic dictionaries and two fresh Fcitx5 processes."""
import json
from pathlib import Path
import shutil
import signal
import subprocess
import tempfile
import time
import unittest

src = Path(__file__).resolve().parent


def query(home, env, keys, word):
    profile = home / '.config/fcitx5/profile'
    profile.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src / 'profile', profile)
    config = dict(env, HOME=str(home), MALIIT_FCITX_HOME=str(home))
    with subprocess.Popen(['dbus-run-session', '--', '/usr/bin/python3', '-I', src / 'backend.py'],
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE, env=config, text=True) as p:
        assert json.loads(p.stdout.readline())['ready']
        p.stdin.write(json.dumps({'g': 1, 'mode': 'pinyin', 'sensitive': False}) + '\n')
        p.stdin.flush()
        # Extra dictionaries are loaded asynchronously on first activation.
        time.sleep(1)
        for key in keys:
            p.stdin.write(json.dumps({'g': 1, 'key': ord(key)}) + '\n')
        p.stdin.flush()
        # Bound the wait even if the tested engine never offers the phrase.
        def timeout(*_):
            raise TimeoutError(word)
        previous = signal.signal(signal.SIGALRM, timeout)
        signal.alarm(8)
        try:
            complete = False
            for line in p.stdout:
                reply = json.loads(line)
                if "preedit" in reply:
                    complete = reply["preedit"].replace(" ", "") == keys
                if complete and word in reply.get("candidates", []):
                    return
            raise AssertionError(word)
        finally:
            signal.alarm(0)
            signal.signal(signal.SIGALRM, previous)


class DictionaryTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.env = dict(HOME=str(self.home), PATH='/usr/bin:/bin', LANG='C.UTF-8',
                        XDG_RUNTIME_DIR=str(self.home))
        self.maliit = self.home / '.local/share/tablet-maliit-fcitx5'
        self.words = self.home / 'words.txt'
        self.words.write_text("猫云键盘 mao'yun'jian'pan 0\n")

    def share(self, *args, success=True):
        result = subprocess.run([src / 'share-pinyin', *args], env=self.env,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(result.returncode == 0, success, result.stderr)
        return result.stdout.decode()

    def test_no_saved_dictionaries(self):
        output = self.share('sync')
        self.assertIn('No saved regular Fcitx5 dictionary.', output)
        self.assertIn('No saved Maliit dictionary.', output)
        self.assertFalse(list(self.home.rglob('*.dict')))

    def test_shared(self):
        self.share('install', self.words)
        for home in (self.home, self.maliit):
            query(home, self.env, 'maoyunjianpan', '猫云键盘')
        self.share('remove')
        self.assertFalse(list(self.home.rglob('maliit-fcitx5-*.dict')))

    def test_snapshot(self):
        originals = {}
        for home, phrase in [(self.home, "猫云键盘 mao'yun'jian'pan 0"),
                             (self.maliit, "绿猫键盘 lv'mao'jian'pan 0")]:
            path = home / '.local/share/fcitx5/pinyin/user.dict'
            path.parent.mkdir(parents=True)
            self.words.write_text(phrase + '\n')
            subprocess.run(['libime_pinyindict', self.words, path], check=True)
            originals[path] = path.read_bytes()
        self.share('sync')
        self.share('sync')
        self.share('remove')
        for path, original in originals.items():
            self.assertEqual(path.read_bytes(), original)
        self.share('sync')
        query(self.maliit, self.env, 'maoyunjianpan', '猫云键盘')
        query(self.home, self.env, 'lvmaojianpan', '绿猫键盘')

    def test_refuse_collision(self):
        path = self.home / '.local/share/fcitx5/pinyin/dictionaries/maliit-fcitx5-shared.dict'
        path.parent.mkdir(parents=True)
        path.write_bytes(b'existing')
        self.share('install', self.words, success=False)
        self.share('remove', success=False)
        self.assertEqual(path.read_bytes(), b'existing')


if __name__ == '__main__':
    unittest.main()
