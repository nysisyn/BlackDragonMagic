"""lang/*/beasts.tra from table.py: the seven spells @<level>0 and 1, the creatures @2x1 to 3, their
weapons @2x0 and @2x4 to 6, the stings @290 to 293, the abilities @301 to 307. Run from the mod root."""
from table import *
HEAD = {
'english': '''{name}
(Conjuration)

Level: {l}
Range: 30 ft.
Duration: 1 round/level, plus 2 (22 rounds at most)
Casting Time: {ct}
Area of Effect: Special
Saving Throw: None

The Black Dragon Disciple calls one of the black dragon's descendants. Which one answers is up to chance, all with the same odds:

{who}

{all}AC {ac}, THAC0 {t}, level {lv}{mr}. Immune to acid, fear and blindness, and to Grease, Entangle, Web and Spike Growth; it sees the invisible.

It grows with its summoner, at level {g1} and again at level {g2}: each time 20% more Hit Points, AC -1, THAC0 -2, damage and enchantment +1, 2 levels.

The bond cuts both ways: if the creature is slain, its summoner takes {l}d4 Necrotic damage. Nothing happens if it fades when the spell ends.''',
'french': '''{name}
(Invocation)

Niveau : {l}
Portée : 9 mètres
Durée : 1 round par niveau, plus 2 (22 rounds au plus)
Temps d'incantation : {ct}
Zone d'effet : spéciale
Jet de sauvegarde : aucun

Le Disciple du Dragon Noir appelle un descendant du dragon noir. Le hasard choisit celui qui répond, tous avec les mêmes chances :

{who}

{all}CA {ac}, TAC0 {t}, niveau {lv}{mr}. Insensible à l'acide, à la peur et à la cécité, ainsi qu'aux sorts Graisse, Enchevêtrement, Toile d'araignée et Croissance d'épines ; il voit les invisibles.

Il grandit avec son maître, au niveau {g1} puis au niveau {g2} : chaque fois 20 % de points de vie en plus, CA -1, TAC0 -2, dégâts et enchantement +1, 2 niveaux.

Le lien est à double tranchant : si la créature est tuée, son maître subit {l}d4 points de dégâts nécrotiques. Il ne subit rien si elle disparaît à la fin du sort.'''}
SPELL = {'english': 'Manifest Dragon Heritage {}', 'french': "Manifestation de l'héritage draconique {}"}
NAME = {'english': dict(M='Manti-Drake', G='Dracogriff', L='Dracolisk', C='Dracimera', W='Wyvern Drake', H='Draco-Hydra', S='Draco-Sphinx', D='Dragon Turtle'),
        'french': dict(M='Manti-drake', G='Dracogriffe', L='Dracolisk', C='Dracimère', W='Wyverne-drake', H='Draco-hydre', S='Draco-sphinx', D='Tortue-dragon')}
def name(s, a, lang):
    n = NAME[lang][s]
    if lang == 'english': return ('Young ', 'Adult ', 'Ancient ')[a - 1] + n
    return 'Jeune ' + n[0].lower() + n[1:] if a == 1 else n + (' adulte' if a == 2 else ' ancienne' if s in 'CWHD' else ' ancien')
ARM = {'english': dict(M='Spikes', G='Beak and Claws', L='Claws and Bite', C='Three Maws', W='Bite', H='Bites', S='Claws', D='Beak'),
       'french': dict(M='Piques', G='Bec et griffes', L='Griffes et crocs', C='Trois gueules', W='Morsure', H='Morsures', S='Griffes', D='Bec')}
STINGS = {'english': 'Sting', 'french': 'Dard'}
KIND = {'english': dict(M='piercing', G='slashing', L='slashing', C='slashing', W='crushing', H='piercing', S='slashing', D='piercing'),
        'french': dict(M='perforants', G='tranchants', L='tranchants', C='tranchants', W='contondants', H='perforants', S='tranchants', D='perforants')}
dice = lambda w: f'{w[0]}d{w[1]}' + (f'+{w[2]}' if w[2] else '')
VENOM = {'english': {1: 'venom, 2 damage per second for 10 seconds, Save vs. Death at -2 negates', 2: 'venom, 5 damage per second for 20 seconds, Save vs. Death at -4 negates'},
         'french': {1: "venin, 2 points de dégâts par seconde pendant 10 secondes, annulé par un jet de sauvegarde contre la mort à -2", 2: "venin, 5 points de dégâts par seconde pendant 20 secondes, annulé par un jet de sauvegarde contre la mort à -4"}}
