def check(pw, user=None):
    e = []
    if not isinstance(pw, str):
        raise TypeError('password must be a string')
    if len(pw) < 12:
        e.append('too short')
    if len(pw) > 64:
        e.append('too long')
    a = 0
    b = 0
    c = 0
    d = 0
    for ch in pw:
        if ch.isupper():
            a = 1
        elif ch.islower():
            b = 1
        elif ch.isdigit():
            c = 1
        else:
            d = 1
    if a + b + c + d < 3:
        e.append('needs 3 kinds of characters')
    for i in range(len(pw) - 2):
        if pw[i] == pw[i + 1] and pw[i + 1] == pw[i + 2]:
            e.append('repeated characters')
            break
    if user:
        if user.lower() in pw.lower():
            e.append('contains user name')
    for w in ['password', 'azerty', 'qwerty', '123456']:
        if w in pw.lower():
            e.append('common word')
            break
    if len(e) == 0:
        if len(pw) >= 16 and a + b + c + d == 4:
            return ('strong', [])
        return ('ok', [])
    return ('weak', e)
