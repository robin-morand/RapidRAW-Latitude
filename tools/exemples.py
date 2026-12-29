EXAMPLES = [
    ('Essentials', 'Basic Edit', 'paysage/05'),
    ('Landscape', 'Nature', 'paysage/01'),
    ('Portrait', 'Warm', 'portrait/06'),
    ('Landscape B&W', 'Silver', 'paysage/04'),
    ('Portrait B&W', 'Texture', 'portrait/01'),
    ('Creative', 'Analog Fade', 'paysage/05'),
    ('Dark Atmosphere', 'Ash', 'paysage/02'),
    ('Mineral', 'Glacier', 'paysage/06'),
]


def example_photo(files, source):
    for h, path in files.items():
        if f'{path.parent.name}/{path.name}'.startswith(source + '_'):
            return h, path
    raise SystemExit(f'Missing photo for {source}')
