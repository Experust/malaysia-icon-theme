# Malaysia Icon Theme

Icon theme for the [Malaysia](https://github.com/HBlanqueto/malaysia) Wayland desktop.

It started as a fork of the [Adwaita icon theme](https://gitlab.gnome.org/GNOME/adwaita-icon-theme)
51.0. It now ships only the icons it keeps or redraws and inherits the rest
(`Inherits=Adwaita,hicolor`), so `adwaita-icon-theme` must be installed next to it.

The interface glyphs that [barrierkit](https://github.com/HBlanqueto/barrierkit) draws inside
its own controls are not here: they are `Symbol` paths in `crates/bk/src/symbol.rs`.

## Layout

```
Malaysia/                the Malaysia theme
├── scalable/            full-color icons (generated)
└── symbolic/            recolorable icons (copied from MacTahoe or exported)
Malaysia-Dark/           child theme with dark folders and trash (generated)
src/
├── malaysia-symbolic/   stroke sources of the symbols MacTahoe lacks, and of the battery
├── figures/             stroke figures for folders, file types and devices
└── apps/                app icons copied unchanged from malaysia's share/icons/hicolor
tools/                   importer and generators
docs/icon-map.html       every icon, searchable (generated)
```

Do not edit generated or copied files. Edit the source and run its tool.

## Symbols

The symbolic icons are [MacTahoe](https://github.com/vinceliuice/MacTahoe-icon-theme)'s,
copied with their drawings unchanged. The `battery-*` family is Malaysia's own;
`battery-percent-1` to `-100` knock the number out of the battery in Inter's digits.

```sh
pip install -r tools/requirements.txt
python3 tools/symbols/import_mactahoe.py <MacTahoe-icon-theme>   # copy MacTahoe's symbols
python3 tools/symbols/battery_percent.py                         # battery-percent sources
python3 tools/symbols/export.py                                  # src/malaysia-symbolic → Malaysia/symbolic
```

The importer drops editor metadata and skips the drawings of Apple's logo and app marks. `export.py` turns the 16 px stroke
sources into filled outlines, because GTK recolors a symbolic icon's fill and ignores its stroke.
To keep part of a symbol in color, set `class="warning|error|success"` on it.

## Color icons

`tools/color/build.py` writes every full-color icon and `Malaysia-Dark`:

- folders (`FOLDERS`, `FOLDER_COLORS`) and file types (`MIMETYPES`, `CODE`) in `build.py`;
- devices, the trash, network places and status icons in `tools/color/devices.py`;
- the desktop's app icons, copied from `src/apps/`.

Labels are stroked letters (`LETTERS`), never `<text>`. To add an icon, add a row or a
function and run the tool.

```sh
python3 tools/color/build.py                                     # Malaysia/ and Malaysia-Dark/
python3 tools/color/build.py --tint '#e8a33d' --out ~/.local/share/icons/Malaysia-Tinted
```

An icon theme cannot follow the color scheme, so variants are separate themes: `Malaysia`,
`Malaysia-Dark` (`Inherits=Malaysia`) and a tinted theme written on demand. The desktop reads
`Malaysia/folder-palette.json` to tint folders with the same numbers as `--tint`.

`tools/color/thirdparty.py` writes, into a theme of the user's, a plate behind each app icon of a
directory in one of the six macOS appearances (default, dark, clear, clear dark, tinted, tinted
dark). It never copies the apps' art into this repo.

```sh
python3 tools/color/thirdparty.py /usr/share/icons/hicolor/scalable/apps --appearance dark \
    --out ~/.local/share/icons/Malaysia-Apps-Dark
```

## Build and install

```sh
meson setup _build
meson install -C _build
```

This installs `Malaysia` and `Malaysia-Dark` to `$prefix/share/icons/` and refreshes their icon
caches. Then choose `Malaysia` as the GTK icon theme.

## Checks

`.github/workflows/check.yml` runs these on every push to `master`; run them before pushing:

```sh
python3 tools/symbols/battery_percent.py --check
python3 tools/symbols/export.py --check
python3 tools/color/build.py --check
python3 -m unittest discover -s tools/color
python3 tools/build-icon-map.py && git diff --exit-code -- docs/icon-map.html
meson setup /tmp/mit-build --prefix=/tmp/mit-prefix && meson install -C /tmp/mit-build
```

## Contributing

Every drawing is original to this project or credited to a third party whose license is here.

1. Add no file from Apple: no SF Symbols, no `CoreGlyphs` or `CoreTypes` content, no app or
   document icon, no Apple logo, and nothing taken from macOS, Xcode or the SF Symbols app.
2. Do not trace or convert an Apple drawing. Measure it with public APIs and draw your own shapes.
3. Use the freedesktop name, or the name of the drawn object, never Apple's.
4. Third-party art comes with its license and credit in the same commit.

## License

GNU LGPL v3 or CC BY-SA 3.0, as Adwaita (`COPYING`); the inherited Adwaita artwork is by the
GNOME Project (`AUTHORS`). `src/malaysia-symbolic`, `src/figures` and `src/apps` are also under
the MIT License of malaysia and barrierkit (`COPYING_MIT`). The MacTahoe symbols, by vinceliuice,
are GNU GPL v3 (`COPYING_GPL3`). The `battery-percent-*` digits come from Inter, by The Inter
Project Authors, under the SIL OFL 1.1 (`COPYING_OFL`).