for v in VENOM.values(): v[3] = v[2]
MAW = {'english': {1: 'one bite in two bleeds, 1d6 damage per round for 3 rounds, Save vs. Death each round', 2: 'one bite in two bleeds, 1d6 damage per round for 3 rounds, Save vs. Death each round; the other deals 2d4 Necrotic damage more'},
       'french': {1: "une morsure sur deux fait saigner, 1d6 dégâts par round pendant 3 rounds, jet de sauvegarde contre la mort à chaque round", 2: "une morsure sur deux fait saigner, 1d6 dégâts par round pendant 3 rounds, jet de sauvegarde contre la mort à chaque round ; l'autre inflige 2d4 dégâts nécrotiques de plus"}}
for v in MAW.values(): v[3] = v[2]
E = dict(
 breath2='Acid Breath every 5 rounds: a 20-ft. line, 8d4 acid damage, enemies only, Save vs. Breath at -2 for half',
 breath3='Acid Breath every 5 rounds: a 30-ft. line, 12d4 acid damage, enemies only, Save vs. Breath at -4 for half',
 scald='Scalding Breath every 5 rounds: a 30-ft. line, 12d6 acid damage, enemies only, Save vs. Breath at -4 for half',
 volley='Spike Volley every round: 1d6 piercing damage, Save vs. Breath for half',
 cry='Piercing Cry every 6 rounds: the enemies around it are deafened for 3 rounds, Save vs. Spell negates',
 gaze5='Stone Gaze every 5 rounds: an enemy within 20 ft. is petrified for 2 rounds, Save vs. Petrification negates',
 gaze3='Stone Gaze every 3 rounds: an enemy within 20 ft. is petrified for 2 rounds, Save vs. Petrification negates',
 free='it cannot be held nor slowed', regen='regenerates {} Hit Point{} per second',
 bugs='Summon Insects every 10 rounds', plague='Insect Plague, then Summon Insects, each every 10 rounds', doom='Creeping Doom, Insect Plague, then Summon Insects, each every 10 rounds',
 mummy='raises a mummy (50 Hit Points) every 10 rounds, for 10 rounds', shell='Shell every 6 rounds: +50% resistance to weapons for 3 rounds')
F = dict(
 breath2="Souffle d'acide tous les 5 rounds : une ligne de 6 mètres, 8d4 d'acide, ennemis seulement, jet de sauvegarde contre les souffles à -2 pour la moitié",
 breath3="Souffle d'acide tous les 5 rounds : une ligne de 9 mètres, 12d4 d'acide, ennemis seulement, jet de sauvegarde contre les souffles à -4 pour la moitié",
 scald="Souffle brûlant tous les 5 rounds : une ligne de 9 mètres, 12d6 d'acide, ennemis seulement, jet de sauvegarde contre les souffles à -4 pour la moitié",
 volley='Volée de piques chaque round : 1d6 perforants, jet de sauvegarde contre les souffles pour la moitié',
 cry="Cri perçant tous les 6 rounds : les ennemis alentour sont assourdis pendant 3 rounds, annulé par un jet de sauvegarde contre les sorts",
 gaze5='Regard de pierre tous les 5 rounds : un ennemi à moins de 6 mètres est pétrifié pendant 2 rounds, annulé par un jet de sauvegarde contre la pétrification',
 gaze3='Regard de pierre tous les 3 rounds : un ennemi à moins de 6 mètres est pétrifié pendant 2 rounds, annulé par un jet de sauvegarde contre la pétrification',
 free='ni immobilisée, ni ralentie', regen='régénère {} point{} de vie par seconde',
 bugs="Convocation d'insectes tous les 10 rounds", plague="Fléau d'insectes, puis Convocation d'insectes, chacun tous les 10 rounds", doom="Fatalité rampante, Fléau d'insectes, puis Convocation d'insectes, chacun tous les 10 rounds",
 mummy='éveille une momie (50 points de vie) tous les 10 rounds, pour 10 rounds', shell='Carapace tous les 6 rounds : +50 % de résistance aux armes pendant 3 rounds')
POWERS = {('M', 2): ['volley'], ('M', 3): ['volley', 'breath2'], ('G', 2): ['cry'], ('G', 3): ['cry', 'breath2'], ('L', 2): ['gaze5'], ('L', 3): ['gaze3', 'breath2'], ('C', 3): ['breath3'],
          ('W', 1): ['free'], ('W', 2): ['free'], ('W', 3): ['free', 'breath3'], ('H', 1): ['regen'], ('H', 2): ['regen'], ('H', 3): ['regen', 'breath3'],
          ('S', 1): ['bugs'], ('S', 2): ['plague', 'mummy'], ('S', 3): ['doom', 'mummy', 'breath3'], ('D', 2): ['shell'], ('D', 3): ['shell', 'scald']}


def arms(s, a, lang):
    en = lang == 'english'; x = stats(s, a); k = KIND[lang][s]
    d = f"{dice(x['w'])} {k}" + ((f" + 1d{x['acid']} acid" if en else f" + 1d{x['acid']} d'acide") if x['acid'] else '')
    return d


