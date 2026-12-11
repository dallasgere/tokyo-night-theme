#!/usr/bin/env python3
"""Generate both Tokyo Night Zed themes (unbordered & bordered) in themes/tokyo-night.json.

Usage: python3 scripts/build.py

Ported from tokyo-night-custom-theme for VS Code: #1a1b26 editor / #16161e shell,
muted sidebar text, muted git decoration colors with crisp gutter bars,
floating elevated active tab, clean borderless file selection,
and a pure white (#ffffff) primary cursor.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "themes"
SCHEMA = "https://zed.dev/schema/themes/v0.2.0.json"
AUTHOR = "Dallas Gere"
TRANSPARENT = "#00000000"


def blend(fg, alpha, bg):
    """Straight sRGB mix: alpha of fg over bg."""
    a = [int(fg[i : i + 2], 16) for i in (1, 3, 5)]
    b = [int(bg[i : i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * alpha + y * (1 - alpha)):02x}" for x, y in zip(a, b))


def tok(color, style="normal", weight=400):
    return {"color": color, "font_style": style, "font_weight": weight}


# Tokyo Night palette (matching tokyo-night-custom-theme for VS Code).
PAL = {
    "fg": "#a9b1d6",            # editor / UI foreground
    "white": "#c0caf5",         # variables, emphasis
    "blue": "#7aa2f7",          # functions
    "cyan": "#7dcfff",          # imports, properties, interpolation
    "sky": "#89ddff",           # operators, punctuation, escapes
    "bracket": "#9abdf5",       # block punctuation
    "teal": "#73daca",          # object keys, links, preprocessor
    "aqua": "#0db9d7",          # classes, support types
    "aqua_lib": "#2ac3de",      # default-library builtins
    "regex": "#b4f9f8",
    "green": "#9ece6a",         # strings
    "orange": "#ff9e64",        # numbers, booleans, constants
    "yellow": "#e0af68",        # parameters, warnings
    "magenta": "#bb9af7",       # keywords
    "purple": "#a988e5",        # storage modifiers
    "red": "#f7768e",
    "tag_component": "#ec667d",  # enkia #de5971, lifted
    "tag_punct": "#d253ad",      # enkia #ba3c97, lifted
    "jsx_text": "#9aa5ce",           # tags, `this`
    "error": "#db4b4b",
    "info": "#0da0ba",
    "comment": "#697297",
    "comment_doc": "#747ea9",
    "ghost": "#7580af",         # inlay hints / ghost text
    "ui_text": "#a0a7c9",       # muted file explorer / UI text
    "ui_muted": "#898daa",
    "ui_disabled": "#616681",
    "line_number": "#4f546f",
    "line_number_active": "#898daa",
}

# Muted gitDecoration colors (file explorer / status) + crisp gutter bars.
GIT = {
    "added": "#759753",
    "modified": "#a38152",
    "deleted": "#b3596c",
    "conflict": "#b9754f",
    "ignored": "#565f89",
    "gutter_added": "#93c065",
    "gutter_modified": "#7297e6",
    "gutter_deleted": "#e56f86",
}

BASE = {
    "label": "Tokyo Night",
    "editor": "#1a1b26",
    "shell_bordered": "#16161e",
    "elevated": "#222535",
    "line": "#1e202e",
    "selection": "#515c7e4d",
    # Translucent overlays so hover/selection lighten both the shell and
    # elevated popovers (an opaque #1f212c read darker than #222535 popovers).
    "hover": "#c0caf50f",
    "selected": "#c0caf51a",
    "border": "#1a1a25",
    # Translucent so popover/picker separators read lighter than #222535, not as dark gouges.
    "border_variant": "#c0caf50c",
    "wrap": "#232433",
    "wrap_active": "#363b54",
    "indent": "#232433",
    "indent_active": "#363b54",
    "panel_indent": "#2b2b3b",         # explorer guides stay minimal
    "panel_indent_active": "#363b54",
    "subheader": "#2e303f",
}


def build_syntax():
    p = PAL
    groups = [
        (tok(p["comment"]), ("comment",)),
        (tok(p["comment_doc"]), ("comment.doc",)),
        (tok(p["ghost"]), ("hint", "predictive")),
        # Green: strings & symbols
        (tok(p["green"]), (
            "string", "string.special.symbol", "selector", "diff.plus",
        )),
        # Docstrings use the comment color (enkia: string.quoted.docstring)
        (tok(p["comment"]), ("string.doc",)),
        (tok(p["cyan"]), ("string.special",)),
        (tok(p["regex"]), ("string.regex",)),
        (tok(p["sky"]), ("string.escape",)),
        # Orange: numbers, booleans, constants, null/undefined, enum members
        (tok(p["orange"]), (
            "number", "boolean", "constant", "constant.builtin", "variant",
        )),
        # Magenta: keywords (storage.type), attributes, TS `constructor` (storage.type)
        (tok(p["magenta"]), (
            "keyword", "keyword.conditional", "keyword.repeat", "keyword.type",
            "keyword.function", "keyword.control", "constructor",
            "attribute", "selector.pseudo", "text.literal",
        )),
        # Magenta: control-flow keywords (return, await, throw)
        (tok(p["magenta"]), (
            "keyword.return", "keyword.coroutine", "keyword.exception",
        )),
        # Purple: const / let / var and storage modifiers (meta.var.expr storage.type, storage.modifier)
        (tok(p["purple"]), ("keyword.declaration", "keyword.storage", "keyword.modifier")),
        # Sky: word operators (keyword.operator: new, typeof, instanceof, as, regex flags)
        (tok(p["sky"]), ("keyword.operator",)),
        # Cyan: import / export / from, object property access (variable.other.property)
        (tok(p["cyan"]), (
            "keyword.import", "keyword.export", "label", "property", "variable.member",
        )),
        # Blue: functions & methods
        (tok(p["blue"]), (
            "function", "function.definition", "function.method", "function.call",
            "function.method.call", "function.special", "property.json_key",
        )),
        # White: class / interface / type names (entity.name -> #c0caf5)
        (tok(p["white"]), (
            "type", "type.class", "type.interface", "type.parameter", "enum",
        )),
        # Aqua: primitive types, support functions, namespaces (support.type, support.function, entity.name.namespace)
        (tok(p["aqua"]), ("type.builtin", "function.builtin", "namespace")),
        # Sky: operators & punctuation (incl. TS type annotation `:` and `|`)
        (tok(p["sky"]), (
            "operator", "punctuation", "punctuation.delimiter", "punctuation.markup",
            "punctuation.special",
        )),
        (tok(p["bracket"]), ("punctuation.bracket", "punctuation.list_marker")),
        # Teal: links, preprocessor
        (tok(p["teal"]), ("link_text", "link_uri", "preproc", "keyword.directive")),
        # Red: tags, `this` / `self`
        (tok(p["red"]), ("tag", "tag.doctype", "variable.special", "diff.minus")),
        # JSX: component tags (support.class.component), tag brackets, child text (meta.jsx.children)
        (tok(p["tag_component"]), ("tag.component.jsx",)),
        (tok(p["tag_punct"]), ("punctuation.bracket.jsx",)),
        (tok(p["jsx_text"]), ("text.jsx",)),
        # Yellow: parameters
        (tok(p["yellow"]), ("variable.parameter",)),
        # White: variables, namespaces, embedded
        (tok(p["white"]), ("variable", "embedded", "primary")),
        (tok(p["white"], "italic"), ("emphasis",)),
        (tok(p["white"], "normal", 700), ("emphasis.strong",)),
        (tok(p["sky"], "normal", 700), ("title",)),
    ]
    syntax = {}
    for entry, keys in groups:
        for key in keys:
            syntax[key] = dict(entry)
    return dict(sorted(syntax.items()))


def opaque(color, bg):
    """Flatten an #rrggbbaa color over bg."""
    if len(color) == 9:
        return blend(color[:7], int(color[7:9], 16) / 255, bg)
    return color


