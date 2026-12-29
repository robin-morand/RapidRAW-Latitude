"""Create one JPEG contact sheet per style, pairing landscapes and portraits."""
from PIL import Image, ImageDraw
from commun import GROUPS, options, photos, selected, render, jpeg, thumb, font

args = options(sheets=True)
labels = ('Landscapes', 'Portraits') if args.lang == 'en' else ('Paysages', 'Portraits')
files = photos(args)
dest = args.sortie / 'planches'
dest.mkdir(exist_ok=True)
done = set()
for family, items in selected(args).items():
    for name in items:
        landscape = family.replace('Portrait', 'Landscape')
        portrait = landscape.replace('Landscape', 'Portrait')
        if name not in GROUPS[portrait]:
            portrait = landscape
        slug = (landscape + '-' + name).replace('&', '').replace('  ', ' ').replace(' ', '-')
        if slug in done:
            continue
        done.add(slug)
        canvas = Image.new('RGB', (2220, 2450), '#18191b')
        draw = ImageDraw.Draw(canvas)
        draw.text((36, 25), 'LATITUDE   /   ' + name, font=font(46), fill='white')
        draw.text((2184, 53), 'Robin Morand   ·   AgX', font=font(27), fill='#cbc5bb', anchor='rm')
        for i, (kind, group) in enumerate([('paysage', landscape), ('portrait', portrait)]):
            subset = {h: p for h, p in files.items() if p.parent.name == kind}
            key = GROUPS[group][name]
            render(args, key, subset, group + ' · ' + name)
            y = 108 + 1160*i
            draw.text((36, y), labels[i] + '   /   ' + group, font=font(30), fill='#ded6c9')
            for j, h in enumerate(subset):
                im = thumb(jpeg(args, key, h), (700, 526))
                x = 390 + (j % 3)*720
                cy = y + 319 + (j // 3)*544
                canvas.paste(im, (x-im.width//2, cy-im.height//2))
        path = dest / (slug + ('.fr.jpg' if args.lang == 'fr' else '.jpg'))
        canvas.save(path, quality=92, optimize=True)
        print(path)
