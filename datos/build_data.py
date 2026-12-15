# Genera datos.js para el dashboard Boreal · Always On 2026.
# Fuente: hoja "Data Boreal 2026". Los volcados crudos se leen de la carpeta que se pase como argumento:
#   fb, demfb, ga (Data_GA_Ads), gamts (Data_GA_MTS_Ads), demga, ganew (Data_GA_New_Ads), spf, spm (Spotify), teads.
# Google: cuenta anterior (Data_GA_Ads / MTS / DEM_GA) hasta el 24 ago; desde el 25 ago, Data_GA_New_Ads.
# Uso: python3 datos/build_data.py /ruta/a/volcados
import json, os, sys, collections
D0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D0)
from util import L as _L, g, N
SRC = sys.argv[1] if len(sys.argv) > 1 else D0
L = lambda f: _L(os.path.join(SRC, f + '.json'))
I = lambda x: int(round(N(x)))
fb, dfb, ga, mts, dga, gn, spf, spm, td = [L(x) for x in ('fb', 'demfb', 'ga', 'gamts', 'demga', 'ganew', 'spf', 'spm', 'teads')]
mes = lambda f: f[:7]
CORTE = '2026-08-25'

def obj(c):
    return 'Alcance' if '_RCH_' in c else 'Interacción' if '_ENG_' in c else 'Tráfico' if '_TRF_' in c else 'Otro'

# ---------- Meta diario (bloque global) + clics en el enlace (bloques RCH y ENG) ----------
lk = {}
for di, ci, li in ((29, 30, 39), (49, 50, 59)):
    for r in fb[1:]:
        if g(r, di): lk[(r[di], r[ci])] = I(g(r, li))
diario = []
for r in fb[1:]:
    if not g(r, 1): continue
    f, c = r[1], r[2]
    diario.append(dict(canal='Meta', sub=obj(c), campana=c, fecha=f, mes=mes(f), alcance=I(r[3]), impresiones=I(r[4]), interacciones=I(r[5]),
                       clics=I(r[6]), costo=round(N(r[9]), 2), views=I(g(r, 10)), link=lk.get((f, c), 0)))
# ---------- Google: cuenta anterior (video + display) y cuenta nueva (video) ----------
for r in ga[1:]:
    if g(r, 1) and r[1] < CORTE:
        diario.append(dict(canal='Google', sub='Video', cuenta='Anterior', campana=r[2], fecha=r[1], mes=mes(r[1]), alcance=I(r[3]), impresiones=I(r[4]),
                           views=I(r[5]), clics=I(r[6]), costo=round(N(r[14]), 2), v25=I(r[10]), v50=I(r[11]), v75=I(r[12]), v100=I(r[13])))
    if g(r, 17) and r[17] < CORTE:
        diario.append(dict(canal='Google', sub='Display', cuenta='Anterior', campana=r[18], fecha=r[17], mes=mes(r[17]), alcance=I(r[19]), impresiones=I(r[20]),
                           clics=I(r[21]), costo=round(N(r[25]), 2)))
for r in gn[1:]:
    if g(r, 1) and r[1] >= CORTE:
        diario.append(dict(canal='Google', sub='Video', cuenta='Nueva', campana=r[2], fecha=r[1], mes=mes(r[1]), alcance=I(r[3]), impresiones=I(r[4]),
                           views=I(r[5]), clics=I(r[8]), costo=round(N(r[7]), 2), v25=I(g(r, 9)), v50=I(g(r, 10)), v75=I(g(r, 11)), v100=I(g(r, 12))))
# ---------- Spotify ----------
for r in spf[1:]:
    if g(r, 9): diario.append(dict(canal='Spotify', sub='Video', campana='Spotify · lanzamiento feb', fecha=r[9], mes=mes(r[9]), impresiones=I(r[11]), views=I(r[10]), clics=I(r[12]), costo=None))
for r in spm[1:]:
    if g(r, 11): diario.append(dict(canal='Spotify', sub='Display', campana='Spotify · mar-abr', fecha=r[11], mes=mes(r[11]), impresiones=I(g(r, 20)), clics=I(r[12]), costo=round(N(g(r, 16)), 2)))
diario.sort(key=lambda x: (x['fecha'], x['canal'], x.get('sub', ''), x['campana']))

