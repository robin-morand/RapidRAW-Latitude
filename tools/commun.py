"""Read presets and render the twelve RAW files with RapidRAW."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from PIL import Image, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / 'tools'
PACK = json.loads((ROOT / 'LATITUDE.rrpreset').read_text())
GROUPS = {}
CONFIG = {}


def register(settings):
    settings = {'cameraMatch': True, **settings}
    key = hashlib.sha256(json.dumps(settings, sort_keys=True).encode()).hexdigest()[:24]
    CONFIG[key] = settings
    return key


REF = register({'toneMapper': 'agx'})
for item in PACK['presets']:
    folder = item['folder']
    GROUPS[folder['name'].removeprefix('LATITUDE — ')] = {
        p['name']: register(p['adjustments']) for p in folder['children']
    }


def options(selection=True, *, by_family=False, sheets=False):
    parser = argparse.ArgumentParser()
    parser.add_argument('--raw', type=Path, default=ROOT / 'raw')
    parser.add_argument('--output', '--sortie', dest='sortie', metavar='DIR', type=Path, default=ROOT / 'sortie')
    parser.add_argument('--rapidraw', default='RapidRAW')
    if selection or by_family:
        parser.add_argument('--family', '--famille', dest='famille', choices=GROUPS, action='append')
    if selection:
        parser.add_argument('--preset', action='append', help='Exact preset name. Repeat to select several presets.')
    if sheets:
        parser.add_argument('--lang', choices=('en', 'fr'), default='en', help='Contact sheet language')
    args = parser.parse_args()
    args.sortie = args.sortie.resolve()
    args.sortie.mkdir(parents=True, exist_ok=True)
    return args


def photos(args):
    result = {}
    for line in (TOOLS / 'raw.sha256').read_text().splitlines():
        digest, relative = line.split('  ')
        path = args.raw / relative
        if not path.is_file():
            raise SystemExit(f'Missing file {path}. Run tools/telecharger_raw_validation.sh.')
        with path.open('rb') as stream:
            if hashlib.file_digest(stream, 'sha256').hexdigest() != digest:
                raise SystemExit(f'The file {path} does not match the expected RAW file.')
        result[digest[:24]] = path
    return result


def selected(args):
    groups = {g: {n: c for n, c in items.items() if not args.preset or n in args.preset}
              for g, items in GROUPS.items() if not args.famille or g in args.famille}
    missing = set(args.preset or []) - {n for items in groups.values() for n in items}
    if missing:
        raise SystemExit('Unknown preset in this selection: ' + ', '.join(missing))
    return {g: items for g, items in groups.items() if items}


def jpeg(args, key, photo):
    return args.sortie / 'cache' / key / (photo + '.jpeg')


def complete(path):
    if not path.is_file() or path.stat().st_size < 1024:
        return False
    with path.open('rb') as stream:
        stream.seek(-2, 2)
        return stream.read() == b'\xff\xd9'


def render(args, key, files, label):
    todo = {h: p for h, p in files.items() if not complete(jpeg(args, key, h))}
    if not todo:
        return
    print(f'{label} · {len(todo)} photo(s)', flush=True)
    env = os.environ.copy()
    if env.get('XDG_DATA_DIRS_VSCODE_SNAP_ORIG'):
        env['XDG_DATA_DIRS'] = env['XDG_DATA_DIRS_VSCODE_SNAP_ORIG']
        for var in ('GSETTINGS_SCHEMA_DIR', 'GTK_EXE_PREFIX', 'GTK_PATH', 'GTK_IM_MODULE_FILE',
                    'GDK_PIXBUF_MODULE_FILE', 'GDK_PIXBUF_MODULEDIR', 'GIO_MODULE_DIR'):
            env.pop(var, None)
    with tempfile.TemporaryDirectory(dir=args.sortie) as tmp:
        src, out, cfg = (Path(tmp) / n for n in ('raw', 'jpg', 'config.json'))
        src.mkdir()
        out.mkdir()
        cfg.write_text(json.dumps(CONFIG[key]))
        for h, path in todo.items():
            shutil.copyfile(path, src / (h + path.suffix))
        command = [args.rapidraw, 'export', src, '--output', out, '--format', 'jpeg',
                   '--quality', '95', '--color-space', 'srgb', '--adjustments', cfg]
        try:
            subprocess.run(command, env=env, check=True)
        except FileNotFoundError:
            raise SystemExit('RapidRAW not found. Specify its path with --rapidraw.')
        finally:
            for h in todo:
                result = out / (h + '_edited.jpeg')
                if complete(result):
                    dest = jpeg(args, key, h)
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    result.replace(dest)
    if any(not complete(jpeg(args, key, h)) for h in todo):
        raise SystemExit(f'Incomplete export for {label}. Run the command again.')


def thumb(path, size):
    with Image.open(path) as im:
        im.draft('RGB', size)
        im = ImageOps.exif_transpose(im).convert('RGB')
        im.thumbnail(size, Image.Resampling.LANCZOS)
        return im


def font(size):
    return ImageFont.truetype('DejaVuSans.ttf', size)
