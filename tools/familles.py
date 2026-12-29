"""Generate bilingual Markdown galleries with shared comparison images."""
from html import escape
import json
import re

from commun import ROOT, PACK, GROUPS, REF, options, photos, jpeg, render, thumb
from exemples import EXAMPLES, example_photo

DOWNLOAD = 'https://raw.githubusercontent.com/robin-morand/RapidRAW-Latitude/main/Presets/'
PREVIEWS = ROOT / 'Previews'


def picture(args, folder, name, key, photo, label):
    h, path = photo
    render(args, key, {h: path}, label)
    dest = folder / (name + '.jpg')
    image = thumb(jpeg(args, key, h), (1280, 1440))
    image.save(dest, quality=90, optimize=True)
    src = dest.relative_to(PREVIEWS).as_posix()
    return src


def image_link(src, label):
    return f'<a href="{src}"><img src="{src}" width="49%" alt="{escape(label)}"></a>'


def generate(args, family, photo):
    slug = family.replace(' ', '-').replace('&', '')
    pack = ROOT / 'Presets' / (slug + '.rrpreset')
    expected = [item for item in PACK['presets'] if item['folder']['name'] == 'LATITUDE — ' + family]
    if json.loads(pack.read_text())['presets'] != expected:
        raise SystemExit(f'Settings in {pack} differ from the full collection.')
    directory = PREVIEWS / slug
    directory.mkdir(parents=True, exist_ok=True)
    before = picture(args, directory, 'neutre', REF, photo, 'No preset')
    images = {}
    for name, key in GROUPS[family].items():
        filename = re.sub('[^a-z0-9]+', '-', name.lower())
        images[name] = picture(args, directory, filename, key, photo, f'{family} · {name}')

    for suffix, nav, download, neutral in [
        ('', f'**EN** · [FR]({slug}.fr.md)', 'Download', 'No preset'),
        ('.fr', f'[EN]({slug}.md) · **FR**', 'Télécharger', 'Sans preset'),
    ]:
        lines = [
            f'[← README](../README{suffix}.md) · **[↓ {download} {family}]({DOWNLOAD}{pack.name})** · {nav}',
            '',
        ]
        left = image_link(before, neutral + ' · AgX')
        for name, src in images.items():
            right = image_link(src, f'{family} · {name}')
            lines.extend([f'## {name}', '', f'{left} {right}', ''])
        page = PREVIEWS / (slug + suffix + '.md')
        page.write_text('\n'.join(lines))
        print(page, flush=True)


if __name__ == '__main__':
    args = options(selection=False, by_family=True)
    files = photos(args)
    for family, _, source in EXAMPLES:
        if not args.famille or family in args.famille:
            generate(args, family, example_photo(files, source))