# ---------- Alcance, frecuencia y CPM por mes (no se suman) ----------
mm = sorted({x['mes'] for x in diario if x['canal'] == 'Meta'}, reverse=True)
def lista(ci, cf, cp):
    v = [(I(r[ci]), N(r[cf]), N(r[cp])) for r in fb[1:] if g(r, ci)]
    assert len(v) == len(mm), (len(v), mm)
    return {m: dict(alcance=a, frecuencia=round(f, 2), cpm=round(p, 2)) for m, (a, p, f) in zip(mm, [(x[0], x[1], x[2]) for x in v])}
# columnas: Year-Month, Reach Nuevo, CPM Nuevo, Frec (meses sin pauta vienen vacíos)
def lista2(ci):
    v = {mes(r[ci]): dict(alcance=I(r[ci + 1]), cpm=round(N(r[ci + 2]), 2), frecuencia=round(N(r[ci + 3]), 2)) for r in fb[1:] if g(r, ci) and g(r, ci + 1)}
    assert sorted(v) == sorted(mm), (sorted(v), mm)
    return v
res_meta = dict(global_=lista2(13), alcance=lista2(43), interaccion=lista2(63))
gm = []  # periodos de Google
lab = lambda m: m
for r in mts[1:]:
    if not g(r, 1): continue
    k = r[1]; m = k[:7]; per = 'Ago 1–24' if k == '2026-08-24' else None
    gm.append(dict(mes=m, periodo=per, cuenta='Anterior', usuarios=I(g(r, 10)), frecuencia=N(g(r, 6)), cpm=N(g(r, 2)),
                   video=dict(usuarios=I(g(r, 22)), frecuencia=N(g(r, 18)), cpm=N(g(r, 14))),
                   display=dict(usuarios=I(g(r, 34)), frecuencia=N(g(r, 30)), cpm=N(g(r, 26))) if g(r, 34) else None))
NEWP = {'AGO': ('2026-08', 'Ago 25–31'), 'SEPT': ('2026-09', None), 'OCT': ('2026-10', 'Oct 6 – Nov 1'), 'DIC': ('2026-12', 'Dic · Heavy Up')}
for r in gn[1:]:
    if g(r, 13):
        k = [v for c, v in NEWP.items() if '_' + c + '_' in r[2]][0]
        gm.append(dict(mes=k[0], periodo=k[1], cuenta='Nueva', usuarios=I(r[15]), frecuencia=N(r[13]), cpm=N(r[14]), video=None, display=None))
gm.sort(key=lambda x: (x['mes'], x['cuenta'] == 'Nueva'))

# ---------- Spotify y Teads (totales) ----------
s0 = spf[1]; m0 = spm[1]
spotify = dict(
    feb=dict(periodo='feb 2026', views=I(s0[2]), impresiones=I(s0[3]), finalizacion=N(s0[4]), clics=I(s0[5]), costo=N(s0[6]),
             dem=dict(genero=[(r[16], N(r[17]), N(r[18])) for r in spf[1:] if g(r, 16)], edad=[(r[20], N(r[21]), N(r[22])) for r in spf[1:] if g(r, 20)],
                      plataforma=[(r[24], N(r[25]), N(r[26])) for r in spf[1:] if g(r, 24)], musica=list({k: (k, sum(N(x[29]) for x in spf[1:] if g(x, 28) == k), sum(N(x[30]) for x in spf[1:] if g(x, 28) == k)) for k in [r[28] for r in spf[1:] if g(r, 28)]}.values())),
             creativos=[dict(nombre=r[33], img=r[34], views=I(r[35]), impresiones=I(r[36]), clics=I(r[37])) for r in spf[1:] if g(r, 33)]),
    marabr=dict(periodo='24 mar – 20 abr 2026', impresiones=I(m0[3]), clics=I(m0[5]), costo=N(m0[6]), cpm=N(m0[7]), ctr=N(m0[4]), cpc=N(m0[2]),
                video_iniciados=I(m0[36]), video_100=I(m0[37]), finalizacion=N(m0[39]),
                creativos=[dict(nombre=r[51], img=r[52]) for r in spm[1:] if g(r, 52)]))
