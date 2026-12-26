# Maliit with Fcitx5

[![Pages](https://github.com/DickyChant/maliit-fcitx5/actions/workflows/pages.yml/badge.svg)](https://dickychant.github.io/maliit-fcitx5/)
[![Release build](https://github.com/DickyChant/maliit-fcitx5/actions/workflows/release.yml/badge.svg)](https://github.com/DickyChant/maliit-fcitx5/actions/workflows/release.yml)
[![Preview 0.1.0](https://img.shields.io/badge/preview-v0.1.0-215ece)](https://github.com/DickyChant/maliit-fcitx5/releases/tag/v0.1.0)
[![Tested on Debian 13 arm64](https://img.shields.io/badge/Debian_13-arm64-a80030)](#verification)
[![Plasma 6 Wayland](https://img.shields.io/badge/Plasma_6-Wayland-176d98)](#install-for-your-user)
[![License GPL-3.0-or-later](https://img.shields.io/badge/license-GPL--3.0--or--later-40516a)](LICENSE)

Use Fcitx5 input methods on the Maliit on-screen keyboard in KDE Plasma Wayland. Choose candidates, convert kana and switch languages above the keys. You can start with an installed engine or use your existing Fcitx5 group.

[Project page](https://dickychant.github.io/maliit-fcitx5/) · [User guide](https://dickychant.github.io/maliit-fcitx5/guide.html) · [Troubleshooting](https://dickychant.github.io/maliit-fcitx5/troubleshooting.html) · [Releases](https://github.com/DickyChant/maliit-fcitx5/releases)

![Pinyin suggestions for nihao in a Qt field](docs/screenshots/pinyin.png)

## Install for your user

**Experimental preview** tested on Debian 13 arm64 with Plasma 6, Maliit Keyboard 2.3.1 and Fcitx5 5.1.12. Other package versions and compositors may need changes.

1. [Download the Debian 13 package for amd64 or arm64](https://github.com/DickyChant/maliit-fcitx5/releases/tag/v0.1.0) and follow the [installation steps](docs/guide.md#from-a-debian-package), or [build from source](docs/guide.md#from-source). Run the per-user installer without `sudo`.
2. Install the Fcitx5 engines you want. For example, `fcitx5-pinyin` and `fcitx5-mozc` provide Chinese Pinyin and Japanese input on Debian.
3. Open **System Settings → Keyboard → Virtual Keyboard**, select **Maliit with Fcitx5** and apply. Tap a text field with a finger.

KWin runs one Wayland input method at a time. Save your previous selection so you can switch back.

## Input methods

**EN** uses Maliit’s English QWERTY layout. Tap **…** between words to choose an available conversion engine. If you have a saved Fcitx5 group, the first two available engines get shortcuts. Restart the keyboard after installing new engines.

| Method | Try it | Result |
| --- | --- | --- |
| 拼 Pinyin | Type `nihao` and press Space | 你好 |
| あ Mozc | Type `kana` and tap かな, then Enter | かな |
| あ Mozc | Type `kana` and tap カナ, then Enter | カナ |

[More examples and keyboard sizes](https://dickychant.github.io/maliit-fcitx5/guide.html#typing) · [Browse screenshots](docs/screenshots/)

## Optional Pinyin dictionaries

Maliit learns words locally. If you also use Fcitx5 elsewhere in the same account, you can [share Pinyin words between profiles](docs/dictionaries.md). Sharing is off by default.

## Update or remove

Select another virtual keyboard first. See the [update and removal commands](https://dickychant.github.io/maliit-fcitx5/guide.html#remove) for your installation method. Uninstalling preserves learned words.

## Verification

The [development guide](docs/development.md) covers compatibility, local storage, automated tests and how to check your setup. Use **EN** for secrets in applications that may omit password hints.

## Project maintenance

Edit [the Markdown pages](docs/) and put screenshots in [docs/screenshots/](docs/screenshots/). [Preview the site with Zensical](docs/development.md#documentation). GitHub Actions builds and publishes GitHub Pages from `main`. The [release instructions](packaging/README.md) cover package builds, verification and publishing.

## Related work and license

The archived [fcitx-maliit](https://github.com/fcitx/fcitx-maliit) integrated an earlier Fcitx generation with Maliit. This implementation targets Fcitx5 and the Qt 5 Maliit keyboard, with an in-keyboard candidate row and explicit kana conversion. [fcitx5-osk](https://github.com/fortime/fcitx5-osk) is another approach with a separate on-screen keyboard.

Built on [Maliit Keyboard](https://github.com/maliit/keyboard), [Maliit Framework](https://github.com/maliit/framework), [Fcitx5](https://github.com/fcitx/fcitx5), [Chinese Addons](https://github.com/fcitx/fcitx5-chinese-addons) and [Mozc](https://github.com/google/mozc).

This bridge is licensed under the [GNU GPL version 3 or later](LICENSE). The installed dependencies retain their own licenses. Generated copies of system QML and compiled binaries are excluded from this source tree.
