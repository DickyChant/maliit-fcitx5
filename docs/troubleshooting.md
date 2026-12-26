# Troubleshooting

## The keyboard stays hidden

Check that **Maliit with Fcitx5** is [selected and enabled](guide.md#install) in Plasma. Tap a plain Qt text field with a finger. Plasma controls panel visibility. If you use a physical keyboard, check Plasma’s virtual keyboard settings as well.

If the panel opens in a Qt editor but fails in another app, check the app’s native Wayland text-input support. These launch options worked in the [test environment](development.md#compatibility).

| Application | Launch options |
| --- | --- |
| Firefox ESR | Set `MOZ_ENABLE_WAYLAND=1` |
| Brave | `--ozone-platform=wayland --enable-wayland-ime --wayland-text-input-version=3` |

## Only EN appears

1. Finish the current word. Tap **…** if visible and look for the method.
2. Check that the [engine package](guide.md#engines) is installed and its add-on is enabled.
3. If you have a saved Fcitx5 group, check the order and save it again.
4. Restart the keyboard by selecting a different virtual keyboard and switching back. Test in a regular text field.

English stays available if no engine loads or if the conversion process stops. Some engines need extra controls or modules that the keyboard lacks.

## Japanese stays in hiragana

With Mozc selected, type `kana`. While the word is still under composition, tap **カナ**, then **Enter**. Once the word has been committed, the button can’t change it. See [typing examples](guide.md#typing).

## Conversion is unavailable in a password field

The keyboard blocks conversion for hidden text or missing field metadata. Disabling autocomplete alone still allows explicit conversion with Fcitx5’s sensitive flag. The bridge sends no surrounding text.

!!! warning "Use EN for secrets"
    The app and compositor supply field hints. Terminals and some apps can leave sensitive prompts unmarked.

## Shortcuts behave differently in a terminal

Maliit maps terminals and some other fields to a generic custom input type. In that layout the keyboard sends Ctrl+C, Ctrl+B, Esc and Tab as control characters. Apps can handle those characters differently.

## An update broke the keyboard

Switch to your previous virtual keyboard and [rebuild the local overlay](guide.md#remove). Installation stops if the installed Maliit QML template is incompatible.

If the problem persists, [open an issue](https://github.com/DickyChant/maliit-fcitx5/issues). Include your distribution, package versions, application, input method, and steps with sample text. Leave out personal words, profiles and screenshots of private fields.