t = td[1]
teads = dict(periodo='feb 2026', costo=N(t[1]), impresiones=I(t[2]), unicos=I(t[3]), frecuencia=N(t[4]),
             lineas=[dict(linea=r[7], impresiones=I(r[8]), view_rate=N(r[9]), dwell=N(r[10]), apm=N(r[11])) for r in td[1:] if g(r, 7)],
             display=dict(costo=N(t[15]), impresiones=I(t[16]), clics=I(t[17]), visibilidad=N(t[18]), ctr=N(t[19]), in_view=t[20]),
             video=dict(costo=N(t[25]), impresiones=I(t[26]), finalizacion=N(t[27]), visibilidad=N(t[28]), ctr=N(t[29]), in_view=t[30]),
             cre_display=[dict(nombre=r[34].strip(), formato=r[35].strip(), costo=N(r[36]), impresiones=I(r[37]), clics=I(r[38]), ctr=N(r[39]), visibilidad=N(r[40])) for r in td[1:] if g(r, 34)],
             cre_video=[dict(nombre=r[43].strip(), formato=r[44].strip(), costo=N(r[45]), impresiones=I(r[46]), clics=I(r[47]), ctr=N(r[48]), finalizacion=N(r[49])) for r in td[1:] if g(r, 43)],
             img_video=[dict(nombre=r[77], img=r[78]) for r in td[1:] if g(r, 78)], img_display=[dict(nombre=r[81], img=r[82]) for r in td[1:] if g(r, 82)],
             audiencia=dict(genero=[(r[52], I(r[53])) for r in td[1:] if g(r, 52)], edad=[(r[55], I(r[56])) for r in td[1:] if g(r, 55)],
                            intereses=[(r[58].strip(), I(r[59])) for r in td[1:] if g(r, 58)], contextual=[(r[61].strip(), I(r[62])) for r in td[1:] if g(r, 61)],
                            hogar=[(r[64].strip(), I(r[65])) for r in td[1:] if g(r, 64)]),
             sitios=[r[75] for r in td[1:] if g(r, 75)])

# ---------- Creativos ----------
objc = collections.defaultdict(set)
for di, ni, o in ((69, 70, 'Alcance'), (77, 78, 'Interacción')):
    for r in fb[1:]:
        if g(r, di): objc[(r[ni], mes(r[di]))].add(o)
# Un registro por pieza: si varios anuncios comparten nombre pero tienen creativo distinto, cada creativo va por separado
import re, os, subprocess, hashlib
_CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.imgcache'); os.makedirs(_CACHE, exist_ok=True)
def _hash(u):
    f = os.path.join(_CACHE, hashlib.md5(_ukey(u).encode()).hexdigest())
    if not os.path.exists(f): subprocess.run(['curl', '-sL', '-m', '30', '-o', f, u])
    try:
        from PIL import Image
        im = Image.open(f).convert('L').resize((9, 8)); px = list(im.getdata())
        return [px[r * 9 + c] > px[r * 9 + c + 1] for r in range(8) for c in range(8)]
    except Exception: return None
def _ukey(u):
    m = re.search(r'/(\d+_\d+_\d+)_n\.', u)
    if m: return m.group(1)
    m = re.search(r'[?&](?:d|url)=([^&]+)', u); return m.group(1) if m else u.split('?')[0]
def _igual(a, b): return a is not None and b is not None and sum(x != y for x, y in zip(a, b)) <= 10
cm = collections.OrderedDict(); _grp = {}
for r in sorted([r for r in fb[1:] if g(r, 19)], key=lambda r: r[19]):
    n = r[20]; p = {'facebook': 'Facebook', 'instagram': 'Instagram'}.get(r[22], 'Otras'); m = mes(r[19])
    u = r[21] if g(r, 21) else ''; uk = _ukey(u) if u else ''
    gs = _grp.setdefault((n, m), [])  # grupos de creativos [clave, hash, urls]
    gi = next((i for i, x in enumerate(gs) if uk in x[2]), None)
    if gi is None and u:
        h = _hash(u); gi = next((i for i, x in enumerate(gs) if _igual(h, x[1])), None)
        if gi is None: gs.append([uk, h, {uk}]); gi = len(gs) - 1
        else: gs[gi][2].add(uk)
    gi = gi or 0
    if not gs: gs.append(['', None, {''}])
    o = cm.setdefault((n, m, gi), dict(anuncio=n, mes=m, impresiones=0, plat={'Facebook': 0, 'Instagram': 0, 'Otras': 0}, desde=r[19], hasta=r[19], url=''))
    o['impresiones'] += I(r[24]); o['plat'][p] += I(r[24]); o['hasta'] = r[19]
    if u: o.setdefault('_u', collections.Counter())[u] += I(r[24])
for o in cm.values():
    if o.get('_u'): o['url'] = o.pop('_u').most_common(1)[0][0]
plat_mes = collections.defaultdict(lambda: {'Facebook': 0, 'Instagram': 0, 'Otras': 0})
for r in fb[1:]:
    if g(r, 19): plat_mes[mes(r[19])][{'facebook': 'Facebook', 'instagram': 'Instagram'}.get(r[22], 'Otras')] += I(r[24])
