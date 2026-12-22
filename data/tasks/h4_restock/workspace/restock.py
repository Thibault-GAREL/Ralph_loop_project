def plan(stock, sales, lead=7):
    r = []
    if lead < 1:
        raise ValueError('bad lead time')
    for k in sorted(stock):
        q = stock[k]
        if q < 0:
            raise ValueError('negative stock')
        s = sales.get(k, [])
        if len(s) == 0:
            avg = 0
        else:
            if len(s) > 28:
                s = s[-28:]
            t = 0
            for x in s:
                t = t + x
            avg = t / len(s)
        need = avg * lead
        safety = avg * 3
        if q < need + safety:
            o = need + safety - q
            o = int(o) + (1 if o != int(o) else 0)
            if o < 5:
                o = 5
            if o % 5 != 0:
                o = o + (5 - o % 5)
            if avg * lead > q:
                pri = 'urgent'
            else:
                pri = 'normal'
            r.append({'sku': k, 'order': o, 'priority': pri})
    r2 = [x for x in r if x['priority'] == 'urgent']
    r3 = [x for x in r if x['priority'] != 'urgent']
    return r2 + r3
