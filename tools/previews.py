"""Build the eight README comparisons in both languages."""
from PIL import Image, ImageDraw
from commun import ROOT, GROUPS, REF, options, photos, jpeg, render, thumb, font
from exemples import EXAMPLES, example_photo

args = options(False)
files = photos(args)
dest = ROOT / 'Previews'
dest.mkdir(exist_ok=True)
for family, name, source in EXAMPLES:
    h, path = example_photo(files, source)
    key = GROUPS[family][name]
    images = []
    for code, label in [(REF, 'No preset'), (key, name)]:
        render(args, code, {h: path}, label)
        images.append(thumb(jpeg(args, code, h), (960, 980)))
    w, height = images[0].size
    for suffix, caption in [('', 'No preset'), ('.fr', 'Sans preset')]:
        canvas = Image.new('RGB', (2*w + 4, height + 64), '#191b1d')
        draw = ImageDraw.Draw(canvas)
        for i, (im, label) in enumerate(zip(images, (caption + ' · AgX', family + ' · ' + name))):
            x = i * (w + 4)
            canvas.paste(im, (x, 0))
            draw.text((x+20, height+31), label, fill='#eeeae2', font=font(25), anchor='lm')
        output = dest / (name.lower().replace(' ', '-') + suffix + '.jpg')
        canvas.save(output, quality=91, optimize=True)
        print(output)
