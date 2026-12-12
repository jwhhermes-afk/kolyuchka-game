"""Вшивает картинки третьего акта (Затонувший город) в index.html.

Запуск из корня репозитория: python3 tools/act3/add_act3.py
Повторный запуск безопасен: заменяет то, что стоит между метками
/*A3SPR*/.../*A3SPR_END*/ (спрайты врагов), /*A3BG*/.../*A3BG_END*/ (фоны)
и /*A3ART*/.../*A3ART_END*/ (заставка акта).
"""
import base64, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = os.path.join(ROOT, 'index.html')
A = os.path.join(ROOT, 'assets')
# ключ в SPRE -> папка со спрайтами (idle/hurt/attack/lose, у Ктулха ещё sleep)
FOES = {'ryb': 'foe_rybozhab', 'rybv': 'foe_rybozhab_v', 'rybo': 'foe_rybozhab_o',
        'tent': 'foe_shchupalce', 'tentg': 'foe_shchupalce_g', 'tentb': 'foe_shchupalce_b',
        'glaz': 'foe_glazastik', 'glazp': 'foe_glazastik_p', 'glazy': 'foe_glazastik_y',
        'rak': 'foe_rakushka', 'rakv': 'foe_rakushka_v', 'posl': 'foe_poslushnik', 'poslr': 'foe_poslushnik_r',
        'zhrec': 'foe_zhrec', 'zhrecr': 'foe_zhrec_r', 'shog': 'foe_shoggot', 'ktulh': 'foe_ktulh', 'som': 'foe_som'}
BGS = [('bg', 'act3/bg.jpg'), ('board', 'act3/board.jpg'), ('map', 'act3/map.jpg'), ('rest', 'act3/rest.jpg'), ('shop', 'act3/shop.jpg')] + \
      [('room.' + k, 'act3/rooms/%s.jpg' % k) for k in ['forge', 'chest', 'trader', 'altar', 'well', 'event']]

def b64(path):
    return base64.b64encode(open(path, 'rb').read()).decode()

def put(s, a, b, body):
    i = s.index(a) + len(a); j = s.index(b, i)
    return s[:i] + body + s[j:]

s = open(P, encoding='utf8').read()
sp = ['const A3S={' + ','.join(k + ':{}' for k in FOES) + '};']
for k, d in FOES.items():
    for an in ['idle', 'hurt', 'attack', 'lose', 'sleep']:
        f = os.path.join(A, d, an + '.png')
        if os.path.exists(f):
            sp.append("{const i=new Image();i.src='data:image/png;base64,%s';A3S.%s.%s=i}" % (b64(f), k, an))
s = put(s, '/*A3SPR*/', '/*A3SPR_END*/', '\n'.join(sp))
bg = ['const DEEP={room:{}};']
for k, f in BGS:
    bg.append("DEEP.%s=new Image();DEEP.%s.src='data:image/jpeg;base64,%s';" % (k, k, b64(os.path.join(A, f))))
s = put(s, '/*A3BG*/', '/*A3BG_END*/', '\n'.join(bg))
s = put(s, '/*A3ART*/', '/*A3ART_END*/', "'data:image/jpeg;base64,%s'" % b64(os.path.join(A, 'acts/act3.jpg')))
open(P, 'w', encoding='utf8').write(s)
print('ok, index.html', round(len(s) / 1e6, 1), 'MB')