def visible_invisible(fg, selection, editor_bg):
    """editor.invisible so whitespace dots stay legible over selected text."""
    return blend(fg, 0.34, opaque(selection, editor_bg))


def build_style(bordered):
    pal, base = PAL, BASE
    editor_bg = base["editor"]
    shell_bg = base["shell_bordered"] if bordered else editor_bg
    elevated = base["elevated"]
    border = base["border"] if bordered else TRANSPARENT
    border_variant = base["border_variant"] if bordered else TRANSPARENT
    hover, selected = base["hover"], base["selected"]
    selection = opaque(base["selection"], editor_bg)

    g_add, g_mod, g_del = GIT["gutter_added"], GIT["gutter_modified"], GIT["gutter_deleted"]

    return {
        "background.appearance": "opaque",
        "background": shell_bg,
        "border": border,
        "border.variant": border_variant,
        "border.focused": TRANSPARENT,
        "border.selected": TRANSPARENT,
        "border.transparent": TRANSPARENT,
        "border.disabled": border,
        "elevated_surface.background": elevated,
        "surface.background": shell_bg,
        "element.background": elevated,
        "element.hover": hover,
        "element.active": selected,
        "element.selected": selected,
        "element.disabled": elevated,
        "drop_target.background": "#6183bb2b",
        "ghost_element.background": TRANSPARENT,
        "ghost_element.hover": hover,
        "ghost_element.active": selected,
        "ghost_element.selected": selected,
        "ghost_element.disabled": TRANSPARENT,
        "text": pal["ui_text"],
        "text.muted": pal["ui_muted"],
        "text.placeholder": pal["ui_muted"],
        "text.disabled": pal["ui_disabled"],
        "text.accent": pal["blue"],
        "icon": pal["ui_muted"],
        "icon.muted": pal["ui_muted"],
        "icon.disabled": pal["ui_disabled"],
        "icon.placeholder": pal["ui_muted"],
        "icon.accent": pal["blue"],
        "status_bar.background": shell_bg,
        "title_bar.background": shell_bg,
        "title_bar.inactive_background": shell_bg,
        "toolbar.background": editor_bg,
        "tab_bar.background": shell_bg,
        "tab.inactive_background": shell_bg,
        "tab.active_background": elevated,
        "search.match_background": "#3d59a166",
        "search.active_match_background": "#3d59a1aa",
        "panel.background": shell_bg,
        "panel.focused_border": TRANSPARENT,
        "panel.indent_guide": base["panel_indent"],
        "panel.indent_guide_active": base["panel_indent_active"],
        "panel.indent_guide_hover": base["panel_indent_active"],
        "pane.focused_border": TRANSPARENT,
        "pane_group.border": border,
        "scrollbar.thumb.background": "#868bc420",
        "scrollbar.thumb.hover_background": "#868bc433",
        "scrollbar.thumb.active_background": "#868bc444",
        "scrollbar.thumb.border": TRANSPARENT,
        "scrollbar.track.background": TRANSPARENT,
        "scrollbar.track.border": TRANSPARENT,
        "minimap.thumb.background": "#868bc420",
        "minimap.thumb.hover_background": "#868bc433",
        "minimap.thumb.active_background": "#868bc444",
        "minimap.thumb.border": TRANSPARENT,
        "editor.foreground": pal["fg"],
        "editor.background": editor_bg,
        "editor.gutter.background": editor_bg,
        "editor.subheader.background": base["subheader"],
        "editor.active_line.background": base["line"],
        "editor.highlighted_line.background": base["line"],
        "editor.line_number": pal["line_number"],
        "editor.active_line_number": pal["line_number_active"],
        "editor.hover_line_number": pal["line_number_active"],
        "editor.invisible": visible_invisible(pal["white"], base["selection"], editor_bg),
        "editor.wrap_guide": base["wrap"],
        "editor.active_wrap_guide": base["wrap_active"],
        "editor.indent_guide": base["indent"],
        "editor.indent_guide_active": base["indent_active"],
        "editor.document_highlight.read_background": "#515c7e44",
        "editor.document_highlight.write_background": "#515c7e55",
        "editor.document_highlight.bracket_background": "#7aa2f722",
        "link_text.hover": pal["cyan"],
        "terminal.background": shell_bg,
        "terminal.foreground": pal["fg"],
        "terminal.ansi.background": shell_bg,
        "terminal.bright_foreground": pal["white"],
        "terminal.dim_foreground": pal["ui_muted"],
        "terminal.ansi.black": "#4f546f",
        "terminal.ansi.bright_black": "#4f546f",
        "terminal.ansi.red": pal["red"],
        "terminal.ansi.bright_red": pal["red"],
        "terminal.ansi.green": pal["teal"],
        "terminal.ansi.bright_green": pal["teal"],
        "terminal.ansi.yellow": pal["yellow"],
        "terminal.ansi.bright_yellow": pal["yellow"],
        "terminal.ansi.blue": pal["blue"],
        "terminal.ansi.bright_blue": pal["blue"],
        "terminal.ansi.magenta": pal["magenta"],
        "terminal.ansi.bright_magenta": pal["magenta"],
        "terminal.ansi.cyan": pal["cyan"],
        "terminal.ansi.bright_cyan": pal["cyan"],
        "terminal.ansi.white": "#898daa",
        "terminal.ansi.bright_white": "#acb0d0",
        **{
            f"{name}{suffix}": c + (a or "")
            for name, c in {
                "error": pal["error"],
                "warning": pal["yellow"],
                "info": pal["info"],
                "hint": pal["info"],
                "success": GIT["gutter_added"],
                "created": GIT["added"],
                "modified": GIT["modified"],
                "deleted": GIT["deleted"],
                "renamed": GIT["added"],
                "conflict": GIT["conflict"],
                "ignored": GIT["ignored"],
                "hidden": pal["ui_disabled"],
                "unreachable": pal["comment"],
                "predictive": pal["ghost"],
            }.items()
            for suffix, a in (("", None), (".background", "2e"), (".border", "66"))
        },
        "hint.background": elevated,
        "version_control.added": g_add,
        "version_control.modified": g_mod,
        "version_control.deleted": g_del,
        "version_control.renamed": g_mod,
        "version_control.conflict": GIT["conflict"],
        "version_control.ignored": GIT["ignored"],
        "version_control.word_added": "#9ece6a1c",
        "version_control.word_deleted": "#f7768e1e",
        "players": [
            {"cursor": "#ffffff", "background": pal["blue"], "selection": selection},
            {"cursor": pal["magenta"], "background": pal["magenta"], "selection": pal["magenta"] + "3d"},
            {"cursor": pal["yellow"], "background": pal["yellow"], "selection": pal["yellow"] + "3d"},
            {"cursor": pal["green"], "background": pal["green"], "selection": pal["green"] + "3d"},
            {"cursor": pal["red"], "background": pal["red"], "selection": pal["red"] + "3d"},
        ],
        # Rainbow bracket colors from editorBracketHighlight.
        "accents": ["#698cd6", "#68b3de", "#a78bda", "#25aac2", "#80a856", "#c49a5a"],
        "syntax": build_syntax(),
    }


def main():
    OUT.mkdir(exist_ok=True)
    themes = []
    for bordered in (False, True):
        name = f"{BASE['label']} Bordered" if bordered else BASE["label"]
        themes.append({
            "name": name,
            "appearance": "dark",
            "style": build_style(bordered),
        })

    family = {
        "$schema": SCHEMA,
        "name": "Tokyo Night",
        "author": AUTHOR,
        "themes": themes,
    }
    target = OUT / "tokyo-night.json"
    target.write_text(json.dumps(family, indent=2, ensure_ascii=False) + "\n")
    for t in themes:
        print(f"themes/tokyo-night.json: {t['name']}")


if __name__ == "__main__":
    main()
