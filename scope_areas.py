"""Non-POI district membership pilot. Never rewrites raw data."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def load_scope_areas():
    raw=json.loads((ROOT/'data/scope_areas.json').read_text(encoding='utf-8'))
    if not isinstance(raw,list) or len(raw)!=44:
        raise ValueError("Scope data absent")
    result={}
    for row in raw:
        i,city,kind,ds=(row.get(k) for k in ('id','city','kind','districts'))
        if (not isinstance(i,str) or not i or i in result or not isinstance(city,str) or not city
                or kind not in ('collection','multi') or not isinstance(ds,list) or not ds
                or any(not isinstance(d,str) or not d for d in ds) or len(ds)!=len(set(ds))
                or (kind=='collection' and len(ds)!=1)):
            raise ValueError("Invalid scope row")
        result[i]=row
    return result

def decorate_scope(rows,scope=None,strict=False):
    """Return derived copies only for matching raw ID; raw city and district stay unchanged."""
    scope=load_scope_areas() if scope is None else scope
    known=set()
    result=[]
    for row in rows:
        area=scope.get(str(row.get('id')))
        if area:
            if row.get('city')!=area['city'] or row.get('district') or not row.get('kultur_portali_url'):
                raise ValueError("Scope raw identity changed")
            known.add(area['id'])
            row={**row,'_scope':area}
        result.append(row)
    if strict and known != set(scope):
        raise ValueError("Missing scope record")
    return result

def district_memberships(row):
    if row.get('_scope'):return row['_scope']['districts']
    return [row['district']] if row.get('district') else []