def line(s, a, lang, ac):
    en = lang == 'english'; x = stats(s, a); P = E if en else F
    n = f"- {name(s, a, lang)} ({x['hp']} " + ('Hit Points' if en else 'points de vie') + ((f", AC {x['ac']}" if en else f", CA {x['ac']}") if x['ac'] != ac else '') + ')' + (': ' if en else ' : ')
    arm = ARM[lang][s]; per = 'attacks per round' if en else 'attaques par round'
    if s == 'W': t = f"{arm} {'or' if en else 'ou'} {STINGS[lang].lower()}, {x['att']} {per}, {arms(s, a, lang)}{', or' if en else ', ou'} {dice(STING[a])} {'piercing and' if en else 'perforants et'} {VENOM[lang][a]}"
    else: t = f"{arm}, {x['att']} {per}{(', up to 60 ft.' if en else chr(44) + ' jusqu’à 18 mètres'.replace('’', chr(39))) if s == 'M' else ''}, {arms(s, a, lang)}"
    if s == 'C': t += '; ' + MAW[lang][a] if en else ' ; ' + MAW[lang][a]
    for p in POWERS.get((s, a), []):
        v = P[p].format(a, 's' if a > 1 else '') if p == 'regen' else P[p]; t += '. ' + v[0].upper() + v[1:]
    return n + t + '.'


MISC = {'english': {301: 'Stone Gaze\n\nThe dracolisk stares at an enemy within 20 ft.: unless it saves vs. Petrification, it is turned to stone for 2 rounds.',
  302: 'Piercing Cry', 303: 'Piercing Cry\n\nThe dracogriff cries out: the enemies around it are deafened for 3 rounds, Save vs. Spell negates.', 304: 'Scalding Breath',
  305: 'Scalding Breath\n\nThe dragon turtle breathes a 30-ft. line of scalding acid, 12d6 damage; Save vs. Breath at -4 for half.', 306: 'Mummy', 307: 'Raise Mummy\n\nThe draco-sphinx raises a mummy, which fights at its side for 10 rounds.'},
 'french': {301: "Regard de pierre\n\nLe dracolisk fixe un ennemi à moins de 6 mètres : s'il rate un jet de sauvegarde contre la pétrification, il est changé en pierre pendant 2 rounds.",
  302: 'Cri perçant', 303: "Cri perçant\n\nLe dracogriffe pousse un cri : les ennemis alentour sont assourdis pendant 3 rounds, annulé par un jet de sauvegarde contre les sorts.", 304: 'Souffle brûlant',
  305: "Souffle brûlant\n\nLa tortue-dragon souffle une ligne d'acide brûlant de 9 mètres, 12d6 points de dégâts ; jet de sauvegarde contre les souffles à -4 pour la moitié.", 306: 'Momie', 307: 'Éveil de momie\n\nLe draco-sphinx éveille une momie, qui combat à ses côtés pendant 10 rounds.'}}
for lang in 'english', 'french':
    en = lang == 'english'; out = dict(MISC[lang]); S = 'STATISTICS:\n\nTHAC0: +{}\nDamage: {}' if en else 'PARAMÈTRES :\n\nTAC0 : +{}\nDégâts : {}'
    for k, who in SPELLS.items():
        n = SPELL[lang].format(ROMAN[k]); x = [stats(*w) for w in who]; ac = AC[k]
        out[10 * k] = n
        out[10 * k + 1] = HEAD[lang].format(name=n, l=k, ct=max(4, k), who='\n'.join(line(s, a, lang, ac) for s, a in who), all='', ac=ac, t=THAC0[k], lv=LEVEL[k], g1=2 * k + 5, g2=2 * k + 10,
            mr=(f', magic resistance {MR[k]}%' if en else f', résistance à la magie {MR[k]} %') if MR[k] else '')
    for i, s in enumerate(ORDER):
        out[200 + 10 * i] = ARM[lang][s]
        for a in 1, 2, 3:
            out[200 + 10 * i + a] = name(s, a, lang); sp = MAW[lang][a] if s == 'C' else ''
            out[203 + 10 * i + a] = ARM[lang][s] + '\n\n' + S.format(PLUS[BEASTS[s, a][0]], arms(s, a, lang)) + (('\nSpecial: ' if en else '\nSpécial : ') + sp if sp else '')
    out[290] = STINGS[lang]
    for a in 1, 2, 3: out[290 + a] = STINGS[lang] + '\n\n' + S.format(PLUS[BEASTS['W', a][0]], dice(STING[a]) + (' piercing' if en else ' perforants')) + ('\nSpecial: ' if en else '\nSpécial : ') + VENOM[lang][a]
    assert not any('~' in v for v in out.values())
    open(f'lang/{lang}/beasts.tra', 'w').write("// The black dragon's beasts (written by works/beasts/build_texts.py)\n" + ''.join(f'@{k} = ~{v}~\n' for k, v in sorted(out.items())))
