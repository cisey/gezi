import copy,json,tempfile,unittest
from pathlib import Path
import district_assignment as d

class DistrictAssignmentTests(unittest.TestCase):
    def setUp(self):
        self.row={"id":"p","city":"Giresun","district":"","lat":40.5,"lon":38.5,"google_puan":4.6,"kultur_portali_url":["https://example.invalid/p"]}
        self.portal={"https://example.invalid/p":{"adres":"Köy Dereli / Giresun"}}
        self.names={"Giresun":{"Dereli","Piraziz","Merkez"}}
        self.poly=[("28","Giresun","Dereli",(38,40,39,41),[[(38,40),(39,40),(39,41),(38,41),(38,40)]])]
    def test_address_and_geometry(self):
        self.assertEqual(d.select_record(self.row,self.poly,self.names,self.portal)[0],"safe_address_geometry")
        self.portal["https://example.invalid/p"]["adres"]="Köy Piraziz / Giresun"
        self.assertEqual(d.select_record(self.row,self.poly,self.names,self.portal)[0],"address_conflict")
    def test_geometry_only_and_road(self):
        self.portal["https://example.invalid/p"]["adres"]="Piraziz-Dereli yolu, Giresun"
        self.assertEqual(d.select_record(self.row,self.poly,self.names,self.portal)[0],"geometry_only")
    def test_boundary_near_and_holes(self):
        r=dict(self.row,lon=38.0002)
        self.assertEqual(d.select_record(r,self.poly,self.names,self.portal)[0],"near_boundary")
        h=[(38.4,40.4),(38.6,40.4),(38.6,40.6),(38.4,40.6),(38.4,40.4)]
        self.poly[0][-1].append(h)
        self.assertEqual(d.select_record(self.row,self.poly,self.names,self.portal)[0],"no_polygon")
    def test_overlap_and_province_conflict(self):
        self.assertEqual(d.select_record(self.row,self.poly+self.poly,self.names,self.portal)[0],"overlapping_polygons")
        p=[("52","Ordu","Altınordu",self.poly[0][3],self.poly[0][4])]
        self.assertEqual(d.select_record(self.row,p,self.names,self.portal)[0],"province_conflict")
    def test_holdouts(self):
        for ident in d.HOLD:
            self.assertEqual(d.select_record(dict(self.row,id=ident),self.poly,self.names,self.portal)[0],"known_pin_conflict")
    def test_topology_delta_and_reversed_arc(self):
        t={"transform":{"scale":[1,1],"translate":[0,0]},"arcs":[[[0,0],[2,0]],[[2,0],[0,2]],[[0,2],[2,0]],[[0,0],[0,2]]],"objects":{"ilce":{"geometries":[{"type":"Polygon","arcs":[[0,1,-3,-4]],"properties":{"il_kodu":"28","il_adi":"Giresun","ilce_adi":"Dereli"}}]}}}
        parts=list(d.decode(t));self.assertEqual(parts[0][1:3],("Giresun","Dereli"));self.assertTrue(d.inside((1,1),parts[0][4][0]))
    def test_application_identity_and_existing(self):
        with tempfile.TemporaryDirectory() as tmp:
            f=Path(tmp)/"a.json"
            f.write_text(json.dumps({"release":d.PINNED_RELEASE,"margin_m":d.MIN_MARGIN_M,"assignments":{"p":{"city":"Giresun","district":"Dereli","fingerprint":d.source_fingerprint(self.row,self.portal)}}}))
            r=copy.deepcopy(self.row);self.assertEqual(d.apply_approved([r],self.portal,f),1)
            self.assertEqual(r,dict(self.row,district="Dereli"));self.assertEqual(d.apply_approved([r],self.portal,f),0)
            self.assertEqual(d.apply_approved([dict(self.row,lon=38.6)],self.portal,f),0)
            self.assertEqual(d.apply_approved([self.row,dict(self.row)],self.portal,f),0)
            portal=copy.deepcopy(self.portal);portal["https://example.invalid/p"]["adres"]="another"
            self.assertEqual(d.apply_approved([self.row],portal,f),0)
            self.assertEqual(d.apply_approved([self.row],portal,Path(tmp)/"missing"),0)

