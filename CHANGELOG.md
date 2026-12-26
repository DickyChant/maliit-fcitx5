# Maliit with Fcitx5 v0.1.0

First experimental preview for KDE Plasma Wayland. Debian 13 packages are available for amd64 and arm64. Interactive testing was on arm64.

## Highlights

- Follow your saved Fcitx5 group and open the three-dot picker for other installed conversion engines.
- Choose Pinyin candidates, switch between hiragana and katakana with Mozc and use table methods such as Wubi.
- Select compact or larger keys in portrait and landscape. Your choice survives restarts.
- Optionally share Pinyin words with an existing Fcitx5 profile on the same account.

## Install

On Debian 13, run `dpkg --print-architecture` to choose the matching package. Use `amd64` for 64-bit Intel or AMD systems and `arm64` for 64-bit ARM. Download the corresponding `.deb` and `SHA256SUMS` into the same directory. The package includes the Qt 5 extension.

Check that the downloaded file reports `OK` before installing.

```sh
sha256sum -c --ignore-missing SHA256SUMS
```

```sh
sudo apt install "./maliit-fcitx5_0.1.0_$(dpkg --print-architecture).deb"
maliit-fcitx5 install
```

Install any [input methods](https://dickychant.github.io/maliit-fcitx5/guide.html#engines) you want to use. Select **Maliit with Fcitx5** in Plasma’s Virtual Keyboard settings and tap an editable field.

For a source build, download the project’s `.tar.gz` or `.zip`, verify it against `SHA256SUMS` and follow the [source instructions](https://dickychant.github.io/maliit-fcitx5/guide.html#from-source). Both archives contain the same code. See the [user guide](https://dickychant.github.io/maliit-fcitx5/guide.html#remove) for updates and removal.

## Known limits

The touch layout is English QWERTY. Fcitx5 supplies conversion methods. Engine compatibility depends on the available add-ons, the application's Wayland text-input support and the installed Maliit templates. Restart the keyboard after installing engine packages. Plasma controls when the panel appears.
