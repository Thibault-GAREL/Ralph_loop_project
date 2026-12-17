def report(students):
    out = []
    if students is None:
        raise ValueError('no students')
    for s in students:
        if 'name' not in s or 'marks' not in s:
            raise ValueError('bad student')
        t = 0
        n = 0
        for m in s['marks']:
            if m < 0 or m > 20:
                raise ValueError('bad mark')
            t = t + m
            n = n + 1
        if n == 0:
            a = 0
        else:
            a = t / n
        if s.get('bonus'):
            a = a + 0.5
            if a > 20:
                a = 20
        a = round(a, 2)
        if a >= 16:
            g = 'A'
        else:
            if a >= 14:
                g = 'B'
            else:
                if a >= 12:
                    g = 'C'
                else:
                    if a >= 10:
                        g = 'D'
                    else:
                        g = 'F'
        if n < 3:
            g = g + '*'
        out.append((s['name'], a, g))
    out2 = []
    for x in out:
        if x[2][0] != 'F':
            out2.append(x)
    for x in out:
        if x[2][0] == 'F':
            out2.append(x)
    return out2