ROOT=Path(__file__).resolve().parents[1]
class GaziantepDistrictPass2Tests(unittest.TestCase):
    def test_pinned_evidence_and_holdouts(self):
        rows=json.loads((ROOT/'data/yerler.json').read_text(encoding='utf-8'))
        p=json.loads((ROOT/'data/kultur_portali.json').read_text(encoding='utf-8'))
        mapping_path=ROOT/'data/district_assignments.json'
        assignments=json.loads(mapping_path.read_text(encoding='utf-8'))['assignments']
        expected={'kultur-a66a1c899378d47b':'Nurdağı','kultur-4f50fbcff61485b4':'Şahinbey','kultur-089a0c275a93f2dc':'Şahinbey','kultur-01066d0c93d1b08f':'Şahinbey','kultur-8e77fc597d52a64f':'Araban','kultur-d347383322dd2588':'Araban','kultur-79e40cf4bb0852b2':'Şehitkamil','kultur-f965d7e6ca99a249':'Şehitkamil'}
        hold={'kultur-14cd62cf22ef5935','kultur-89231ba629469641','kultur-7d1958945019ca8c'}
        gaz={r['id']:r for r in rows if r['city']=='Gaziantep'}
        self.assertEqual({k for k,v in gaz.items() if not v['district']},hold)
        self.assertTrue(hold.isdisjoint(assignments))
        before=[]
        for ident,district in expected.items():
            r=gaz[ident]; a=assignments[ident]
            self.assertEqual((r['district'],a['district'],a['evidence']['boundary_candidate']),(district,)*3)
            self.assertEqual(a['fingerprint'],d.source_fingerprint(r,p))
            self.assertEqual(a['evidence']['portal_record'],r['kultur_portali_url'][0])
            self.assertTrue(a['evidence']['independent_url'].startswith('https://'))
            raw=dict(r,district='')
            before.append(raw)
            changed=dict(raw,lat=raw['lat']+.001)
            self.assertEqual(d.apply_approved([changed],p,mapping_path),0)
        self.assertEqual(d.apply_approved(before,p,mapping_path),8)
        self.assertEqual(before,[gaz[k] for k in expected])
        ali=assignments['kultur-f965d7e6ca99a249']['evidence']
        self.assertIn('tbmm.gov.tr',ali['independent_url'])
        self.assertIn('sehitkamil.bel.tr',ali['supporting_url'])
        self.assertIn('Şahinbey',ali['conflict_note'])


class KocaeliSakaryaDistrictPassTests(unittest.TestCase):
    def test_manual_official_source_batch(self):
        rows=json.loads((ROOT/'data/yerler.json').read_text(encoding='utf-8'))
        portal=json.loads((ROOT/'data/kultur_portali.json').read_text(encoding='utf-8'))
        mapping=ROOT/'data/district_assignments.json'
        assignments=json.loads(mapping.read_text(encoding='utf-8'))['assignments']
        selected=["kultur-2cf1ea3060436049","kultur-c4e61d471b1d0117","kultur-08989874776f8d2a","kultur-eb8fd6091ee0efeb","kultur-5e928a96929b9cda","kultur-93b7740f2d5ec9b9","kultur-eaf7ef74ba693caf","kultur-00092121b28e8c68","kultur-f7b832e1e07530fa","kultur-779d7f50939b114a","kultur-fd8615b65bb0bddf","kultur-91db7aaf5a60a315","kultur-46bec77b3318d848","kultur-db08d3270ec2893e","kultur-108a4f093250b149","kultur-1ad46eb89cb96b74","kultur-e629140f30540ae9","kultur-604b7300588280b8","kultur-ea383fd71a7e0322","kultur-46d07ef0c4ead99b","kultur-feac8cfba5f91279","kultur-520c89837aa3ca30","kultur-af6247f68018f94a","kultur-56de528a4f43aee0","kultur-1708faccca5825ab"]
        held=["kultur-34f6c98a71edcbd5","kultur-649450b246dcd3b2","kultur-028e568977586745"]
        index={r['id']:r for r in rows}
        self.assertEqual(len(selected),25)
        prior=[]
        for k in selected:
            r=index[k];a=assignments[k];ev=a['evidence']
            self.assertEqual(a['district'],r['district'])
            self.assertEqual(ev['boundary_candidate'],r['district'])
            self.assertGreater(ev['boundary_distance_m'],d.MIN_MARGIN_M)
            self.assertEqual(ev['portal_record'],r['kultur_portali_url'][0])
            self.assertEqual(ev['live_review_url'],ev['portal_record'].replace('www.','beta.'))
            self.assertIn(d.fold(r['district']),d.fold(ev['address_reviewed']))
            self.assertEqual(a['fingerprint'],d.source_fingerprint(r,portal))
            prior.append(dict(r,district=''))
        self.assertEqual(d.apply_approved(prior,portal,mapping),25)
        self.assertEqual(prior,[index[k] for k in selected])
        for k in held:
            self.assertFalse(index[k]['district'])
            self.assertNotIn(k,assignments)

if __name__=="__main__":unittest.main()
