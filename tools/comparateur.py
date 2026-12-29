"""Build the JPEGs and both language versions of the offline viewer."""
import json
from commun import TOOLS, REF, options, photos, render, selected

args = options()
files = photos(args)
groups = selected(args)
render(args, REF, files, 'No preset')
for family, items in groups.items():
    for name, key in items.items():
        render(args, key, files, f'{family} · {name}')

labels = {
    'paysage': [
        ('River and cliffs', 'Rivière et falaises'),
        ('Misty forest', 'Forêt brumeuse'),
        ('Sunset in the Dolomites', 'Coucher de soleil dans les Dolomites'),
        ('Grand Canyon', 'Grand Canyon'),
        ('Autumn in Norway', 'Automne en Norvège'),
        ('Pines in the snow', 'Pins sous la neige'),
    ],
    'portrait': [
        ('Overcast sky', 'Ciel couvert'),
        ('Golden hour', 'Heure dorée'),
        ('Young boy', 'Jeune garçon'),
        ('Character portrait', 'Portrait de caractère'),
        ('Mairi', 'Mairi'),
        ('Summer portrait', 'Portrait d’été'),
    ]
}
translations = {
    'family': ('Family', 'Famille'),
    'previous': ('Previous preset', 'Preset précédent'),
    'next': ('Next preset', 'Preset suivant'),
    'back': ('Previous photo', 'Photo précédente'),
    'forward': ('Next photo', 'Photo suivante'),
    'left': ('On the left', 'À gauche'),
    'compare': ('Comparison', 'Comparaison'),
    'split': ('Divider', 'Séparation'),
    'loading': ('Loading…', 'Chargement…'),
    'loaded': ('Drag the divider · Full-size JPEG ↗', 'Glisser le trait · JPEG pleine taille ↗'),
    'error': ('Image unavailable · Run the script again', 'Image indisponible · Relancer la génération'),
    'reference': ('No preset · AgX', 'Sans preset · AgX'),
    'keys': ('1–9 · Photo &nbsp; ← → · Browse photos &nbsp; Ctrl + number · Family &nbsp; Alt + number · Preset (0 for the tenth) &nbsp; Hold F or P instead if your browser uses these shortcuts.', '1–9 · Photo &nbsp; ← → · Toutes les photos &nbsp; Ctrl + chiffre · Famille &nbsp; Alt + chiffre · Preset (0 pour le 10ᵉ) &nbsp; F ou P + chiffre si le navigateur intercepte le raccourci.'),
}

credits = {'paysage': [], 'portrait': []}
for row in (TOOLS / 'SOURCES.md').read_text().splitlines():
    if row.startswith(('| Landscape |', '| Portrait |')):
        category, original, author, licence, url = map(str.strip, row.strip('|').split('|'))
        kind = 'paysage' if category == 'Landscape' else 'portrait'
        credits[kind].append(f'{author} · {licence} · PIXLS.US')

template = (TOOLS / 'comparateur.html.in').read_text()
for i, (lang, filename, nav) in enumerate([
    ('en', 'index.html', '<b>EN</b> · <a id="language" href="index.fr.html">FR</a>'),
    ('fr', 'index.fr.html', '<a id="language" href="index.html">EN</a> · <b>FR</b>'),
]):
    data = dict(title='LATITUDE · Robin Morand', ref=REF, groups=groups, photos={})
    for h, path in files.items():
        kind = path.parent.name
        pos = int(path.stem[:2]) - 1
        category = ('Landscape', 'Paysage')[i] if kind == 'paysage' else 'Portrait'
        label = category + ' · ' + labels[kind][pos][i]
        data['photos'][label] = dict(id=h, credit=credits[kind][pos])
    page = template.replace('{{lang}}', lang).replace('{{languages}}', nav)
    for field, pair in translations.items():
        page = page.replace('{{' + field + '}}', pair[i])
    dest = args.sortie / filename
    dest.write_text(page.replace('/*DATA*/', json.dumps(data).replace('<', r'\u003c')))
    print(dest)
