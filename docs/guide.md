# User guide

Maliit draws the on-screen keyboard. Fcitx5 converts what you type and suggests words. The keyboard works with its own local profile, even if you have never configured Fcitx5 before.

## Install on Debian 13 { #install }

Start in a Plasma 6 Wayland session. Note the current **Virtual Keyboard** selection so you can restore it later. Choose one installation method and run the per-user installer without `sudo`.

### From source

Install the build dependencies and runtime packages.

```sh
sudo apt install git g++ qtbase5-dev qtbase5-dev-tools qtdeclarative5-dev qtwayland5 \
  maliit-framework-dev maliit-keyboard fcitx5 fcitx5-modules \
  python3-dbus python3-gi dbus-daemon desktop-file-utils libkf6config-bin fonts-noto-cjk
```

Clone the repository, or open an extracted source archive and skip to `./manage install`.

```sh
git clone https://github.com/DickyChant/maliit-fcitx5.git
cd maliit-fcitx5
./manage install
```

### From a Debian package

Run `dpkg --print-architecture` to check which package you need. Download the matching Debian 13 package and `SHA256SUMS` from [GitHub Releases](https://github.com/DickyChant/maliit-fcitx5/releases).

| Architecture | Package |
| --- | --- |
| amd64 (64-bit Intel or AMD) | [maliit-fcitx5_0.1.0_amd64.deb](https://github.com/DickyChant/maliit-fcitx5/releases/download/v0.1.0/maliit-fcitx5_0.1.0_amd64.deb) |
| arm64 (64-bit ARM) | [maliit-fcitx5_0.1.0_arm64.deb](https://github.com/DickyChant/maliit-fcitx5/releases/download/v0.1.0/maliit-fcitx5_0.1.0_arm64.deb) |

Keep [SHA256SUMS](https://github.com/DickyChant/maliit-fcitx5/releases/download/v0.1.0/SHA256SUMS) in the download directory and check that the package reports `OK` before continuing.

```sh
sha256sum --ignore-missing -c SHA256SUMS
```

```sh
sudo apt install "./maliit-fcitx5_0.1.0_$(dpkg --print-architecture).deb"
maliit-fcitx5 install
```

### Activate the keyboard

1. Install any [input methods](#engines) you want to use.
2. Open **System Settings → Keyboard → Virtual Keyboard**.
3. Select **Maliit with Fcitx5** and apply. Enable the virtual keyboard if it is disabled.
4. Tap an editable text field with a finger. A mouse click alone may leave the panel hidden.

KWin runs one Wayland input method at a time. Changing this selection replaces the previous input method until you switch back.

## Input methods { #engines }

**EN** uses Maliit’s English QWERTY layout. To add conversion, install the packages for the languages you use. These Debian examples are independent.

| Input method | Install command |
| --- | --- |
| Pinyin or Shuangpin | `sudo apt install fcitx5-pinyin` |
| Japanese with Mozc | `sudo apt install fcitx5-mozc` |
| Table methods such as Wubi | `sudo apt install fcitx5-table` |

**Choose an engine.** Tap **…** between words. If you have no saved Fcitx5 group, pick an available method here. Selecting an extra engine temporarily gives it a shortcut.

[![The picker lists enabled methods followed by other installed engines](screenshots/methods.png){ .keyboard }](screenshots/methods.png)

**Set the shortcut order.** If you use the Fcitx5 configuration tool, reorder the methods in your group and save. The first two available conversion engines appear beside **EN**. The keyboard checks the saved profile about every two seconds. Choosing a method on the keyboard leaves your saved group unchanged.

**After changing packages**, select another virtual keyboard and switch back. Do this after installing or removing engines, changing add-on settings or adding custom tables. The picker skips hardware keyboard layouts. See [engine compatibility](development.md#compatibility) if a method is missing.

## Typing and shortcuts { #typing }

Select a method, then type the letters in the second column. To see more candidates, swipe the row horizontally or use its page buttons.

| Method | Type | Next action | Result |
| --- | --- | --- | --- |
| 拼 Pinyin | `nihao` | Tap 你好 or press Space | 你好 |
| あ Mozc | `kana` | Tap かな, then Enter | かな |
| あ Mozc | `kana` | Tap カナ, then Enter | カナ |
| あ Mozc | `nihonn` | Press Space, choose 日本, then Enter if needed | 日本 |
| Wubi | `w` | Press Space with the standard table | 人 |

Choose the kana **before pressing Enter**. The two buttons send Mozc’s F6 (hiragana) and F7 (katakana) conversions. Those keys also work on a physical keyboard with Mozc active.

Finish the current word to reveal the shortcut row. It includes Esc, Tab and arrows, plus Ctrl+C and Ctrl+B when space permits.

### Change the keyboard height

Tap **Compact** between words for shorter keys or **Larger** to restore the taller layout. Maliit remembers the size across restarts.

[Compact layout](screenshots/compact.png) · [Portrait layout](screenshots/portrait.png)

## Share Pinyin words { #words }

Maliit learns words locally. If you use Pinyin elsewhere in the same account, you can [share a word list or saved words](dictionaries.md). Sharing is off by default.

## Check your setup { #checks }

Start in a blank document. Enter a word with an installed method, switch to **EN** and type a few letters. Change the keyboard height and check that your choice survives a restart. If your screen rotates, try both orientations.

## Troubleshooting { #trouble }

If the panel stays hidden, try a plain Qt text field first. For missing engines, app compatibility, password fields or failed upgrades, see [Troubleshooting](troubleshooting.md).

## Update or remove { #remove }

First select another virtual keyboard in Plasma. If you enabled [Pinyin sharing](dictionaries.md#remove), remove the shared copies before uninstalling.

| Installation | Update | Remove |
| --- | --- | --- |
| Git checkout | `git pull --ff-only` then `./manage upgrade` | `./manage uninstall` |
| Source archive | Run `./manage upgrade` in the new source directory | `./manage uninstall` |
| Debian package | Update the package, then run `maliit-fcitx5 upgrade` for each user | Run `maliit-fcitx5 uninstall` for each user before `sudo apt remove maliit-fcitx5` |

The installer checks its file manifest and refuses to replace unmanaged or modified installations. Uninstalling removes the launcher, extension and menu registration. It preserves [local learning data](development.md#storage).
