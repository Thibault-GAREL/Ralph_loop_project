def _delimiter(line):
    quoted = False
    for c in line:
        if c == '"':
            quoted = not quoted
        elif c == ";" and not quoted:
            return ";"
    return ","


def parse_row(line):
    if not isinstance(line, str):
        raise TypeError("line must be a string")
    delimiter = _delimiter(line)
    fields, i, n = [], 0, len(line)
    while True:
        j = i
        while j < n and line[j] in " \t":
            j += 1
        if j < n and line[j] == '"':
            j += 1
            chars = []
            while True:
                if j >= n:
                    raise ValueError("unterminated quote")
                if line[j] == '"':
                    if j + 1 < n and line[j + 1] == '"':
                        chars.append('"')
                        j += 2
                        continue
                    j += 1
                    break
                chars.append(line[j])
                j += 1
            while j < n and line[j] in " \t":
                j += 1
            if j < n and line[j] != delimiter:
                raise ValueError("text after a closing quote")
            fields.append("".join(chars))
        else:
            k = j
            while k < n and line[k] != delimiter:
                if line[k] == '"':
                    raise ValueError("quote inside an unquoted field")
                k += 1
            value = line[j:k].strip()
            fields.append(value if value else None)
            j = k
        if j >= n:
            return fields
        i = j + 1
