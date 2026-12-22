def conflicts(events):
    out = []
    for i in range(len(events)):
        e1 = events[i]
        if e1['end'] <= e1['start']:
            raise ValueError('bad event ' + e1['name'])
        for j in range(i + 1, len(events)):
            e2 = events[j]
            if e2['end'] <= e2['start']:
                raise ValueError('bad event ' + e2['name'])
            if e1['room'] == e2['room'] or (len(set(e1.get('people', [])) & set(e2.get('people', []))) > 0):
                if e1['start'] < e2['end'] and e2['start'] < e1['end']:
                    if e1['room'] == e2['room']:
                        why = 'room'
                    else:
                        why = 'people'
                    if e1['name'] < e2['name']:
                        out.append((e1['name'], e2['name'], why))
                    else:
                        out.append((e2['name'], e1['name'], why))
                elif e1['room'] != e2['room']:
                    gap = e2['start'] - e1['end'] if e2['start'] >= e1['end'] else e1['start'] - e2['end']
                    if gap < 15:
                        if e1['name'] < e2['name']:
                            out.append((e1['name'], e2['name'], 'travel'))
                        else:
                            out.append((e2['name'], e1['name'], 'travel'))
    out.sort()
    return out
