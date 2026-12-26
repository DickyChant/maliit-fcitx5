# Maliit with Fcitx5 v0.1.0

First experimental preview for KDE Plasma Wayland, tested on Debian 13 arm64.

## Highlights

- Follow your saved Fcitx5 group and open the three-dot picker for other installed conversion engines.
- Choose Pinyin candidates, switch between hiragana and katakana with Mozc and use table methods such as Wubi.
- Select compact or larger keys in portrait and landscape. Your choice survives restarts.
- Optionally share Pinyin words with an existing Fcitx5 profile on the same account.

## Install

Download the Debian arm64 package or one of the two source archives. Verify the downloaded files against `SHA256SUMS`. The archive formats contain the same source. The Debian package includes the Qt 5 extension and needs no compiler.

On Debian 13 arm64, run the following from the download directory.

```sh
sudo apt install ./maliit-fcitx5_0.1.0_arm64.deb
maliit-fcitx5 install
```

For a source build, extract the archive and follow the source instructions in `docs/guide.md`. Select **Maliit with Fcitx5** in Plasma's Virtual Keyboard settings. See the [user guide](https://dickychant.github.io/maliit-fcitx5/guide.html) for package choices and removal instructions.

## Known limits

The touch layout is English QWERTY. Fcitx5 supplies conversion methods. Engine compatibility depends on the available add-ons, the application's Wayland text-input support and the installed Maliit templates. Restart the keyboard after installing engine packages. Select the keyboard in Plasma settings. Plasma controls when the panel appears.