# Desglose de plataforma por objetivo (bloques RCH / ENG)
plat_obj = {}
for di, pi, ii, o in ((69, 71, 74, 'Alcance'), (77, 79, 82, 'Interacción')):
    d = {'Facebook': 0, 'Instagram': 0, 'Otras': 0}
    for r in fb[1:]:
        if g(r, di): d[{'facebook': 'Facebook', 'instagram': 'Instagram'}.get(r[pi], 'Otras')] += I(r[ii])
    plat_obj[o] = d
cre_meta = []
for o in cm.values():
    o['objetivo'] = ' y '.join(sorted(objc.get((o['anuncio'], o['mes']), []))) or 'Global'
    o['otros_meses'] = sorted({m for (a, m, _) in cm if a == o['anuncio'] and m != o['mes']}); cre_meta.append(o)
vids = collections.OrderedDict()
for r in ga[1:]:
    if g(r, 34) and r[34] < CORTE:
        o = vids.setdefault(r[36], dict(video=r[36], impresiones=0, views=0, desde=r[34], hasta=r[34], cuenta=set()))
        o['impresiones'] += I(r[38]); o['views'] += I(r[37]); o['desde'] = min(o['desde'], r[34]); o['hasta'] = max(o['hasta'], r[34]); o['cuenta'].add('Anterior')
for r in gn[1:]:
    if g(r, 18) and r[18] >= CORTE:
        o = vids.setdefault(r[20], dict(video=r[20], impresiones=0, views=0, desde=r[18], hasta=r[18], cuenta=set()))
        o['impresiones'] += I(r[21]); o['views'] += I(r[22]); o['desde'] = min(o['desde'], r[18]); o['hasta'] = max(o['hasta'], r[18]); o['cuenta'].add('Nueva')
q = collections.defaultdict(lambda: [0, 0, 0, 0])
for r in ga[1:]:
    if g(r, 59) and r[59] < CORTE:
        x = q[r[60]]; x[0] += I(r[62]); x[1] += I(r[64]); x[2] += I(r[65]); x[3] += I(r[66])
cre_video = []
for o in vids.values():
    o['cuenta'] = ' y '.join(sorted(o['cuenta'])); qq = q.get(o['video'])
    if qq: o['q'] = dict(impresiones=qq[0], v25=qq[1], v75=qq[2], v100=qq[3])
    cre_video.append(o)
dsp = collections.OrderedDict()
for r in ga[1:]:
    if g(r, 40) and r[40] < CORTE:
        k = r[43] or r[41]
        o = dsp.setdefault(k, dict(img=r[43], preview=r[41], nombre=r[42], impresiones=0, clics=0, costo=0.0, desde=r[40], hasta=r[40]))
        o['impresiones'] += I(r[44]); o['clics'] += I(r[45]); o['costo'] = round(o['costo'] + N(r[46]), 2); o['desde'] = min(o['desde'], r[40]); o['hasta'] = max(o['hasta'], r[40])
cre_display = list(dsp.values())

# ---------- Audiencia ----------
NIC = {'Boaco', 'Carazo', 'Chinandega', 'Chontales', 'Estelí', 'Esteli', 'Granada', 'Jinotega', 'León', 'Leon', 'Madriz', 'Managua', 'Masaya', 'Matagalpa',
       'Nueva Segovia', 'Rivas', 'Río San Juan', 'Rio San Juan', 'Región Autónoma del Atlántico Norte', 'Región Autónoma del Atlántico Sur',
       'North Caribbean Coast Autonomous Region', 'South Caribbean Coast Autonomous Region'}
REG = {'Región Autónoma del Atlántico Norte': 'RACCN', 'North Caribbean Coast Autonomous Region': 'RACCN', 'Región Autónoma del Atlántico Sur': 'RACCS',
       'South Caribbean Coast Autonomous Region': 'RACCS', 'Leon': 'León', 'Esteli': 'Estelí', 'Rio San Juan': 'Río San Juan'}
