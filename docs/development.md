# Development

## Compatibility

The tested environment is Debian 13 arm64 with Plasma 6, KWin 6.3.6, Maliit Keyboard 2.3.1, Maliit Framework 2.3.0, Qt 5.15 and Fcitx5 5.1.12. Other package versions, layouts and compositors may need changes.

The picker uses conversion engines reported by Fcitx5. It includes user-installed definitions and main table dictionaries. The touch layout stays English QWERTY. Hardware keyboard layouts, per-engine preferences and the currently active method in another Fcitx5 session are separate. Engines requiring additional frontends or custom controls may need further integration.

## How conversion works

The launcher runs the system `maliit-keyboard` with a user-local QML overlay. A Qt extension sends explicit composition requests to a Python worker over pipes. The worker runs Fcitx5 on a private D-Bus session with only selected add-ons. Fcitx5 returns preedit text, candidates and commits to Maliit. English stays in Maliit. If the worker exits, the panel returns to English.

## Installation and data locations { #storage }

The installer adapts the installed Maliit QML for the current user. It leaves system files and KWin settings alone.

| Purpose | Location |
| --- | --- |
| Launcher and extension | `~/.local/libexec/tablet-maliit-fcitx5` |
| Virtual keyboard registration | `$XDG_DATA_HOME/applications/tablet-maliit-fcitx5.desktop` |
| Private profile and learned text | `$XDG_DATA_HOME/tablet-maliit-fcitx5` |

`XDG_DATA_HOME` defaults to `~/.local/share`. The directory names are retained for compatibility with existing installations. Keep the private profile out of reports.

## Verification

Start with the [source dependencies](guide.md#install) and install all three [example engine packages](guide.md#engines).

The following tests use temporary homes. The GUI checks run nested KWin under Xvfb in landscape or portrait with panel activation forced for simulated clicks. They print a temporary directory containing test screenshots and logs. The optional app tests open disposable profiles, and browser checks use a loopback page. Run on a test machine where starting the listed apps is appropriate.

```sh
sudo apt install libime-bin xvfb xauth python3-xlib python3-pyqt6 qt6-wayland
./build out
/usr/bin/python3 -I test_install.py
/usr/bin/python3 -I test_dictionary.py
/usr/bin/python3 -m unittest -v test_methods
./test-session out
PORTRAIT=1 TEST_TABLE=1 ./test-session out
# Optional, select the installed apps to check
TEST_APPS="kitty dolphin firefox brave" ./test-session out
```

| Check | Observed in nested KWin |
| --- | --- |
| Both orientations | Large and compact layouts, persistent size across restart, switching back to large |
| Method discovery | Open the picker, select Mozc, save a new group order and commit 人 with Wubi |
| Qt 6 text fields | Candidate tap, Backspace, 你好カナかな, English, password bypass, Ctrl+C/B and switching back to Fcitx5 |
| Firefox ESR and Brave | 你好カナ in an HTML textarea and literal ASCII in a password field |
| Kitty | 你好 and raw control bytes for Ctrl+C/B, Esc, Tab and the four arrows |
| Dolphin | 你好 in the location bar, checked visually in `dolphin-commit.png` |

For a manual check, [try your installed methods](guide.md#checks) in an editable field. The automated tests cannot establish touch latency or how a specific device responds to rotation or a change in physical keyboard availability.

## Documentation

Edit the Markdown files in `docs/`. Keep images in `docs/screenshots/` and register new pages in `zensical.toml`. From the repository root, create a virtual environment and preview changes locally.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-docs.txt
.venv/bin/zensical serve
```

Open the local address printed by Zensical. Stop the server with Ctrl+C. Run `.venv/bin/zensical build --clean --strict` to check links and headings before pushing. GitHub Actions builds the same site from `main` and deploys `_site/` to GitHub Pages. Keep generated files out of Git.

## Releases

See the [release instructions](https://github.com/DickyChant/maliit-fcitx5/blob/main/packaging/README.md) for building, checking and publishing a preview release.
