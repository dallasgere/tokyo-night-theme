# Tokyo Night Theme

[Zed](https://zed.dev) port of my Tokyo Night Custom theme for VS Code ([tokyo-night-custom-theme](https://github.com/dallasgere/tokyo-night-custom-theme)), in **Unbordered** and **Bordered** variants packaged in a single `themes/tokyo-night.json` file. It has muted file-explorer text and git colors, crisp gutter bars, clean borderless file selection, a floating elevated active tab (editor and bottom panel), and a pure white `#ffffff` cursor.

## Variants

- **Tokyo Night**: Unbordered (`#1a1b26` seamless)
- **Tokyo Night Bordered**: Bordered (`#16161e` shell → `#1a1b26` editor, same as the VS Code theme)

## Install locally

1. In Zed, open the command palette and run `zed: install dev extension`.
2. Select this folder.
3. Run `theme selector: toggle` and pick either `Tokyo Night` variant.

Or copy `themes/tokyo-night.json` into `~/.config/zed/themes/`.

## Regenerating

```bash
python3 scripts/build.py
```
