def process(data):
    """Compute the invoice."""
    r = {}
    t = 0
    l = []
    if data is not None:
        if 'items' in data:
            for i in data['items']:
                if 'price' in i and 'qty' in i:
                    if i['qty'] > 0:
                        p = i['price'] * i['qty']
                        if 'cat' in i:
                            if i['cat'] == 'food':
                                p2 = p + p * 0.055
                            elif i['cat'] == 'book':
                                p2 = p + p * 0.055
                            else:
                                p2 = p + p * 0.2
                        else:
                            p2 = p + p * 0.2
                        l.append({'name': i.get('name', '?'), 'total': round(p2, 2)})
                        t = t + p2
                    else:
                        raise ValueError('bad qty')
                else:
                    raise ValueError('bad item')
            if 'coupon' in data:
                if data['coupon'] == 'TEN':
                    if t >= 50:
                        t = t - t * 0.1
                elif data['coupon'] == 'FIVE':
                    t = t - 5
                    if t < 0:
                        t = 0
                else:
                    raise ValueError('bad coupon')
            if t > 0 and t < 20:
                t = t + 4.9
            r['lines'] = l
            r['total'] = round(t, 2)
        else:
            raise ValueError('no items')
    else:
        raise ValueError('no data')
    return r
