import json, sys, glob, collections, statistics as st
def load(pat):
    d = []
    for f in sorted(glob.glob(pat)): d += json.load(open(f))
    return d
def report(pat):
    d = load(pat); n = len(d)
    ends = collections.Counter(r['end'] for r in d)
    vic = ends['victory']
    # how far: act*100+layer of death
    deaths = collections.Counter()
    for r in d:
        if r['end'] == 'dead':
            a = r['at']; deaths[(a['act'], a['type'], 'early' if a['l'] < 5 else 'mid' if a['l'] < 10 else 'late')] += 1
    act2 = sum(1 for r in d if any(f['act'] == 1 for f in r['fights']))
    act3 = sum(1 for r in d if any(f['act'] == 2 for f in r['fights']))
    print(f"{pat}: runs {n}, victory {vic} ({100*vic/n:.0f}%), reached act2 {act2} ({100*act2/n:.0f}%), reached act3 {act3} ({100*act3/n:.0f}%)")
    if act2: print(f"   act2 passed: {act3}/{act2} ({100*act3/act2:.0f}%)")
    if act3: print(f"   act3 passed: {vic}/{act3} ({100*vic/act3:.0f}%)")
    for k, v in sorted(deaths.items()): print('   died', k, v)
    # per act/type: avg hp lost, turns, dmg/shot
    agg = collections.defaultdict(list)
    for r in d:
        for f in r['fights']:
            seg = 'early' if f['l'] < 5 else 'mid' if f['l'] < 10 else 'late' if f['type'] != 'boss' else 'boss'
            agg[(f['act'], f['type'], seg)].append(f)
    print('   act type seg      n  hpLost  turns  dmg/shot  foeHP  1-turn%')
    for k in sorted(agg):
        L = agg[k]
        print('   %d %-6s %-5s %4d %7.1f %6.1f %8.1f %6.0f %6.0f' % (k[0], k[1], k[2], len(L), st.mean(f['hp0'] - f['hp1'] for f in L), st.mean(f['turns'] for f in L), st.mean(f['avg'] for f in L), st.mean(f['fhp'] for f in L), 100*sum(f['turns'] == 1 for f in L)/len(L)))
for p in sys.argv[1:]: report(p)
