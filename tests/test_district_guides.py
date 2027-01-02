import json,os,re,unittest
from pathlib import Path
from collections import Counter
from scope_areas import decorate_scope, district_memberships, load_scope_areas
ROOT=Path(__file__).resolve().parents[1]
def embedded(path,ident):
    h=path.read_text(encoding="utf-8")
    return json.loads(re.search(r'<script id="'+ident+r'" type="application/json">(.*?)</script>',h,re.S).group(1))
class DistrictGuideTests(unittest.TestCase):
    def test_all_generated_counts(self):
        rows=json.loads((ROOT/'data/yerler.json').read_text(encoding="utf-8"))
        districts=Counter((r["city"],d) for r in decorate_scope(rows,strict=True) for d in district_memberships(r))
        provinces=Counter(r["city"] for r in rows)
        index=embedded(ROOT/'rehberler/index.html',"dizin")
        self.assertEqual(len(index),81)
        self.assertEqual(len(rows),sum(c["n"] for c in index))
        checked=set()
        for c in index:
            self.assertEqual(c["n"],provinces[c["il"]])
            city_data=embedded(ROOT/'rehberler'/c["dosya"],"veri")
            self.assertEqual(len(city_data["I"]),c["n"])
            for district,filename,count in c["ilceler"]:
                key=(c["il"],district)
                self.assertEqual(count,districts[key])
                guide=embedded(ROOT/'rehberler'/filename,"veri")
                self.assertEqual(len(guide["I"]),count)
                self.assertTrue(all(row.get("d")==district or district in row.get("sd",[]) for row in guide["I"]))
                checked.add(key)
        self.assertEqual(checked,set(districts))
    def test_scope_pilot_and_archive(self):
        rows=json.loads((ROOT/'data/yerler.json').read_text(encoding="utf-8"))
        self.assertEqual(len(rows),8796)
        self.assertEqual(sum(not x.get("district") for x in rows),283)
        areas=load_scope_areas()
        self.assertEqual(len(areas),44)
        self.assertEqual(sum(len(x["districts"]) for x in areas.values()),62)
        urls=set()
        for x in rows:
            if str(x["id"]) in areas:
                self.assertFalse(x["district"])
                urls.update(x["kultur_portali_url"])
        archive=embedded(ROOT/'kultur-portali.html',"portalData")
        self.assertEqual(len(archive),3534)
        marked=[x for x in archive if x.get("kapsam")]
        self.assertEqual({x["url"] for x in marked},urls)
        self.assertTrue(all(x["lat"] is None and x["lon"] is None for x in marked))
        index=embedded(ROOT/'rehberler/index.html',"dizin")
        count=0
        for c in index:
            guide=embedded(ROOT/'rehberler'/c["dosya"],"veri")
            for x in guide["I"]:
                if x.get("sk"):
                    self.assertFalse(any(k in x for k in ("la","lo","l")))
                    self.assertTrue(x.get("kp"))
                    self.assertTrue(x.get("sd"))
                    count+=1
        self.assertEqual(count,44)
    def test_source_unchanged(self):
        old_path=os.environ.get("GEZI_BEFORE_DISTRICT_JSON")
        if not old_path:self.skipTest("Requires baseline dataset")
        old=json.loads(Path(old_path).read_text(encoding="utf-8"))
        new=json.loads((ROOT/'data/yerler.json').read_text(encoding="utf-8"))
        self.assertEqual([r["id"] for r in old],[r["id"] for r in new])
        for a,b in zip(old,new):
            if a["id"]=="kultur-d588866d8fbd90a0":
                self.assertEqual((a["lat"],a["lon"]),(40.0064,38.8137))
                self.assertEqual((b["lat"],b["lon"],b["district"]),(41.0064,38.8137,"Tirebolu"))
                self.assertEqual({k:v for k,v in a.items() if k not in ("district","lat")},{k:v for k,v in b.items() if k not in ("district","lat")})
            else:
                self.assertEqual({k:v for k,v in a.items() if k!="district"},{k:v for k,v in b.items() if k!="district"})
            if a.get("district"):self.assertEqual(a["district"],b["district"])
        for r in new:
            if r["id"] in {"kultur-9d29d0b52a916b99","kultur-b43ee2fa23357867"}:self.assertFalse(r.get("district"))
if __name__=="__main__":unittest.main()
