#!/usr/bin/env python3
"""Pinned Topografya 30m district audit: existing coordinates + stored structured addresses only."""
from collections import Counter, defaultdict
import argparse, os
import json, math, re, sys, hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
MIN_MARGIN_M=150
PINNED_RELEASE="v2026.10.0"
ALIASES={('Ağrı','Panos'):'Patnos',('Kırıkkale','Balışıh'):'Balışeyh',('Tunceli','Nazmiye'):'Nazımiye',('Yozgat','Sarıkaya Deresi'):'Sarıkaya'}
HOLD={'kultur-9d29d0b52a916b99','kultur-b43ee2fa23357867'}
def fold(s):
    return s.replace('İ','i').replace('I','ı').lower().translate(str.maketrans('şığüöçâîû','siguocaiu')).strip()
def canon(city, district):
    n=ALIASES.get((city,district),district)
    return 'Merkez' if fold(n) in (fold(city),fold(city)+' merkez','merkez') else n

def decode(t):
    a=[];sx,sy=t['transform']['scale'];tx,ty=t['transform']['translate']
    for arc in t['arcs']:
        x=y=0;pts=[]
        for dx,dy in arc:
            x+=dx;y+=dy;pts.append((x*sx+tx,y*sy+ty))
        a.append(pts)
    def ring(ids):
        r=[]
        for i in ids:
            pts=a[i] if i>=0 else a[~i][::-1]
            if r and r[-1]!=pts[0]:raise ValueError('unjoined arc')
            r+=pts[1:] if r else pts
        if len(r)<4 or r[0]!=r[-1]:raise ValueError('bad ring')
        return r
    for g in t['objects']['ilce']['geometries']:
        prop=g['properties']; parts=[g['arcs']] if g['type']=='Polygon' else g['arcs'] if g['type']=='MultiPolygon' else None
        assert parts is not None
        for p in parts:
            rings=[ring(ids) for ids in p]; outer=rings[0];xs,ys=zip(*outer)
            yield prop['il_kodu'],prop['il_adi'],prop['ilce_adi'],(min(xs),min(ys),max(xs),max(ys)),rings

def inside(pt,r):
    x,y=pt;hit=False
    for (x1,y1),(x2,y2) in zip(r,r[1:]):
        if (y1>y)!=(y2>y) and x < (x2-x1)*(y-y1)/(y2-y1)+x1:hit=not hit
    return hit

def distance_m(pt,r):
    x,y=pt; sx=111195*math.cos(math.radians(y));sy=111195
    m=math.inf
    for (x1,y1),(x2,y2) in zip(r,r[1:]):
        ax=(x1-x)*sx;ay=(y1-y)*sy;bx=(x2-x)*sx;by=(y2-y)*sy;dx=bx-ax;dy=by-ay
        z=dx*dx+dy*dy;t=max(0,min(1,-(ax*dx+ay*dy)/z)) if z else 0
        m=min(m,(ax+t*dx)**2+(ay+t*dy)**2)
    return math.sqrt(m)

def explicit_districts(address, city, districts):
    """Only district label at address tail with province, slash-delimited tail, or 'ilçesi'."""
    a=fold(address or '');p=re.escape(fold(city)); found=set()
    for d in districts:
        q=re.escape(fold(d)); token=r'(?<![a-z0-9])'+q+r'(?![a-z0-9])'
        # No road-name hits; repeated separators and optional postal code before locality.
        if re.search(token+r'\s+ilcesi\b',a) or re.search(token+r'\s*[/,\-]?\s*'+p+r'\s*(?:/\s*turkiye)?\s*$',a) or re.search(r'\b'+p+r'\s*[/,\-]\s*'+token+r'\s*$',a) or (d!='Merkez' and re.search(r'[/,]\s*'+token+r'\s*$',a)):
            found.add(d)
    return found

def select_record(r, polygons, names, portal):
    if r.get('district'):return 'existing',None,None,[]
    if r['id'] in HOLD:return 'known_pin_conflict',None,None,[]
    x,y=r.get('lon'),r.get('lat');city=r['city'];pt=(x,y)
    if not all(isinstance(z,(float,int)) and not isinstance(z,bool) and math.isfinite(z) for z in pt):return 'invalid_coord',None,None,[]
    hit=[]
    for _,c,d,(mnx,mny,mxx,mxy),rings in polygons:
        if mnx<=x<=mxx and mny<=y<=mxy and inside(pt,rings[0]) and not any(inside(pt,a) for a in rings[1:]):
            hit.append((c,canon(c,d),min(distance_m(pt,a) for a in rings)))
    if len(hit)!=1:return 'no_polygon' if not hit else 'overlapping_polygons',None,None,[]
    c,d,dist=hit[0]
    if c!=city:return 'province_conflict',d,dist,[]
    if dist<=MIN_MARGIN_M:return 'near_boundary',d,dist,[]
    urls=r.get('kultur_portali_url') or []
    if not isinstance(urls,list):urls=[]
    found=set();addresses=[]
    for u in urls:
        a=(portal.get(u) or {}).get('adres') or ''
        if a:addresses.append(a);found |= explicit_districts(a,city,names[city])
    if found!={d}:return 'address_conflict' if found else 'geometry_only',d,dist,sorted(found)
    return 'safe_address_geometry',d,dist,sorted(found)

def source_fingerprint(record, portal):
    urls=record.get("kultur_portali_url") or []
    if not isinstance(urls,list):urls=[]
    evidence=[(u,(portal.get(u) or {}).get("adres") or "") for u in urls if isinstance(u,str)]
    value=[record.get("id"),record.get("city"),record.get("lat"),record.get("lon"),evidence]
    return hashlib.sha256(json.dumps(value,ensure_ascii=False,separators=(",",":")).encode()).hexdigest()

