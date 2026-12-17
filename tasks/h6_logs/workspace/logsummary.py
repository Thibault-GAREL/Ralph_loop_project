def summarize(lines):
    c = {}
    errs = []
    slow = 0
    tot = 0
    n = 0
    for l in lines:
        l = l.strip()
        if l == '' or l[0] == '#':
            continue
        p = l.split(' ')
        if len(p) < 4:
            raise ValueError('bad line: ' + l)
        lvl = p[1].upper()
        if lvl not in ('DEBUG', 'INFO', 'WARN', 'ERROR'):
            raise ValueError('bad level: ' + p[1])
        if lvl in c:
            c[lvl] = c[lvl] + 1
        else:
            c[lvl] = 1
        try:
            ms = int(p[2])
        except ValueError:
            raise ValueError('bad duration: ' + p[2])
        if ms < 0:
            raise ValueError('bad duration: ' + p[2])
        tot = tot + ms
        n = n + 1
        if ms > 1000:
            slow = slow + 1
        if lvl == 'ERROR':
            msg = ' '.join(p[3:])
            if len(msg) > 40:
                msg = msg[:37] + '...'
            if msg not in errs:
                errs.append(msg)
    if n == 0:
        return {'counts': {}, 'slow': 0, 'mean_ms': 0, 'errors': []}
    return {'counts': c, 'slow': slow, 'mean_ms': round(tot / n, 1), 'errors': errs[:5]}
