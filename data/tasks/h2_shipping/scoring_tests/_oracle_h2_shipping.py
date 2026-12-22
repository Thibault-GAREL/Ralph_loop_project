def quote(parcel):
    if parcel is None:
        raise ValueError('no parcel')
    w = parcel.get('weight')
    if w is None or w <= 0:
        raise ValueError('bad weight')
    d = parcel.get('dest', 'FR')
    if d == 'FR':
        if w <= 1:
            p = 490
        elif w <= 5:
            p = 790
        elif w <= 20:
            p = 1490
        else:
            raise ValueError('too heavy')
    elif d == 'BE' or d == 'DE' or d == 'ES' or d == 'IT':
        if w <= 1:
            p = 990
        elif w <= 5:
            p = 1590
        elif w <= 20:
            p = 2990
        else:
            raise ValueError('too heavy')
    else:
        raise ValueError('bad dest')
    if parcel.get('express'):
        if d == 'FR':
            p = p + 500
        else:
            p = p + 1200
    if parcel.get('insured'):
        v = parcel.get('value', 0)
        if v > 0:
            i = v * 2 // 100
            if i < 100:
                i = 100
            p = p + i
    if parcel.get('fragile'):
        p = p + 300
    return p
