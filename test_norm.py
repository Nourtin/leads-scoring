from data_processing import _normalize_name

for s in ['M\\x8eDecin', 'Ing\\x8eNieur', 'M\x8eDecin', 'Ing\x8eNieur']:
    print(repr(s), '=>', _normalize_name(s))
