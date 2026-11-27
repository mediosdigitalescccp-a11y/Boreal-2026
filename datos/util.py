import json,re,datetime as dt
def L(f): o=json.load(open(f)); return o['values'] if isinstance(o,dict) else o
g=lambda r,i: r[i] if i<len(r) else ''
def N(x):
    s=str(x or '').replace(',','').replace('$','').strip()
    if not s: return 0.0
    if re.fullmatch(r'\d{4}-\d\d-\d\d',s): return float((dt.date.fromisoformat(s)-dt.date(1899,12,30)).days)
    if s.endswith('%'): return float(s[:-1])/100
    return float(s)
