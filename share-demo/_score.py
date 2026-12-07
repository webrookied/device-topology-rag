# -*- coding: utf-8 -*-
"""Replicate the browser TF-IDF scorer to tune threshold / relCut without a browser."""
import json, math, re, sys
p = json.load(open('payload.json', encoding='utf-8'))
C, M = p['chunks'], p['meta']
NC = len(C)
KW_W = float(sys.argv[1]) if len(sys.argv) > 1 else M['kwWeight']
Q_W = float(sys.argv[2]) if len(sys.argv) > 2 else M['qSynWeight']
TH = float(sys.argv[3]) if len(sys.argv) > 3 else M['threshold']
RC = float(sys.argv[4]) if len(sys.argv) > 4 else M['relCut']
QSYN = M['qSyn']

def grams(s):
    s = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9]', '', s or '')
    o = []
    for i in range(len(s)):
        o.append((s[i], .25))
        if i < len(s) - 1:
            o.append((s[i:i+2], 1.0))
    return o

def add(t, s, w):
    for g, x in grams(s):
        t[g] = t.get(g, 0) + x * w

def expand(q):
    return ' '.join(words for r, words in QSYN if re.search(r, q))

DF, TV = {}, []
for c in C:
    t = {}
    add(t, c['title'] + ' ' + c['sec'] + ' ' + c['text'], 1.0)
    add(t, c.get('kw') or '', KW_W)
    for g in t:
        DF[g] = DF.get(g, 0) + 1
    TV.append(t)
IDF = {g: math.log(1 + (NC - d + .5) / (d + .5)) for g, d in DF.items()}
VECS = []
for t in TV:
    v = {g: (1 + math.log(tf)) * IDF.get(g, 0) for g, tf in t.items()}
    n = math.sqrt(sum(x * x for x in v.values())) or 1
    VECS.append((v, n))

def search(q, dev=None):
    qt = {}
    add(qt, q, 1.0)
    add(qt, expand(q), Q_W)
    qv, qn = {}, 0
    for g, tf in qt.items():
        w = (1 + math.log(tf)) * IDF.get(g, math.log(1 + NC))
        qv[g] = w
        qn += w * w
    qn = math.sqrt(qn) or 1
    out = []
    for i, c in enumerate(C):
        v, n = VECS[i]
        dot = sum(qv[g] * v[g] for g in qv if g in v)
        base = dot / (qn * n)
        hit = bool(dev) and dev in c['dev']
        out.append({'i': i, 'base': base, 'score': base * 1.5 if hit else base, 'hit': hit})
    out.sort(key=lambda h: -h['score'])
    return out[:4]

def valid(hits):
    top = max(h['base'] for h in hits)
    if top < TH:
        return [], top
    th = max(TH, top * RC)
    return [h for h in hits if h['base'] >= th], top

QS = [
    ('CPU 和显卡怎么搭配最优选？', 'CPU-01', True),
    ('650W 电源够不够？', 'PSU-01', True),
    ('2K 游戏 CPU 会不会瓶颈？', 'CPU-01', True),
    ('CPU 的主频和功耗是多少？', 'CPU-01', True),
    ('显卡显存多大？光追够用吗？', 'GPU-01', True),
    ('有哪些高温降频问题、怎么处理的？', 'CPU-01', True),
    ('RTX 4070 的 3DMark 跑分是多少？', 'GPU-01', True),
    ('1080p 该选哪个 CPU 和显卡？', None, True),
    ('预算有限怎么配最划算？', None, True),
    ('NVMe 硬盘顺序读写速度多少？', 'SSD-01', True),
    ('显存', 'GPU-01', True),
    ('CPU 参数', 'CPU-01', True),
    ('电源', 'PSU-01', True),
    ('帧率', 'GPU-01', True),
    ('搭配', None, True),
    ('温度', None, True),
    ('顺序读写', 'SSD-01', True),
    ('今天天气怎么样', None, False),
    ('帮我写一首诗', None, False),
    ('午饭吃什么', None, False),
    ('明天几点开会', None, False),
]
print('kw_w=%s q_w=%s threshold=%s relCut=%s chunks=%d' % (KW_W, Q_W, TH, RC, NC))
ok = 0
for q, dev, want in QS:
    hits = search(q, dev)
    v, top = valid(hits)
    got = len(v) > 0
    flag = 'PASS' if got == want else 'FAIL'
    ok += got == want
    topdoc = C[hits[0]['i']]['title'] + '/' + C[hits[0]['i']]['sec']
    print('%s want=%-5s top=%.4f valid=%d | %s | %s' % (flag, want, top, len(v), q, topdoc))
print('SCORE=%d/%d' % (ok, len(QS)))
