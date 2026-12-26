"""Exercise the standalone installer only in a disposable home directory."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

src = Path(__file__).resolve().parent


class InstallerTest(unittest.TestCase):
    def test_round_trip(self):
        with tempfile.TemporaryDirectory(prefix='keyboard test ') as tmp:
            home = Path(tmp)
            data = home / 'custom data'
            env = dict(HOME=tmp, PATH='/usr/bin:/bin', XDG_DATA_HOME=str(data),
                       SYSROOT=os.getenv('SYSROOT', ''))

            def run(action, success=True):
                result = subprocess.run([src / 'manage', action], env=env, capture_output=True)
                self.assertEqual(result.returncode == 0, success, result.stderr)

            root = home / '.local/libexec/tablet-maliit-fcitx5'
            entry = data / 'applications/tablet-maliit-fcitx5.desktop'
            run('install')
            self.assertIn(f'Exec="{root}/launch"', entry.read_text())
            self.assertTrue(os.access(root / 'launch', os.X_OK))
            run('install', False)
            run('upgrade')
            other = root / 'unrelated'
            other.write_text('keep')
            run('upgrade', False)
            run('uninstall', False)
            self.assertEqual(other.read_text(), 'keep')
            other.unlink()
            settings = home / '.config/kwinrc'
            settings.parent.mkdir(exist_ok=True)
            settings.write_text(f'[Wayland]\nInputMethod={entry}\n')
            run('uninstall', False)
            settings.unlink()
            profile = data / 'tablet-maliit-fcitx5/profile'
            profile.parent.mkdir()
            profile.write_text('keep')
            run('uninstall')
            self.assertEqual(profile.read_text(), 'keep')
            self.assertFalse(entry.exists())
            self.assertFalse(root.exists())


if __name__ == '__main__':
    unittest.main()
