"""The black dragon's beasts, the one table (2026-12-28, the user's design): seven spells, Manifest
Dragon Heritage I to VII (levels 3 to 9), each calls one creature among two to five, at even odds, all
of about the same strength: luck chooses who comes, not how strong. Eight creatures, three ages.
build_beasts.py writes from it the spells, the scripts and tpa/beasts_list.tpa; build_texts.py the texts."""
SPECIES = {  # letter: (ancestor it is made from, its weapon)
    'M': ('mdk', 'mdkw'), 'G': ('caqz', 'caqzw'), 'L': ('caqz', 'caqzw'), 'C': ('cswb', 'cswbw'),
    'W': ('cfyt', None), 'H': ('ccor', 'ccorw'), 'S': ('cpha', 'cphaw'), 'D': ('cbog', 'cbogw')}
#          3     4     5     6     7     8     9
AC =    dict(zip(range(3, 10), (4, 2, 1, 0, -1, -2, -4)))
THAC0 = dict(zip(range(3, 10), (13, 11, 10, 9, 7, 6, 4)))
LEVEL = dict(zip(range(3, 10), (6, 8, 9, 11, 13, 15, 18)))
MR =    dict(zip(range(3, 10), (0, 0, 0, 5, 10, 15, 20)))
PLUS =  dict(zip(range(3, 10), (1, 1, 1, 2, 2, 3, 3)))
# creature, age: spell level, hit points, weapon (dice, sides, bonus), acid die, attacks[, AC adjustment]
BEASTS = {
    ('M', 1): (3, 26, (1, 10, 4), 0, 2), ('M', 2): (4, 44, (1, 10, 5), 0, 2), ('M', 3): (5, 56, (2, 8, 4), 0, 2),
    ('G', 1): (3, 34, (1, 8, 2), 4, 2), ('G', 2): (4, 54, (1, 10, 2), 4, 2), ('G', 3): (5, 68, (2, 6, 2), 4, 2),
    ('L', 1): (4, 56, (1, 8, 2), 4, 2), ('L', 2): (5, 70, (2, 6, 1), 4, 2), ('L', 3): (6, 84, (2, 6, 2), 6, 2),
    ('C', 1): (4, 46, (1, 10, 2), 0, 2), ('C', 2): (6, 75, (2, 6, 2), 0, 2), ('C', 3): (7, 90, (2, 6, 2), 0, 2),
    ('W', 1): (5, 56, (2, 8, 2), 0, 2), ('W', 2): (6, 66, (2, 8, 2), 0, 2), ('W', 3): (7, 80, (3, 8, 2), 0, 2),
    ('H', 1): (6, 75, (1, 6, 0), 4, 3), ('H', 2): (7, 90, (1, 6, 0), 4, 4), ('H', 3): (8, 110, (1, 6, 0), 4, 5),
    ('S', 1): (7, 80, (2, 6, 1), 6, 2), ('S', 2): (8, 95, (2, 6, 1), 6, 2), ('S', 3): (9, 115, (2, 6, 3), 6, 2),
    ('D', 1): (7, 110, (2, 8, 1), 4, 2, -2), ('D', 2): (8, 130, (2, 8, 3), 6, 2, -2), ('D', 3): (9, 160, (3, 8, 3), 6, 2, -2)}
STING = {1: (1, 8, 2), 2: (1, 6, 2), 3: (2, 6, 2)}      # the wyvern drake's second weapon
ORDER = 'MGLCWHSD'
SPELLS = {k: [(s, a) for a in (3, 2, 1) for s in ORDER if BEASTS[s, a][0] == k] for k in range(3, 10)}
ROMAN = dict(zip(range(3, 10), 'I II III IV V VI VII'.split()))


def stats(s, a):
    k, hp, w, acid, att, *d = BEASTS[s, a]
    return dict(k=k, hp=hp, w=w, acid=acid, att=att, ac=AC[k] + (d[0] if d else 0), thac0=THAC0[k], level=LEVEL[k], mr=MR[k], plus=PLUS[k], str=14 if s == 'W' else 17 if s == 'M' else 18)


def odds(n):
    """even shares of 0 to 99: (low, high)"""
    return [(100 * i // n, 100 * (i + 1) // n - 1) for i in range(n)]


if __name__ == '__main__':                              # estimate: damage a round, AC 0, without breaths nor insects
    H = {14: (0, 0), 17: (1, 1), 18: (1, 2)}
    for k, L in SPELLS.items():
        for s, a in L:
            x = stats(s, a); h, m = (0, 0) if s == 'M' else H[x['str']]; p = min(.95, (21 - x['thac0'] + h + x['plus']) / 20)
            avg = lambda w: w[0] * (w[1] + 1) / 2 + w[2] + m
            d = avg(x['w']) if s != 'W' else .4 * avg(x['w']) + .6 * avg(STING[a])
            d += (x['acid'] + 1) / 2 if x['acid'] else 0
            d += {1: 2.6, 2: 5.1, 3: 5.1}[a] if s == 'C' else 0
            print(ROMAN[k], s, a, x['hp'], 'AC', x['ac'], round(x['att'] * p * d))
