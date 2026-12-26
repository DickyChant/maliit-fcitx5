# Maliit with Fcitx5

[![Pages](https://github.com/DickyChant/maliit-fcitx5/actions/workflows/pages.yml/badge.svg)](https://dickychant.github.io/maliit-fcitx5/)
[![Release build](https://github.com/DickyChant/maliit-fcitx5/actions/workflows/release.yml/badge.svg)](https://github.com/DickyChant/maliit-fcitx5/actions/workflows/release.yml)
[![Preview 0.1.0](https://img.shields.io/badge/preview-v0.1.0-215ece)](CHANGELOG.md)
[![Tested on Debian 13 arm64](https://img.shields.io/badge/Debian_13-arm64-a80030)](#verification)
[![Plasma 6 Wayland](https://img.shields.io/badge/Plasma_6-Wayland-176d98)](#install-for-your-user)
[![License GPL-3.0-or-later](https://img.shields.io/badge/license-GPL--3.0--or--later-40516a)](LICENSE)

Use Fcitx5 input methods on the Maliit touch keyboard in KDE Plasma Wayland. Switch languages, select candidates and convert kana above the keys. The keyboard follows your saved Fcitx5 group.

[Project page](https://dickychant.github.io/maliit-fcitx5/) · [User guide](https://dickychant.github.io/maliit-fcitx5/guide.html) · [Releases](https://github.com/DickyChant/maliit-fcitx5/releases)

**Experimental preview** for Debian 13 with Plasma 6. Tested on arm64 with Maliit Keyboard 2.3.1, Maliit Framework 2.3.0, Qt 5.15, Fcitx5 5.1.12 and KWin 6.3.6. Other layouts, package versions and compositors may need changes.

![Pinyin suggestions for nihao in a Qt field](screenshots/pinyin.png)

## Input methods

**EN** always uses Maliit's English QWERTY layout. The next two shortcuts follow the first available conversion engines in your last saved Fcitx5 group. Tap **…** between words to see all available engines. The picker lists enabled methods first, followed by additional installed engines. Selecting an extra method temporarily gives it a shortcut.

![Input method picker](screenshots/methods.png)

- To change the shortcuts, reorder your desktop group in Fcitx5 and save. The bridge checks the saved profile about every two seconds. It never writes to the desktop group.
- Restart the keyboard after installing or removing engine packages, changing add-on settings or adding custom tables. Select a different virtual keyboard and switch back.
- The picker uses Fcitx5's reported conversion methods, including user-installed definitions and main table dictionaries. It skips hardware keyboard layouts. The keyboard does not mirror desktop engine settings or the currently selected desktop engine. Some engines require features unavailable in the private session.
- If you have no saved group, use **…** to choose an installed method. English remains available if no engine loads.

## Choose a size

Tap **Compact** in the top row to make more room for the app. Tap **Larger** to restore the taller keys. The keyboard remembers this setting across restarts. The size button and shortcuts give way to candidates while choosing a word.

On the 1429 × 857 test display, the large keyboard occupied 362 pixels and the compact keyboard occupied 276 pixels. On the 857 × 1429 portrait display, the heights were 462 and 360 pixels.

[See compact mode](screenshots/compact.png) · [See portrait mode](screenshots/portrait.png)

## Try it

Select **Maliit with Fcitx5** in Plasma's Virtual Keyboard settings after installing. Tap an editable field with a finger. A mouse click alone may leave the panel hidden.

| Tap | Then try | Result |
| --- | --- | --- |
| EN | Type normally | Maliit's English layout |
| 拼 | Type `nihao`, tap 你好 or press Space | 你好 |
| あ | Type `kana`, tap かな, then Enter | かな |
| あ | Type `kana`, tap カナ, then Enter | カナ |
| あ | Type `nihonn`, press Space, choose 日本, then Enter if needed | 日本 |

Use the kana buttons **before committing** the word. They send Mozc's F6 and F7 conversions. On a physical keyboard with desktop Mozc active, use F6 for hiragana and F7 for katakana while composing. Swipe the candidate row horizontally or use its page buttons. The row also provides Esc, Tab and arrows, plus Ctrl+C and Ctrl+B on wider screens.

![Converting kana to katakana before committing](screenshots/katakana.png)

## Install for your user

Start from Plasma Wayland and note your current virtual keyboard. Choose one installation method. Run the per-user step without sudo.

### Debian 13 arm64 package

If you have the preview package, verify it against the release checksums and run the following commands.

```sh
sudo apt install ./maliit-fcitx5_0.1.0_arm64.deb
maliit-fcitx5 install
```

For other commands below, use `maliit-fcitx5` in place of `./manage` and `maliit-fcitx5-share-pinyin` in place of `./share-pinyin`.

### From source

```sh
sudo apt install git g++ qtbase5-dev qtbase5-dev-tools qtdeclarative5-dev qtwayland5 \
  maliit-framework-dev maliit-keyboard fcitx5 \
  python3-dbus python3-gi dbus-daemon desktop-file-utils libkf6config-bin fonts-noto-cjk
git clone https://github.com/DickyChant/maliit-fcitx5.git
cd maliit-fcitx5
./manage install
```

### Activate

Install the input methods you want. For the examples and tests use `sudo apt install fcitx5-pinyin fcitx5-mozc fcitx5-table`. Configure them in desktop Fcitx5.

Open **System Settings → Keyboard → Virtual Keyboard**, choose **Maliit with Fcitx5** and apply. Enable the virtual keyboard in Plasma if it is disabled. KWin can run one Wayland input method at a time. Select **Fcitx 5** again for your usual desktop input method. This project leaves hardware detection and automatic switching to Plasma or your own scripts. No particular detachable keyboard, privileged input helper or background switching service is required.

The installer uses a Qt 5 extension and builds a local view from the installed Maliit QML. It writes to `~/.local/libexec/tablet-maliit-fcitx5` and registers `tablet-maliit-fcitx5.desktop` under your XDG data directory. It leaves system files and your KWin settings alone. An incompatible QML template stops the build.

### Update or remove

Select another virtual keyboard first. For a source installation, use `git pull --ff-only` and `./manage upgrade`. For the Debian package, run `maliit-fcitx5 upgrade` after updating the package and `maliit-fcitx5 uninstall` before removing it. Run `./manage uninstall` to remove the launcher, extension and desktop entry. These commands check the installed file manifest and refuse to replace unmanaged or modified installations. The learning profile is retained. If you enabled shared dictionaries, run `./share-pinyin remove` to remove their links and snapshots.

## Optional Pinyin dictionaries

The desktop and tablet have separate writable profiles. Install `libime-bin` for the following commands. Run them as your regular user. Each engine picks up changes when it next starts.

* To share a curated list, create a UTF-8 file outside the project. Use one line per word, with apostrophes between syllables and a final zero. For example, `猫云键盘 mao'yun'jian'pan 0`. Run `./share-pinyin install ~/words.txt` to compile it as an extra dictionary for both profiles. Re-run the command after editing the list.
* To share saved learned words, run `./share-pinyin sync`. This takes a local snapshot of each saved Pinyin `user.dict` and adds it to the other profile. Run it again to refresh. Newly learned words may still be in memory when an engine is running. A missing source clears its previous snapshot.
* Run `./share-pinyin remove` to disconnect both kinds of sharing. Words learned independently by either engine may remain in its own dictionary.

Snapshots may contain personal words. They stay under the private profile's `shared-pinyin` directory. Neither command merges histories, writes to the original dictionaries or synchronizes Mozc data. Sharing is off by default.

## How it works and where it can fail

The launcher runs the system `maliit-keyboard` with a user-local QML overlay. A Qt extension sends explicit composition requests to a Python worker over pipes. The worker runs Fcitx5 on a private D-Bus session with only selected add-ons. Fcitx5 returns preedit text, candidates and commits to Maliit. English stays in Maliit. If the worker exits, the panel returns to English.

* Input requires the app's native Wayland text-input support. Try a plain Qt editor first. For Brave the tested launch flags were `--ozone-platform=wayland --enable-wayland-ime --wayland-text-input-version=3`. Firefox was tested with `MOZ_ENABLE_WAYLAND=1`.
* The bridge checks Maliit's hidden-text flag before sending keys and applying replies. Missing or hidden field metadata blocks conversion. Disabling autocomplete alone still permits explicit conversion with Fcitx5's sensitive flag. The bridge sends no surrounding text. Correct privacy hints depend on the app and compositor. Terminals may leave prompts unmarked. Use EN for secrets.
* Maliit maps terminals and several other purposes to a generic custom type. In that layout the shortcut buttons send Ctrl+C, Ctrl+B, Esc and Tab as control characters. Other apps may handle them differently.
* The private tablet profile lives in `$XDG_DATA_HOME/tablet-maliit-fcitx5` (normally `~/.local/share/tablet-maliit-fcitx5`). It can contain learned text. Keep it out of bug reports.
* If the language buttons stay disabled, check the packages, the field type and the selected keyboard. If a package update breaks the panel, switch back to the previous input method and run the upgrade command.

## Verification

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
| Qt 6 text fields | Candidate tap, Backspace, 你好カナかな, English, password bypass, Ctrl+C/B and return to desktop Fcitx5 |
| Firefox ESR and Brave | 你好カナ in an HTML textarea and literal ASCII in a password field |
| Kitty | 你好 and raw control bytes for Ctrl+C/B, Esc, Tab and the four arrows |
| Dolphin | 你好 in the location bar, checked visually in `dolphin-commit.png` |

For a hardware check, tap a blank document, try the three languages, rotate the tablet, and check panel visibility after attaching a physical keyboard. The automated suite cannot establish touch latency, rotation or individual devices' docking behavior.

## Project maintenance

GitHub Actions builds [the documentation](docs/) from `main`. Run `python3 docs/build.py out-site` to preview the site in a new directory. The [release instructions](packaging/README.md) cover package builds, verification and release drafts.

## Related work and license

The archived [fcitx-maliit](https://github.com/fcitx/fcitx-maliit) integrated an earlier Fcitx generation with Maliit. This implementation targets Fcitx5 and the Qt 5 Maliit keyboard, with an in-keyboard candidate row and explicit kana conversion. [fcitx5-osk](https://github.com/fortime/fcitx5-osk) is another approach with a separate on-screen keyboard.

Built on [Maliit Keyboard](https://github.com/maliit/keyboard), [Maliit Framework](https://github.com/maliit/framework), [Fcitx5](https://github.com/fcitx/fcitx5), [Chinese Addons](https://github.com/fcitx/fcitx5-chinese-addons) and [Mozc](https://github.com/google/mozc).

This bridge is licensed under the [GNU GPL version 3 or later](LICENSE). The installed dependencies retain their own licenses. Generated copies of system QML and compiled binaries are excluded from this source tree.
