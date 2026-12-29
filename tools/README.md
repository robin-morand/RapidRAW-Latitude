# LATITUDE · Scripts

**EN** · [FR](README.fr.md)

[← README](../README.md) · [RAW credits and licenses](SOURCES.md)

## Dependencies

- RapidRAW with the `export` command
- Python 3.11 or later
- Pillow 10 or later
- Bash
- curl
- sha256sum
- DejaVu Sans font

## Quick start

From the repository root, install [Pillow](requirements.txt) if needed, then download the sample files and compare two presets.

```bash
python3 -m pip install -r tools/requirements.txt
bash tools/telecharger_raw_validation.sh
python3 tools/comparateur.py --preset Ash --preset Dusk
```

Open `sortie/index.html` in your browser. Without filters, the viewer generates 732 JPEGs. All scripts reuse renders from `sortie/cache/`.

## Scripts

| Task | Command | Default output |
|---|---|---|
| Download RAW files | `bash tools/telecharger_raw_validation.sh` | 12 RAW files in `raw/` |
| Compare presets | `python3 tools/comparateur.py` | `sortie/index.html` and `sortie/cache/` |
| Create contact sheets | `python3 tools/planches.py` | 44 JPEGs in `sortie/planches/` |
| Build README previews | `python3 tools/previews.py` | 8 JPEGs per language in `Previews/` |
| Build family galleries | `python3 tools/familles.py` | 8 pages per language and their images in `Previews/` |

## Options

| Argument | Scripts | Purpose |
|---|---|---|
| `--raw "/path/to/raw"` | All | Directory containing `paysage/` and `portrait/`. Defaults to `raw/`. |
| `--output "sortie/test"` | Python | Working directory and cache. Previews and galleries stay in `Previews/`. |
| `--rapidraw "/usr/bin/RapidRAW"` | Python | Path to the executable. Defaults to `RapidRAW` on your `PATH`. |
| `--family "Dark Atmosphere"` | Viewer, contact sheets, galleries | Select a preset family. |
| `--preset "Ash"` | Viewer, contact sheets | Select a preset. |
| `--lang fr` | Contact sheets | Use French captions. Defaults to `en`. |
| `--help` | Python | Show available options. |

The scripts also accept `--sortie` for `--output` and `--famille` for `--family`. You can combine and repeat `--family` and `--preset`.

```bash
python3 tools/planches.py --family Landscape --preset Classic
python3 tools/familles.py --family "Portrait B&W"
```