reg = lambda x: REG.get(x.replace(' Department', ''), x.replace(' Department', ''))
GEN = {'male': 'Hombres', 'female': 'Mujeres', 'MALE': 'Hombres', 'FEMALE': 'Mujeres'}
age = lambda x: {'65_UP': '65+'}.get(x, x.replace('_', '-'))
def dim(V, gi, ai, ri):
    col = lambda i: [(g(r, i), I(g(r, i + 1)), I(g(r, i + 2))) for r in V[1:] if g(r, i)]
    return dict(genero=[(GEN[k], a, b) for k, a, b in col(gi) if k in GEN], edad=sorted([(age(k), a, b) for k, a, b in col(ai) if k not in ('Unknown', 'UNDETERMINED')]),
                region=sorted([(reg(k), a, b) for k, a, b in col(ri) if k.replace(' Department', '') in NIC], key=lambda x: -x[1]))
aud = dict(meta=dict(global_=dim(dfb, 1, 7, 13), alcance=dim(dfb, 20, 24, 28), interaccion=dim(dfb, 33, 37, 41)),
           google=dict(video=dim(dga, 1, 5, 9), display=dim(dga, 14, 18, 22), global_=dim(dga, 27, 31, 35)))

# ---------- Heavy Up: datos propios (Data_FB_HU_Ads y Data_GA_HU_Ads), si están en la carpeta ----------
heavy = None
if os.path.exists(os.path.join(SRC, 'fb_hu.json')):
    hf, hg = L('fb_hu'), L('ga_hu')
    md = [r for r in hf[1:] if g(r, 1)]
    m_imp = sum(N(r[4]) for r in md); m_cost = sum(N(r[7]) * N(r[4]) / 1000 for r in md)
    m_rn = next((N(r[12]) for r in md if g(r, 12)), 0); m_cpm = next((N(r[13]) for r in md if g(r, 13)), 0); m_fr = next((N(r[14]) for r in md if g(r, 14)), 0)
    m_alc = I(m_rn) if m_rn else max(I(r[3]) for r in md)
    yd = [r for r in hg[1:] if g(r, 1)]
    y_imp = sum(N(r[4]) for r in yd); y_cost = sum(N(r[7]) for r in yd); y_views = sum(N(r[5]) for r in yd)
    y_u = next((N(r[13]) for r in yd if g(r, 13)), 0); y_fr = next((N(r[11]) for r in yd if g(r, 11)), 0); y_cpm = next((N(r[12]) for r in yd if g(r, 12)), 0)
    fechas = sorted({r[1] for r in md} | {r[1] for r in yd})
    heavy = dict(desde=fechas[0], hasta=fechas[-1], audiencia=dict(meta=dim(hf, 29, 34, 39), youtube=dim(hg, 25, 30, 35)),
        meta=dict(alcance=m_alc, frecuencia=round(m_fr or (m_imp / m_alc if m_alc else 0), 2), cpm=round(m_cpm or (m_cost / m_imp * 1000 if m_imp else 0), 2),
                  impresiones=I(m_imp), costo=round(m_cost, 2), interacciones=I(sum(N(r[5]) for r in md)), views=I(sum(N(r[8]) for r in md)), clics=I(sum(N(r[11]) for r in md))),
        youtube=dict(usuarios=I(y_u) if y_u else max(I(r[3]) for r in yd), frecuencia=round(y_fr, 2), cpm=round(y_cpm or (y_cost / y_imp * 1000 if y_imp else 0), 2),
                     impresiones=I(y_imp), costo=round(y_cost, 2), views=I(y_views), clics=I(sum(N(r[8]) for r in yd))),
        diario=[dict(fecha=f, meta=I(sum(N(r[4]) for r in md if r[1] == f)), youtube=I(sum(N(r[4]) for r in yd if r[1] == f)),
                     meta_c=round(sum(N(r[7]) * N(r[4]) / 1000 for r in md if r[1] == f), 2), youtube_c=round(sum(N(r[7]) for r in yd if r[1] == f), 2)) for f in fechas])

ult = max(x['fecha'] for x in diario)
out = dict(actualizado=ult, corte_google=CORTE, diario=diario, res_meta=res_meta, res_google=gm, spotify=spotify, teads=teads,
           cre_meta=cre_meta, plat_mes=plat_mes, plat_obj=plat_obj, cre_video=cre_video, cre_display=cre_display, audiencia=aud, heavy_up=heavy)
open(os.path.join(D0, '..', 'datos.js'), 'w', encoding='utf-8').write('window.BR_DATA = ' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';\n')
t = collections.defaultdict(lambda: [0, 0.0])
for r in diario: t[r['canal']][0] += r['impresiones']; t[r['canal']][1] += r['costo'] or 0
print('ultimo', ult, {k: (v[0], round(v[1], 2)) for k, v in t.items()}, 'meses meta', mm, 'cre', len(cre_meta), len(cre_video), len(cre_display))
