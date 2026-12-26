---
hide:
  - navigation
  - toc
---

# Fcitx5 on the Maliit keyboard { #top }

Switch languages, pick a suggestion or convert kana above the keys in KDE Plasma Wayland.

[Install the keyboard](guide.md#install){ .md-button .md-button--primary }
[Try the examples](guide.md#typing){ .md-button }

## Input methods { #methods }

=== "Pinyin"

    Type `nihao` and press **Space** to enter **你好**. Tap another suggestion to choose it.

    [![Pinyin suggestions for nihao](screenshots/pinyin.png){ .keyboard }](screenshots/pinyin.png)

=== "Japanese"

    Type `kana` in Mozc. Choose **かな** or **カナ** before pressing **Enter**.

    [![Katakana conversion in Mozc](screenshots/katakana.png){ .keyboard }](screenshots/katakana.png)

=== "Picker"

    Tap **…** between words to see the available engines. Your saved Fcitx5 group appears first.

    [![Input method picker above the keys](screenshots/methods.png){ .keyboard }](screenshots/methods.png)

=== "Compact"

    Tap **Compact** to free up screen space. Tap **Larger** to switch back.

    [![Compact keyboard with shorter keys](screenshots/compact.png){ .keyboard .compact }](screenshots/compact.png)

## Get started { #install }

This experimental preview has been tested on Debian 13 arm64 with Plasma 6 and Maliit Keyboard 2.3.1. You can start with English or install a conversion engine. An existing Fcitx5 configuration is optional.

1. [Install from source or a Debian package](guide.md#install).
2. Select **Maliit with Fcitx5** in Plasma’s **Virtual Keyboard** settings.
3. Tap a text field and [choose an input method](guide.md#engines).

[Check compatibility](development.md#compatibility) · [Troubleshoot a problem](troubleshooting.md) · [Report an issue](https://github.com/DickyChant/maliit-fcitx5/issues)