def apply_approved(rows, portal, path):
    """Apply only matching exact source fingerprints; never overwrite a nonempty district."""
    path=Path(path)
    if not path.is_file():
        print("UYARI: ilçeler için doğrulanmış eşleştirme dosyası yok; boşlar korunuyor.")
        return 0
    document=json.loads(path.read_text(encoding="utf-8"))
    if document.get("release")!=PINNED_RELEASE or document.get("margin_m")!=MIN_MARGIN_M:
        raise ValueError("unexpected district assignment version")
    assignments=document["assignments"]; counted=Counter(r.get("id") for r in rows)
    filled=0
    for r in rows:
        ident=r.get("id"); a=assignments.get(ident)
        if (r.get("district") or not a or ident in HOLD or counted[ident]!=1 or
            not isinstance(a.get("district"),str) or not a["district"].strip() or
            a.get("city")!=r.get("city") or a.get("fingerprint")!=source_fingerprint(r,portal)):
            continue
        r["district"]=a["district"];filled+=1
    print(f"Doğrulanmış ilçe eşleştirmesi: {filled}; boş kalan: {sum(not r.get('district') for r in rows)}")
    return filled

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--boundary-dir",type=Path)
    ap.add_argument("--data",type=Path,default=ROOT/"data"/"yerler.json")
    ap.add_argument("--portal",type=Path,default=ROOT/"data"/"kultur_portali.json")
    ap.add_argument("--report",type=Path)
    ap.add_argument("--mapping",type=Path,default=ROOT/"data"/"district_assignments.json")
    ap.add_argument("--apply",action="store_true")
    args=ap.parse_args()
    if args.apply:
        rows=json.loads(args.data.read_text(encoding="utf-8"))
        portal=json.loads(args.portal.read_text(encoding="utf-8"))
        filled=apply_approved(rows,portal,args.mapping)
        if filled:
            temp=args.data.with_suffix(".json.tmp")
            temp.write_text(json.dumps(rows,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
            os.replace(temp,args.data)
        return
    if not args.boundary_dir or not args.report:
        ap.error("--boundary-dir and --report are required for dry run")
    root=args.boundary_dir
    meta=json.load(open(root/'ozet.json'));assert (meta['il_sayisi'],meta['ilce_sayisi'],meta['tolerans_m']['ayrintili'])==(81,973,30)
    polygons=[];names={};files=[];raw_keys=set();meta_keys=set()
    for il in meta['iller']:
        file=root/'topo'/f"{il['kod']}.topo.json";t=json.load(open(file));files.append({'file':file.name,'sha256':hashlib.sha256(file.read_bytes()).hexdigest()})
        names[il['ad']]={canon(il['ad'],d['ad']) for d in il['ilceler']};assert len(names[il['ad']])==len(il['ilceler'])
        meta_keys.update((il['kod'],il['ad'],d['ad']) for d in il['ilceler']);parts=list(decode(t));raw_keys.update(a[:3] for a in parts);polygons+=parts
    assert raw_keys==meta_keys and len(raw_keys)==973
    rows=json.load(open(args.data)); portal=json.load(open(args.portal));report=[];summary=defaultdict(Counter);safe={}
    existing=defaultdict(set)
    for r in rows:
        if r.get("district"):existing[r["city"],fold(r["district"])].add(r["district"])
    for r in rows:
        if r.get('district'):continue
        status,d,dist,ev=select_record(r,polygons,names,portal)
        output=d
        if status=="safe_address_geometry":
            labels=existing[r["city"],fold(d)]
            if len(labels)>1:status="ambiguous_existing_spelling"
            elif labels:output=next(iter(labels))
        summary[r['city']][status]+=1
        report.append({'id':r['id'],'name':r['name'],'city':r['city'],'candidate':d,'lat':r['lat'],'lon':r['lon'],'distance_m':round(dist,1) if dist is not None else None,'status':status,'address_evidence':ev});
        if status=='safe_address_geometry':
            safe[r['id']]={'district':output,'city':r['city'],'fingerprint':source_fingerprint(r,portal)}
    print('dataset',len(rows),'polygons',len(polygons),'districts',len(raw_keys));print(Counter(a['status'] for a in report));print('Giresun',summary['Giresun']);print('safe',len(safe));print('sample conflicts',[(a['id'],a['city'],a['name'],a['candidate'],a['address_evidence']) for a in report if a['status']=='address_conflict'][:15]);
    json.dump({'source':'Topografya v2026.10.0, 30 m, ODbL 1.0','metadata_sha256':hashlib.sha256((root/'ozet.json').read_bytes()).hexdigest(),'files':files,'summary':{c:dict(v) for c,v in sorted(summary.items())},'records':report,'safe':safe},open(args.report,'w',encoding='utf-8'),ensure_ascii=False,indent=2)
    args.mapping.write_text(json.dumps({"release":PINNED_RELEASE,"margin_m":MIN_MARGIN_M,
      "source_url":"https://github.com/topografya/veri/tree/v2026.10.0/sinirlar",
      "license":"ODbL 1.0; © OpenStreetMap katkıcıları",
      "data_sha256":hashlib.sha256(args.data.read_bytes()).hexdigest(),
      "metadata_sha256":hashlib.sha256((root/"ozet.json").read_bytes()).hexdigest(),
      "boundary_files":files,"assignments":safe},ensure_ascii=False,separators=(",",":")),encoding="utf-8")
if __name__=='__main__':main()
