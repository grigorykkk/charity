from django.utils.text import slugify


_RUSSIAN_TO_LATIN = str.maketrans(dict(zip(
    'абвгдеёжзийклмнопрстуфхцчшщъыьэюя',
    (
        'a', 'b', 'v', 'g', 'd', 'e', 'yo', 'zh', 'z', 'i', 'y', 'k', 'l',
        'm', 'n', 'o', 'p', 'r', 's', 't', 'u', 'f', 'kh', 'ts', 'ch',
        'sh', 'shch', '', 'y', '', 'e', 'yu', 'ya',
    ),
)))


def latin_slug(value):
    return slugify(value.lower().translate(_RUSSIAN_TO_LATIN))
