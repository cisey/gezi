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
        resolved="kultur-34f6c98a71edcbd5"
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
        # Later independent Ministry evidence resolved the former Kuzuyayla hold.
        r=index[resolved];a=assignments[resolved];ev=a['evidence']
        self.assertEqual(r['district'],'Kartepe')
        self.assertEqual(a['district'],r['district'])
        self.assertEqual(a['fingerprint'],d.source_fingerprint(r,portal))
        self.assertEqual(ev['independent_url'],'https://ekotaban.tarimorman.gov.tr/alan/250')
        self.assertEqual(ev['boundary_candidate'],'Kartepe')
        self.assertGreater(ev['boundary_distance_m'],d.MIN_MARGIN_M)
        self.assertEqual(ev['official_source_kind'],'named_district')
        raw=dict(r,district='')
        self.assertEqual(d.apply_approved([raw],portal,mapping),1)
        self.assertEqual(raw,r)
        # Second-round official register evidence independently resolved both remaining historical holds.
        newly_resolved={
            'kultur-649450b246dcd3b2':('Taraklı','https://bolge1.tarimorman.gov.tr/Documents/menu-dosyalar/Do%C4%9Fa%20Turizmi%20Master%20Planlar%C4%B1/SAKARYA%20TTMP.pdf#page=134'),
            'kultur-028e568977586745':('Körfez','https://korumakurullari.ktb.gov.tr/TR-298463/kasim-2021.html'),
        }
        for k,(district,url) in newly_resolved.items():
            r=index[k];a=assignments[k];ev=a['evidence']
            self.assertEqual(r['district'],district)
            self.assertEqual(a['district'],district)
            self.assertEqual(a['fingerprint'],d.source_fingerprint(r,portal))
            self.assertEqual(ev['independent_url'],url)
            self.assertEqual(ev['boundary_candidate'],district)
            self.assertGreater(ev['boundary_distance_m'],d.MIN_MARGIN_M)
            self.assertEqual(ev['method'],'manual_second_pass_new_official_named_evidence_and_pinned_geometry')
            raw=dict(r,district='')
            self.assertEqual(d.apply_approved([raw],portal,mapping),1)
            self.assertEqual(raw,r)

class OfficialDistrictPass3Tests(unittest.TestCase):
    def test_40_live_portal_addresses_and_exact_source_fingerprints(self):
        rows=json.loads((ROOT/"data/yerler.json").read_text(encoding="utf-8"))
        portal=json.loads((ROOT/"data/kultur_portali.json").read_text(encoding="utf-8"))
        mapping=ROOT/"data/district_assignments.json"
        assignments=json.loads(mapping.read_text(encoding="utf-8"))["assignments"]
        selected=['kultur-21c417dcf783c673', 'kultur-5c0772884c653e53', 'kultur-55d78c27e457c372', 'kultur-ae7cfd7b201d611d', 'kultur-b98a973013c89ba4', 'kultur-8f7afdf4b6c6722f', 'kultur-3329a8cc482cd9e0', 'kultur-1fe6a37ce40d23b5', 'kultur-e32424d39b46e04a', 'kultur-84942d7d3762d8fd', 'kultur-57aaf46ba8f9b8b3', 'kultur-de8e16c347f048f2', 'kultur-c24ba54f031d5259', 'kultur-7c85670cb9e5efd4', 'kultur-566ec4fa622824d3', 'kultur-e03a2c3f2e26824a', 'kultur-73bb75c063409a51', 'kultur-f1e12a5dd939e15a', 'kultur-54b4dcb0d96c396c', 'kultur-f126d29f90d9d2ba', 'kultur-0542748b80716902', 'kultur-c1276b0a0fc13eaf', 'kultur-f65e8d73a30599ac', 'kultur-0ca43c6d9d6816c1', 'kultur-c54bcbb48de62960', 'kultur-d988164e4a4e9099', 'kultur-d78126abf060f0cb', 'kultur-0cd689e3c831c0a8', 'kultur-ce141069a63ec1c1', 'kultur-b3947e9aad5bd032', 'kultur-1946e3b6ed7e29f1', 'kultur-4310f04488fd2c27', 'kultur-74da0cc1d8053d2f', 'kultur-af69a88eab521a52', 'kultur-aef9781d637e7d41', 'kultur-147799dd04d9a69b', 'kultur-a3f96fd5311c28c1', 'kultur-b74e146a4684447a', 'kultur-7fa01a8a53a58f2c', 'kultur-a4961d3fa0fd0649']
        self.assertEqual(len(set(selected)),40)
        by_id={r["id"]:r for r in rows}
        raw=[]
        for ident in selected:
            r=by_id[ident]; a=assignments[ident]; ev=a["evidence"]
            self.assertEqual(a["district"],r["district"])
            self.assertEqual(a["city"],r["city"])
            self.assertEqual(ev["boundary_candidate"],r["district"])
            self.assertGreater(ev["boundary_distance_m"],d.MIN_MARGIN_M)
            self.assertEqual(ev["portal_record"],r["kultur_portali_url"][0])
            self.assertEqual(ev["live_review_url"],ev["portal_record"].replace("www.","beta."))
            self.assertEqual(" ".join(ev["address_reviewed"].split())," ".join(portal[ev["portal_record"]]["adres"].split()))
            self.assertIn(d.fold(r["district"]),d.fold(ev["address_reviewed"]))
            self.assertEqual(a["fingerprint"],d.source_fingerprint(r,portal))
            raw.append(dict(r,district=""))
            self.assertEqual(d.apply_approved([dict(raw[-1],lat=raw[-1]["lat"]+.001)],portal,mapping),0)
        self.assertEqual(d.apply_approved(raw,portal,mapping),40)
        self.assertEqual(raw,[by_id[k] for k in selected])

class OfficialDistrictPass4Tests(unittest.TestCase):
    def test_40_followup_live_addresses_and_fingerprints(self):
        rows=json.loads((ROOT/"data/yerler.json").read_text(encoding="utf-8"))
        portal=json.loads((ROOT/"data/kultur_portali.json").read_text(encoding="utf-8"))
        mapping=ROOT/"data/district_assignments.json"
        assignments=json.loads(mapping.read_text(encoding="utf-8"))["assignments"]
        selected=['kultur-438e1ae52fdd4304', 'kultur-79e946647f92140b', 'kultur-02d109b3a6e85d04', 'kultur-a54e406ad796949b', 'kultur-10f3ce0c99680727', 'kultur-5008d419410a8aa9', 'kultur-fd5a11a899606234', 'kultur-e3e5e01b4252d5f9', 'kultur-f197ada4b0287373', 'kultur-29762d61a5672d7f', 'kultur-b4b9e2a7919c83d5', 'kultur-77cf445faa475ba5', 'kultur-e4709c5fa33d9f9e', 'kultur-f244dc319b84642f', 'kultur-7e0c2e26c043acab', 'kultur-b14c7d45c6d1a33c', 'kultur-0142f4a618d19e26', 'kultur-5ab73a1aabf86b13', 'kultur-893f4a89e5db3f3d', 'kultur-f67dd4c7e41bcfe7', 'kultur-1b7d7028e8edaa61', 'kultur-bf7d9ab9a218975f', 'kultur-867470b818ea1aa6', 'kultur-a29d3a5f8598b86c', 'kultur-d3804dc3d8ad3bf7', 'kultur-e55a5e0994c33e1c', 'kultur-2a133c54122e6016', 'kultur-f677e8b518e8108b', 'kultur-3dddb563275d70cf', 'kultur-318f474c220b977d', 'kultur-1a3553108a6eb914', 'kultur-6c768d56761144c0', 'kultur-5a9fc505b6b8f7e4', 'kultur-0909a7fcce426deb', 'kultur-afbfac803dd66d9e', 'kultur-1a8e54f1d960d47e', 'kultur-879e66b1e3e2e398', 'kultur-d3ae7fde1be90a01', 'kultur-1f5c478831d969dc', 'kultur-2748b61a5587ef0c']
        self.assertEqual(len(set(selected)),40)
        by_id={r["id"]:r for r in rows}
        raw=[]
        for ident in selected:
            r=by_id[ident]; a=assignments[ident]; ev=a["evidence"]
            self.assertEqual(a["district"],r["district"])
            self.assertEqual(a["city"],r["city"])
            self.assertEqual(ev["boundary_candidate"],r["district"])
            self.assertGreater(ev["boundary_distance_m"],d.MIN_MARGIN_M)
            self.assertEqual(ev["portal_record"],r["kultur_portali_url"][0])
            self.assertEqual(ev["live_review_url"],ev["portal_record"].replace("www.","beta."))
            self.assertEqual(" ".join(ev["address_reviewed"].split())," ".join(portal[ev["portal_record"]]["adres"].split()))
            self.assertIn(d.fold(r["district"]),d.fold(ev["address_reviewed"]))
            self.assertEqual(a["fingerprint"],d.source_fingerprint(r,portal))
            raw.append(dict(r,district=""))
            self.assertEqual(d.apply_approved([dict(raw[-1],lat=raw[-1]["lat"]+.001)],portal,mapping),0)
        self.assertEqual(d.apply_approved(raw,portal,mapping),40)
        self.assertEqual(raw,[by_id[k] for k in selected])

class OfficialDistrictPass5Tests(unittest.TestCase):
    def test_23_live_addresses_and_exact_source_fingerprints(self):
        rows=json.loads((ROOT/"data/yerler.json").read_text(encoding="utf-8"))
        portal=json.loads((ROOT/"data/kultur_portali.json").read_text(encoding="utf-8"))
        mapping=ROOT/"data/district_assignments.json"
        assignments=json.loads(mapping.read_text(encoding="utf-8"))["assignments"]
        selected=['kultur-2f803c04ee5dd783', 'kultur-6489fc10925430ef', 'kultur-a85a72b669751885', 'kultur-20e85e35aff4e3da', 'kultur-7439bee47724d2d6', 'kultur-a4b815834c64a8fe', 'kultur-773859bc0c1dc0ba', 'kultur-8576f9efd9293500', 'kultur-9eac79406ec6afc0', 'kultur-a2b3949f89e2d2c4', 'kultur-8c77628b5aa03bd6', 'kultur-5e631be8ae57a68a', 'kultur-9be620e0e423d916', 'kultur-f8372dd82e48927f', 'kultur-706f189a477355bc', 'kultur-e0cdf74d78b37879', 'kultur-e70a463f0ed70575', 'kultur-bc11f5107c534747', 'kultur-e870cca15c4a4da6', 'kultur-beb47d66fcb03b65', 'kultur-912317a6c774c66b', 'kultur-fcef359b12857af7', 'kultur-96de256aad4bff91']
        self.assertEqual(len(set(selected)),23)
        by_id={r["id"]:r for r in rows}
        raw=[]
        for ident in selected:
            r=by_id[ident]; a=assignments[ident]; ev=a["evidence"]
            self.assertEqual(a["district"],r["district"])
            self.assertEqual(a["city"],r["city"])
            self.assertEqual(d.fold(ev["boundary_candidate"]),d.fold(r["district"]))
            self.assertGreater(ev["boundary_distance_m"],d.MIN_MARGIN_M)
            self.assertEqual(ev["portal_record"],r["kultur_portali_url"][0])
            self.assertEqual(ev["live_review_url"],ev["portal_record"].replace("www.","beta."))
            self.assertEqual(" ".join(ev["address_reviewed"].split())," ".join(portal[ev["portal_record"]]["adres"].split()))
            self.assertIn(d.fold(r["district"]),d.fold(ev["address_reviewed"]))
            self.assertEqual(a["fingerprint"],d.source_fingerprint(r,portal))
            raw.append(dict(r,district=""))
            self.assertEqual(d.apply_approved([dict(raw[-1],lat=raw[-1]["lat"]+.001)],portal,mapping),0)
        self.assertEqual(d.apply_approved(raw,portal,mapping),23)
        self.assertEqual(raw,[by_id[k] for k in selected])
        self.assertEqual(by_id["kultur-a4b815834c64a8fe"]["district"],"Kahta")

class MerkezDistrictPass6Tests(unittest.TestCase):
    def test_30_live_administrative_merkez_addresses(self):
        rows=json.loads((ROOT/"data/yerler.json").read_text(encoding="utf-8"))
        portal=json.loads((ROOT/"data/kultur_portali.json").read_text(encoding="utf-8"))
        mapping=ROOT/"data/district_assignments.json"
        assignments=json.loads(mapping.read_text(encoding="utf-8"))["assignments"]
        selected=['kultur-59ed80a0761489dc', 'kultur-e5540d8db4e74013', 'kultur-a455bf7cb7a8472c', 'kultur-b17fe8f22771b1c6', 'kultur-cbdc30b235c22fc9', 'kultur-8689f13f5e99a3c9', 'kultur-d86503b575ad2577', 'kultur-586922a26e864384', 'kultur-c7ef7a8d534e60db', 'kultur-a6cc958f217b3b9b', 'kultur-e105496a8cfd001d', 'kultur-bc9c718c590e3d7a', 'kultur-0c673c929511054e', 'kultur-a8883c95ed2b8b44', 'kultur-2ef450534ae75371', 'kultur-c423d576913592cf', 'kultur-57e5e734d4135eff', 'kultur-8742b2254713ed42', 'kultur-98186ab934ee0a7e', 'kultur-6e96aaeb37ff4096', 'kultur-549700aa64e9b5b6', 'kultur-d574b494458f32f4', 'kultur-72f2f9bb16364937', 'kultur-2ca6e8bc448c0b5f', 'kultur-11a01ed0faa4046f', 'kultur-77945b84babdda4c', 'kultur-05c509981fa55021', 'kultur-e2dd247d70ea0e54', 'kultur-5cacb06d24d18f2e', 'kultur-3c73a8e3c081cafe']
        self.assertEqual(len(set(selected)),30)
        by_id={r["id"]:r for r in rows}
        raw=[]
        for ident in selected:
            r=by_id[ident]; a=assignments[ident]; ev=a["evidence"]
            self.assertEqual((a["district"],r["district"],ev["boundary_candidate"]),("Merkez",)*3)
            self.assertEqual(a["city"],r["city"])
            self.assertGreater(ev["boundary_distance_m"],d.MIN_MARGIN_M)
            self.assertEqual(ev["portal_record"],r["kultur_portali_url"][0])
            self.assertEqual(ev["live_review_url"],ev["portal_record"].replace("www.","beta."))
            self.assertEqual(" ".join(ev["address_reviewed"].split())," ".join(portal[ev["portal_record"]]["adres"].split()))
            self.assertIn("merkez",d.fold(ev["address_reviewed"]))
            self.assertEqual(a["fingerprint"],d.source_fingerprint(r,portal))
            raw.append(dict(r,district=""))
            self.assertEqual(d.apply_approved([dict(raw[-1],lat=raw[-1]["lat"]+.001)],portal,mapping),0)
        self.assertEqual(d.apply_approved(raw,portal,mapping),30)
        self.assertEqual(raw,[by_id[k] for k in selected])

class MerkezDistrictPass7Tests(unittest.TestCase):
    def test_20_live_administrative_merkez_addresses(self):
        rows=json.loads((ROOT/"data/yerler.json").read_text(encoding="utf-8"))
        portal=json.loads((ROOT/"data/kultur_portali.json").read_text(encoding="utf-8"))
        mapping=ROOT/"data/district_assignments.json"
        assignments=json.loads(mapping.read_text(encoding="utf-8"))["assignments"]
        selected=['kultur-24b1e3f54ad6aed7', 'kultur-1b5f426b37c6a997', 'kultur-f63a9c1075f04c73', 'kultur-febc1333c0ae4bca', 'kultur-854895441fa986d5', 'kultur-997b16980b82abc3', 'kultur-ca4dc159ec554a5b', 'kultur-a1b2539e04a205d2', 'kultur-a3b94a606099e28e', 'kultur-277c9cbbe1054956', 'kultur-b3dc9c0b1ae8b2bc', 'kultur-23f17d8413635381', 'kultur-8cbb71f3022b30bc', 'kultur-aac07e0010d6ec72', 'kultur-21301daada40be66', 'kultur-128bb408af0d5568', 'kultur-d169e312d698443e', 'kultur-a138680372f14933', 'kultur-2480143e4259e62b', 'kultur-93f2b7bf7728c0b8']
        self.assertEqual(len(set(selected)),20)
        by_id={r["id"]:r for r in rows}
        raw=[]
        for ident in selected:
            r=by_id[ident]; a=assignments[ident]; ev=a["evidence"]
            self.assertEqual((a["district"],r["district"],ev["boundary_candidate"]),("Merkez",)*3)
            self.assertEqual(a["city"],r["city"])
            self.assertGreater(ev["boundary_distance_m"],d.MIN_MARGIN_M)
            self.assertEqual(ev["portal_record"],r["kultur_portali_url"][0])
            self.assertEqual(ev["live_review_url"],ev["portal_record"].replace("www.","beta."))
            self.assertEqual(" ".join(ev["address_reviewed"].split())," ".join(portal[ev["portal_record"]]["adres"].split()))
            self.assertIn("merkez",d.fold(ev["address_reviewed"]))
            self.assertEqual(a["fingerprint"],d.source_fingerprint(r,portal))
            raw.append(dict(r,district=""))
            self.assertEqual(d.apply_approved([dict(raw[-1],lat=raw[-1]["lat"]+.001)],portal,mapping),0)
        self.assertEqual(d.apply_approved(raw,portal,mapping),20)
        self.assertEqual(raw,[by_id[k] for k in selected])


class NearBoundaryOfficialDistrictTests(unittest.TestCase):
    def test_explicit_administrative_labels_not_pin_confirmation(self):
        rows=json.loads((ROOT/"data/yerler.json").read_text(encoding="utf-8"))
        portal=json.loads((ROOT/"data/kultur_portali.json").read_text(encoding="utf-8"))
        mapping=ROOT/"data/district_assignments.json"
        a=json.loads(mapping.read_text(encoding="utf-8"))["assignments"]
        selected=['kultur-2203e2db2154094a', 'kultur-ea8c9eed40d1618d', 'kultur-ef6d4d3fb89643f1', 'kultur-950eedbeeba99669', 'kultur-9c0a5da67a34dbde', 'kultur-4831c62e442a0806', 'kultur-16859e5471d387e8', 'kultur-44e6e7df1590a5a7', 'kultur-fd70bc8762d99d2d', 'kultur-7b40e13df7ae8e74', 'kultur-d71264377bcb993d', 'kultur-6271e088ac9d643e', 'kultur-dfb5f3f9e891f0eb', 'kultur-7124e83129875b10', 'kultur-760c01c5d3f57607', 'kultur-510fa3f164bcdfa3', 'kultur-aff385f53fc974ae', 'kultur-c2285650c9688629', 'kultur-1c5fa45147ad30a6', 'kultur-fdcf4fd73b5d8e2a', 'kultur-51c713827457ed42', 'kultur-1996173bb4aa4400', 'kultur-fdf4866519f15022', 'kultur-53a950950cb6c75b', 'kultur-86eb716f185996fb', 'kultur-02af40e07fccea2c', 'kultur-9d6b3249b5677e1e', 'kultur-d7aba604c8cfffec', 'kultur-472f3ae62b972486', 'kultur-ef4a9b5d4d7c2a0e', 'kultur-6765b517291cba0b', 'kultur-d5c2a0880150e425', 'kultur-e01bb5da44d5601e', 'kultur-0f80ffed7f43ea81', 'kultur-fecb31e34421d732', 'kultur-39c93af822c4039d', 'kultur-3bf8f8b6313759fd', 'kultur-486bc78dec64eff6', 'kultur-c76a1168653827b3', 'kultur-590ffdf22ec32948', 'kultur-7c1c56770731b812', 'kultur-c4426ff92ceaa1be', 'kultur-43030174c470c72e', 'kultur-13d6f7f24271e0b1', 'kultur-3ae7b18b57595fd1', 'kultur-6954ddc4d3fe3041', 'kultur-8453a46b4fb16f56', 'kultur-a82e4b6241a6ff5f', 'kultur-89983fde36189e5c', 'kultur-6c002828f9c6b2fa', 'kultur-6b97c758420b7a09', 'kultur-eab2ffabc7cc8f5e', 'kultur-11bbe501ea277be9', 'kultur-b7a49eb079552869', 'kultur-914311d15b3f8275', 'kultur-2bfa605e8cc9357d', 'kultur-783b5fd2d2b12e87', 'kultur-d764fcc5c02fdde0', 'kultur-466f213f57c73e8e', 'kultur-d72e46c1ebdbfba4', 'kultur-54fa16a11c38f8fe', 'kultur-62211d37c2bacff8', 'kultur-6b32f55d34074f91', 'kultur-0991d52efe279f00', 'kultur-010ff01d9ee58871', 'kultur-fe39e3d452b904f3', 'kultur-3e7633ddf881dabd', 'kultur-da68ec7e9a951de4', 'kultur-3d26c770d2d35bd8', 'kultur-31b65576db3d502b', 'kultur-7da5df4545a141d8', 'kultur-e90135fc050afd3f', 'kultur-e41c07f613599ab3']
        by={r["id"]:r for r in rows}
        self.assertEqual(len(set(selected)),73)
        raw=[]
        for ident in selected:
            r=by[ident]; x=a[ident]; ev=x["evidence"]
            self.assertEqual(ev["method"],"manual_exact_official_named_district_near_boundary_pin_not_verified")
            self.assertEqual(ev["official_source_kind"],"named_district")
            self.assertEqual(x["district"],r["district"])
            self.assertEqual(x["city"],r["city"])
            self.assertEqual(d.fold(ev["boundary_candidate"]),d.fold(r["district"]))
            self.assertGreaterEqual(ev["boundary_distance_m"],0)
            self.assertLessEqual(ev["boundary_distance_m"],d.MIN_MARGIN_M)
            self.assertEqual(d.MIN_MARGIN_M,150)
            self.assertEqual(ev["portal_record"],r["kultur_portali_url"][0])
            self.assertEqual(ev["archive_address"],portal[ev["portal_record"]]["adres"])
            self.assertTrue(ev["independent_url"].startswith("https://"))
            self.assertTrue(ev["independent_summary"])
            self.assertEqual(x["fingerprint"],d.source_fingerprint(r,portal))
            raw.append(dict(r,district=""))
            self.assertEqual(d.apply_approved([dict(raw[-1],lat=raw[-1]["lat"]+.001)],portal,mapping),0)
        self.assertEqual(d.apply_approved(raw,portal,mapping),73)
        self.assertEqual(raw,[by[k] for k in selected])


class FinalFirstPassDistrictTests(unittest.TestCase):
    def test_official_resolved_conflicts_and_coast_labels_not_pin_confirmation(self):
        rows=json.loads((ROOT/"data/yerler.json").read_text(encoding="utf-8"))
        portal=json.loads((ROOT/"data/kultur_portali.json").read_text(encoding="utf-8"))
        mapping=ROOT/"data/district_assignments.json"
        a=json.loads(mapping.read_text(encoding="utf-8"))["assignments"]
        selected=['kultur-1cd469c0fd99a422', 'kultur-48174d8897cf0587', 'kultur-7eab616644aab23e', 'kultur-120f1db79f6adf14', 'kultur-aa0c63336030d13b', 'kultur-e811f3432615ccde', 'kultur-9d3f5dbae973d19f', 'kultur-9b870b265d9cd742', 'kultur-8ffda4b4386b86b6', 'kultur-8cb946079233e5f1', 'kultur-ec48c8ff43bba624', 'kultur-c9901188a4c37e26', 'kultur-53fad4785c8d82ba', 'kultur-1191a6fbc5501a8b', 'kultur-1cbb2006c108894f', 'kultur-c4f9e12f12632acf', 'kultur-c961127b2f48d03a', 'kultur-0838bd2032850381', 'kultur-ea1533434b371ffb', '4835', 'kultur-cf6eb6c6a2608b11', '4204', 'kultur-eb7b2037700a6e47', 'kultur-f3cb255bb7ee241c', '4777', 'osm-way-103821246']
        by={r["id"]:r for r in rows}
        self.assertEqual(len(set(selected)),26)
        raw=[]; counts={}
        for ident in selected:
            r=by[ident]; x=a[ident]; ev=x["evidence"]
            status=ev["geometry_status"]
            counts[status]=counts.get(status,0)+1
            self.assertEqual(x["district"],r["district"])
            self.assertEqual(x["city"],r["city"])
            if status=="address_conflict":
                self.assertEqual(ev["method"],"manual_exact_official_resolved_address_conflict_pin_not_verified")
                self.assertEqual(d.fold(ev["boundary_candidate"]),d.fold(r["district"]))
                self.assertGreater(ev["boundary_distance_m"],d.MIN_MARGIN_M)
                self.assertTrue(ev["archive_district_evidence"])
            else:
                self.assertEqual(status,"no_polygon")
                self.assertEqual(ev["method"],"manual_exact_official_coast_island_no_polygon_pin_not_verified")
                self.assertIsNone(ev["boundary_candidate"])
                self.assertIsNone(ev["boundary_distance_m"])
                self.assertEqual(ev["nearest_boundary"]["city"],r["city"])
                self.assertEqual(d.fold(ev["nearest_boundary"]["district"]),d.fold(r["district"]))
                self.assertGreaterEqual(ev["nearest_boundary"]["distance_m"],0)
            self.assertEqual(d.MIN_MARGIN_M,150)
            self.assertEqual(ev["portal_record"],r["kultur_portali_url"][0])
            self.assertEqual(ev["archive_address"],portal[ev["portal_record"]]["adres"])
            self.assertTrue(ev["independent_url"].startswith("https://"))
            self.assertTrue(ev["independent_summary"])
            self.assertEqual(x["fingerprint"],d.source_fingerprint(r,portal))
            raw.append(dict(r,district=""))
            self.assertEqual(d.apply_approved([dict(raw[-1],lat=raw[-1]["lat"]+.001)],portal,mapping),0)
        self.assertEqual(counts,{"address_conflict":12,"no_polygon":14})
        self.assertEqual(d.apply_approved(raw,portal,mapping),26)
        self.assertEqual(raw,[by[k] for k in selected])
        for ident in d.HOLD:
            self.assertFalse(by[ident].get("district"))
            self.assertNotIn(ident,a)


class SecondPassOfficialDistrictTests(unittest.TestCase):
    def test_new_evidence_geometry_and_fingerprint(self):
        rows=json.loads((ROOT/"data/yerler.json").read_text(encoding="utf-8"))
        portal=json.loads((ROOT/"data/kultur_portali.json").read_text(encoding="utf-8"))
        mapping=ROOT/"data/district_assignments.json"
        a=json.loads(mapping.read_text(encoding="utf-8"))["assignments"]
        selected=['kultur-9baf53dc3f31045a', 'kultur-4663c34467f4965e', 'kultur-0b82fd8da909302a', 'kultur-a771f14287cf5e88', 'kultur-04ff791f87a852c5', 'kultur-8ee07a9464b6146b', 'kultur-307fec77080c99e3', 'kultur-c23af812f228eea4', 'kultur-cba0416afaa5ad43', 'kultur-6848373a59c1dad5', 'kultur-f02b6f8b2ab2bae7', 'kultur-128060d5963b8b04', 'kultur-18cb2ce8c1f226a5', 'kultur-db676ec2fbe54583', 'kultur-835cf2e13e1c231e', 'kultur-c48977bee98a2369', 'kultur-73ab4de2a16dc4b4', 'kultur-8daf425fba975ce5', 'kultur-329ecfb198f3fd67', 'kultur-87e3a89168531023', 'kultur-cdf5e680751d901a', 'kultur-09d2f25f11ead67d', 'kultur-aa8b70d5d84ed23d', 'kultur-e05c85aec42dabc9', 'kultur-092f8c8b702bb7a3', 'kultur-64853da6044d406f', 'kultur-490fa4071463ada9', 'kultur-028e568977586745', 'kultur-62ec7b29991e6912', 'kultur-ca26c85b94874b34', 'kultur-0b476e4dc78d32dc', 'kultur-46465bb9c1f86e47', 'kultur-677f40d996963626', 'kultur-6eefda6fba5fab64', 'kultur-649450b246dcd3b2', 'kultur-7f632bf53983ab4b', 'kultur-37fa24fdf0fa945d', 'kultur-6d38ea159858221b', 'kultur-8c7e21d9c4effa75', 'kultur-a97e8e33ee5210f8', 'kultur-056ca38a47ba4f47', 'kultur-cacc1075641a065f', 'kultur-5b3b46b01b9c30ac']
        by={r["id"]:r for r in rows}
        self.assertEqual(len(set(selected)),43)
        raw=[]
        for ident in selected:
            r=by[ident];x=a[ident];ev=x["evidence"]
            self.assertEqual(ev["geometry_status"],"geometry_only")
            self.assertEqual(ev["method"],"manual_second_pass_new_official_named_evidence_and_pinned_geometry")
            self.assertEqual(x["district"],r["district"])
            self.assertEqual(x["city"],r["city"])
            self.assertEqual(d.fold(ev["boundary_candidate"]),d.fold(r["district"]))
            self.assertGreater(ev["boundary_distance_m"],d.MIN_MARGIN_M)
            self.assertEqual(d.MIN_MARGIN_M,150)
            self.assertEqual(ev["portal_record"],r["kultur_portali_url"][0])
            self.assertEqual(ev["archive_address"],portal[ev["portal_record"]]["adres"])
            self.assertTrue(ev["independent_url"].startswith("https://"))
            self.assertTrue(ev["independent_summary"])
            self.assertTrue(ev["prior_hold_reason"])
            self.assertTrue(ev["prior_review"])
            self.assertEqual(x["fingerprint"],d.source_fingerprint(r,portal))
            raw.append(dict(r,district=""))
            self.assertEqual(d.apply_approved([dict(raw[-1],lat=raw[-1]["lat"]+.001)],portal,mapping),0)
        self.assertEqual(d.apply_approved(raw,portal,mapping),43)
        self.assertEqual(raw,[by[k] for k in selected])


class SecondPassRemainingDistrictTests(unittest.TestCase):
    def test_second_pass_coast_boundary_and_address_labels(self):
        rows=json.loads((ROOT/"data/yerler.json").read_text(encoding="utf-8"))
        portal=json.loads((ROOT/"data/kultur_portali.json").read_text(encoding="utf-8"))
        mapping=ROOT/"data/district_assignments.json"
        assignments=json.loads(mapping.read_text(encoding="utf-8"))["assignments"]
        selected=['1272', 'kultur-4c683f45e841152b', 'kultur-8c25a09a2d60542c', 'kultur-73a84c7eb3bec58b', 'kultur-e97f5228e9f4f77c', 'kultur-9136e9ae950d9e2d', 'kultur-842573816effb831', 'kultur-a70a41b385192f4a', 'kultur-7d94d79330404a9a', 'kultur-f985bf0385cc89cd', 'kultur-c40f4d1c74000216', 'kultur-9ace7311aa3b19a3', 'kultur-ca282694afc625d7', 'kultur-129b345e15265424', '6131', '5065', '4453']
        by={r["id"]:r for r in rows}
        self.assertEqual(len(set(selected)),17)
        raw=[];counts={}
        for ident in selected:
            r=by[ident];x=assignments[ident];ev=x["evidence"];status=ev["geometry_status"]
            counts[status]=counts.get(status,0)+1
            self.assertEqual(x["city"],r["city"])
            self.assertEqual(x["district"],r["district"])
            self.assertEqual(d.MIN_MARGIN_M,150)
            if status=="no_polygon":
                self.assertEqual(ev["method"],"manual_second_pass_two_official_coast_existing_identity_no_polygon_pin_not_verified")
                self.assertIsNone(ev["boundary_candidate"]);self.assertIsNone(ev["boundary_distance_m"])
                self.assertEqual(ev["nearest_boundary"]["city"],r["city"])
                self.assertEqual(d.fold(ev["nearest_boundary"]["district"]),d.fold(r["district"]))
                self.assertGreaterEqual(ev["nearest_boundary"]["distance_m"],0)
                self.assertFalse(ev["portal_record"]);self.assertFalse(ev["archive_address"])
                self.assertEqual(ev["existing_identity"]["wikidata_id"],r["wikidata_id"])
                self.assertEqual(ev["existing_identity"]["wikipedia_tr"],r["wikipedia_tr"])
                self.assertEqual(sum(z.get("wikidata_id")==r["wikidata_id"] for z in rows),1)
            else:
                self.assertEqual(d.fold(ev["boundary_candidate"]),d.fold(r["district"]))
                self.assertEqual(ev["portal_record"],r["kultur_portali_url"][0])
                self.assertEqual(ev["archive_address"],portal[ev["portal_record"]]["adres"])
                if status=="near_boundary":
                    self.assertEqual(ev["method"],"manual_second_pass_exact_official_near_boundary_pin_not_verified")
                    self.assertGreaterEqual(ev["boundary_distance_m"],0)
                    self.assertLessEqual(ev["boundary_distance_m"],d.MIN_MARGIN_M)
                else:
                    self.assertEqual(status,"address_conflict")
                    self.assertEqual(ev["method"],"manual_exact_official_resolved_address_conflict_pin_not_verified")
                    self.assertGreater(ev["boundary_distance_m"],d.MIN_MARGIN_M)
                    self.assertTrue(ev["archive_district_evidence"])
            self.assertTrue(ev["independent_url"].startswith("https://"))
            self.assertTrue(ev["supporting_url"].startswith("https://"))
            self.assertNotEqual(ev["independent_url"],ev["supporting_url"])
            self.assertEqual(x["fingerprint"],d.source_fingerprint(r,portal))
            raw.append(dict(r,district=""))
            self.assertEqual(d.apply_approved([dict(raw[-1],lat=raw[-1]["lat"]+.001)],portal,mapping),0)
        self.assertEqual(counts,{"near_boundary":13,"no_polygon":3,"address_conflict":1})
        self.assertEqual(d.apply_approved(raw,portal,mapping),17)
        self.assertEqual(raw,[by[k] for k in selected])
        self.assertFalse(by["kultur-89231ba629469641"]["district"])
        self.assertNotIn("kultur-89231ba629469641",assignments)


class ThirdPassIndependentDistrictTests(unittest.TestCase):
    def test_exact_official_district_without_pin_change(self):
        rows=json.loads((ROOT/"data/yerler.json").read_text(encoding="utf-8"))
        portal=json.loads((ROOT/"data/kultur_portali.json").read_text(encoding="utf-8"))
        mapping=ROOT/"data/district_assignments.json"
        assignments=json.loads(mapping.read_text(encoding="utf-8"))["assignments"]
        by={r["id"]:r for r in rows}
        selected=['kultur-879a1d7e289a4580', 'kultur-97f26a75a2b6e6c4', 'kultur-e7892da200f15914', 'kultur-a470d4fa3292bf37', 'kultur-a16aa3c6e5c7e3d2', 'kultur-acb6937d6f06fb6d', 'kultur-dc62f23f7ba0e2f7', 'kultur-ca90280c7102bfbd']
        self.assertEqual(len(selected),8)
        raw=[]
        for ident in selected:
            r=by[ident];x=assignments[ident];ev=x["evidence"]
            self.assertEqual(x["district"],r["district"])
            self.assertEqual(x["city"],r["city"])
            self.assertEqual(ev["method"],"manual_third_pass_new_official_named_district_existing_pin_unverified")
            self.assertFalse(ev["boundary_rechecked"]);self.assertFalse(ev["coordinates_changed"])
            self.assertEqual(ev["prior_status"],"geometry_only")
            self.assertEqual(d.fold(ev["prior_candidate"]),d.fold(r["district"]))
            self.assertEqual(ev["portal_record"],r["kultur_portali_url"][0])
            self.assertEqual(ev["archive_address"],portal[ev["portal_record"]]["adres"])
            self.assertTrue(ev["independent_url"].startswith("https://"))
            self.assertTrue(ev["supporting_url"].startswith("https://"))
            self.assertNotEqual(ev["independent_url"],ev["supporting_url"])
            self.assertTrue(ev["identity_review"]);self.assertTrue(ev["prior_hold_reason"])
            self.assertEqual(x["fingerprint"],d.source_fingerprint(r,portal))
            raw.append(dict(r,district=""))
            self.assertEqual(d.apply_approved([dict(raw[-1],lat=raw[-1]["lat"]+.001)],portal,mapping),0)
        self.assertEqual(d.apply_approved(raw,portal,mapping),8)
        self.assertEqual(raw,[by[k] for k in selected])
        for ident in ("kultur-13ab80a336e8ab3b","kultur-30be306acb03b23d","kultur-2df377b33009a18a","kultur-2d8f9b6130f78477"):
            self.assertFalse(by[ident]["district"]);self.assertNotIn(ident,assignments)


class ThirdPassFurtherEvidenceTests(unittest.TestCase):
    def test_four_exact_labels_preserve_everything_else(self):
        rows=json.loads((ROOT/"data/yerler.json").read_text(encoding="utf-8"))
        portal=json.loads((ROOT/"data/kultur_portali.json").read_text(encoding="utf-8"))
        mapping=ROOT/"data/district_assignments.json"
        assignments=json.loads(mapping.read_text(encoding="utf-8"))["assignments"]
        by={r["id"]:r for r in rows}
        expected={'kultur-e748cac1466bd090': ('Altındağ', 'geometry_only'), 'kultur-7acf532c1a8eb1ff': ('Taraklı', 'near_boundary'), 'kultur-a2041c30c7bc1020': ('Yıldırım', 'address_conflict'), 'kultur-fc5a20ce13fbeab1': ('Merkez', 'geometry_only')}
        raw=[]
        for ident,(district,status) in expected.items():
            r=by[ident];a=assignments[ident]; ev=a["evidence"]
            self.assertEqual(r["district"],district)
            self.assertEqual(r["district"],a["district"])
            self.assertEqual(r["city"],a["city"])
            self.assertEqual(ev["method"],"manual_third_pass_followup_official_named_district_existing_pin_unverified")
            self.assertEqual(ev["prior_status"],status)
            self.assertEqual(d.fold(ev["prior_candidate"]),d.fold(district))
            self.assertFalse(ev["boundary_rechecked"]);self.assertFalse(ev["coordinates_changed"])
            self.assertEqual(ev["portal_record"],r["kultur_portali_url"][0])
            self.assertEqual(ev["archive_address"],portal[ev["portal_record"]]["adres"])
            self.assertTrue(ev["independent_url"].startswith("https://"))
            self.assertTrue(ev["supporting_url"].startswith("https://"))
            self.assertNotEqual(ev["independent_url"],ev["supporting_url"])
            self.assertEqual(a["fingerprint"],d.source_fingerprint(r,portal))
            raw.append(dict(r,district=""))
            self.assertEqual(d.apply_approved([dict(raw[-1],lat=raw[-1]["lat"]+.001)],portal,mapping),0)
        self.assertEqual(d.apply_approved(raw,portal,mapping),4)
        self.assertEqual(raw,[by[k] for k in expected])
        # Atlantı Köyü: resmî FKA iki belge ile yeni atama; MuseHeldFinalReviewTests test eder.
        for ident in ("kultur-5a5c9b54e80d79b0","kultur-556786727dbf7fbd"):
            self.assertFalse(by[ident]["district"]);self.assertNotIn(ident,assignments)


class ThirdPassFinalEvidenceTests(unittest.TestCase):
    def test_four_exact_labels_preserve_existing_pin_and_absent_archive(self):
        rows=json.loads((ROOT/"data/yerler.json").read_text(encoding="utf-8"))
        portal=json.loads((ROOT/"data/kultur_portali.json").read_text(encoding="utf-8"))
        mapping=ROOT/"data/district_assignments.json"
        assignments=json.loads(mapping.read_text(encoding="utf-8"))["assignments"]
        by={r["id"]:r for r in rows}
        expected={'121': ('Balçova', 'no_polygon'), '3988': ('Balçova', 'no_polygon'), 'kultur-6669a3b3dfb1eeb5': ('Sason', 'geometry_only'), 'kultur-4b7e844dd8f23de5': ('Mazgirt', 'geometry_only')}
        raw=[]
        for ident,(district,status) in expected.items():
            r=by[ident];a=assignments[ident];ev=a["evidence"]
            self.assertEqual(r["district"],district)
            self.assertEqual(r["district"],a["district"])
            self.assertEqual(r["city"],a["city"])
            self.assertEqual(ev["method"],"manual_third_pass_final_official_named_district_existing_pin_unverified")
            self.assertEqual(ev["prior_status"],status)
            self.assertFalse(ev["boundary_rechecked"]);self.assertFalse(ev["coordinates_changed"])
            if status=="no_polygon":
                self.assertFalse(ev["archive_present"])
                self.assertEqual(ev["portal_record"],"")
                self.assertEqual(ev["archive_address"],"")
                self.assertEqual(ev["prior_candidate"],"-")
            else:
                self.assertTrue(ev["archive_present"])
                self.assertEqual(ev["portal_record"],r["kultur_portali_url"][0])
                self.assertEqual(ev["archive_address"],portal[ev["portal_record"]]["adres"])
                self.assertEqual(d.fold(ev["prior_candidate"]),d.fold(district))
            self.assertTrue(ev["independent_url"].startswith("https://"))
            self.assertTrue(ev["supporting_url"].startswith("https://"))
            self.assertNotEqual(ev["independent_url"],ev["supporting_url"])
            self.assertEqual(a["fingerprint"],d.source_fingerprint(r,portal))
            raw.append(dict(r,district=""))
            self.assertEqual(d.apply_approved([dict(raw[-1],lat=raw[-1]["lat"]+.001)],portal,mapping),0)
        self.assertEqual(d.apply_approved(raw,portal,mapping),4)
        self.assertEqual(raw,[by[k] for k in expected])
        self.assertNotEqual(by["121"]["wikidata_id"],by["3988"]["wikidata_id"])
        self.assertNotEqual((by["121"]["lat"],by["121"]["lon"]),(by["3988"]["lat"],by["3988"]["lon"]))
        self.assertEqual(by["121"]["district"],by["3988"]["district"])
        # Atlantı Köyü: resmî FKA iki belge ile yeni atama; MuseHeldFinalReviewTests test eder.
        for ident in ("kultur-5a5c9b54e80d79b0","kultur-556786727dbf7fbd"):
            self.assertFalse(by[ident]["district"]);self.assertNotIn(ident,assignments)


class MuseIndependentReviewTests(unittest.TestCase):
    def test_twelve_exact_labels_and_retained_conflicts(self):
        rows=json.loads((ROOT/"data/yerler.json").read_text(encoding="utf-8"))
        portal=json.loads((ROOT/"data/kultur_portali.json").read_text(encoding="utf-8"))
        mapping=ROOT/"data/district_assignments.json"
        assignments=json.loads(mapping.read_text(encoding="utf-8"))["assignments"]
        by={r["id"]:r for r in rows}
        expected={'kultur-f2cf51c6b70b7812': ('Manavgat', 'near_boundary'), 'kultur-fceb54a161c70087': ('Merkez', 'geometry_only'), 'kultur-90d4fb6cc3549b25': ('Merkez', 'near_boundary'), 'kultur-9edecd81585649cb': ('Dulkadiroğlu', 'near_boundary'), 'kultur-2cfdb8f4af04d13b': ('Darıca', 'near_boundary'), 'kultur-baa60ac42b14cfaa': ('Aydıncık', 'near_boundary'), 'kultur-c4b25764fb0f52b3': ('Süleymanpaşa', 'geometry_only'), 'kultur-d585455acf3d0b34': ('Kozlu', 'near_boundary'), 'kultur-867232c1a978ba41': ('Merkez', 'geometry_only'), 'kultur-bbb127b4e7b73471': ('Beyoğlu', 'near_boundary'), 'kultur-fa163ef2e61271eb': ('Dulkadiroğlu', 'near_boundary'), 'kultur-de8bcc809946b8ae': ('Dulkadiroğlu', 'near_boundary')}
        raw=[]
        for ident,(district,status) in expected.items():
            r=by[ident];a=assignments[ident];ev=a["evidence"]
            self.assertEqual(r["district"],district)
            self.assertEqual(r["district"],a["district"])
            self.assertEqual(r["city"],a["city"])
            self.assertEqual(ev["method"],"manual_muse_crosscheck_official_named_district_existing_pin_unverified")
            self.assertEqual(ev["prior_status"],status)
            self.assertEqual(d.fold(ev["prior_candidate"]),d.fold(district))
            self.assertFalse(ev["boundary_rechecked"]);self.assertFalse(ev["coordinates_changed"])
            self.assertEqual(ev["portal_record"],r["kultur_portali_url"][0])
            self.assertEqual(ev["archive_address"],portal[ev["portal_record"]]["adres"])
            self.assertTrue(ev["independent_url"].startswith(("http://","https://")))
            self.assertTrue(ev["supporting_url"].startswith("https://"))
            self.assertNotEqual(ev["independent_url"],ev["supporting_url"])
            self.assertEqual(a["fingerprint"],d.source_fingerprint(r,portal))
            raw.append(dict(r,district=""))
            self.assertEqual(d.apply_approved([dict(raw[-1],lat=raw[-1]["lat"]+.001)],portal,mapping),0)
        self.assertEqual(d.apply_approved(raw,portal,mapping),len(expected))
        self.assertEqual(raw,[by[k] for k in expected])
        for ident in ("kultur-cfd60d1b2ba34b95","kultur-f47bdbe2e466bd96","kultur-de0c1842539a5260","kultur-ca7b5891a6bb17fb","3987","kultur-5a5c9b54e80d79b0","kultur-556786727dbf7fbd"):
            self.assertFalse(by[ident]["district"]);self.assertNotIn(ident,assignments)


class MuseIndependentFollowupTests(unittest.TestCase):
    def test_eleven_exact_labels_and_retained_conflicts(self):
        rows=json.loads((ROOT/"data/yerler.json").read_text(encoding="utf-8"))
        portal=json.loads((ROOT/"data/kultur_portali.json").read_text(encoding="utf-8"))
        mapping=ROOT/"data/district_assignments.json"
        assignments=json.loads(mapping.read_text(encoding="utf-8"))["assignments"]
        by={r["id"]:r for r in rows}
        expected={'kultur-a7d637e03d4fea70': ('Battalgazi', 'near_boundary'), 'kultur-d6c343eb33da25c3': ('Merkez', 'near_boundary'), 'kultur-2ceac8e08d0c2400': ('Merkez', 'geometry_only'), 'kultur-a06a7799557bb6c9': ('Gölcük', 'near_boundary'), 'kultur-56ce335fa90f6365': ('Eyyübiye', 'near_boundary'), 'kultur-f37ed45216513ac2': ('Eyyübiye', 'near_boundary'), 'kultur-6fdde8928155a943': ('Eyüpsultan', 'geometry_only'), 'kultur-01a24263881ac07b': ('Mudanya', 'near_boundary'), 'kultur-30a2c6f5f6b483b1': ('Merkez', 'geometry_only'), 'kultur-4d86f22d628ff2e7': ('Karesi', 'near_boundary'), 'kultur-d5ad16ea953f6352': ('Bakırköy', 'near_boundary')}
        raw=[]
        for ident,(district,status) in expected.items():
            r=by[ident];a=assignments[ident];ev=a["evidence"]
            self.assertEqual(r["district"],district)
            self.assertEqual(r["district"],a["district"])
            self.assertEqual(r["city"],a["city"])
            self.assertEqual(ev["method"],"manual_muse_followup_official_named_district_existing_pin_unverified")
            self.assertEqual(ev["prior_status"],status)
            self.assertEqual(d.fold(ev["prior_candidate"]),d.fold(district))
            self.assertFalse(ev["boundary_rechecked"]);self.assertFalse(ev["coordinates_changed"])
            self.assertEqual(ev["portal_record"],r["kultur_portali_url"][0])
            self.assertEqual(ev["archive_address"],portal[ev["portal_record"]]["adres"])
            self.assertTrue(ev["independent_url"].startswith(("http://","https://")))
            self.assertTrue(ev["supporting_url"].startswith("https://"))
            self.assertNotEqual(ev["independent_url"],ev["supporting_url"])
            self.assertEqual(a["fingerprint"],d.source_fingerprint(r,portal))
            raw.append(dict(r,district=""))
            self.assertEqual(d.apply_approved([dict(raw[-1],lat=raw[-1]["lat"]+.001)],portal,mapping),0)
        self.assertEqual(d.apply_approved(raw,portal,mapping),len(expected))
        self.assertEqual(raw,[by[k] for k in expected])
        for ident in ("kultur-cfd60d1b2ba34b95","kultur-f47bdbe2e466bd96","kultur-de0c1842539a5260","kultur-ca7b5891a6bb17fb","3987","kultur-5a5c9b54e80d79b0","kultur-556786727dbf7fbd"):
            self.assertFalse(by[ident]["district"]);self.assertNotIn(ident,assignments)


class MuseIndependentFinalReviewTests(unittest.TestCase):
    def test_eight_exact_labels_and_retained_conflicts(self):
        rows=json.loads((ROOT/"data/yerler.json").read_text(encoding="utf-8"))
        portal=json.loads((ROOT/"data/kultur_portali.json").read_text(encoding="utf-8"))
        mapping=ROOT/"data/district_assignments.json"
        assignments=json.loads(mapping.read_text(encoding="utf-8"))["assignments"]
        by={r["id"]:r for r in rows}
        expected={'kultur-7f00cf041d945f98': ('Şehzadeler', 'geometry_only'), 'kultur-48a07712f22c7869': ('Merkez', 'geometry_only'), 'kultur-fb9918d6d64531c9': ('Merkez', 'geometry_only'), 'kultur-6820c19301b4c981': ('Merkez', 'geometry_only'), 'kultur-7d6600d8ab8d4dbe': ('Merkez', 'geometry_only'), 'kultur-ec462109cf309f7d': ('Merkez', 'geometry_only'), 'kultur-9dbdd682a5aaac69': ('Merkez', 'geometry_only'), 'kultur-8fdbbd2ca8a02eaf': ('Ayvalık', 'near_boundary')}
        raw=[]
        for ident,(district,status) in expected.items():
            r=by[ident];a=assignments[ident];ev=a["evidence"]
            self.assertEqual(r["district"],district)
            self.assertEqual(r["district"],a["district"])
            self.assertEqual(r["city"],a["city"])
            self.assertEqual(ev["method"],"manual_muse_followup_official_named_district_existing_pin_unverified")
            self.assertEqual(ev["prior_status"],status)
            self.assertEqual(d.fold(ev["prior_candidate"]),d.fold(district))
            self.assertFalse(ev["boundary_rechecked"]);self.assertFalse(ev["coordinates_changed"])
            self.assertEqual(ev["portal_record"],r["kultur_portali_url"][0])
            self.assertEqual(ev["archive_address"],portal[ev["portal_record"]]["adres"])
            self.assertTrue(ev["independent_url"].startswith(("http://","https://")))
            self.assertTrue(ev["supporting_url"].startswith("https://"))
            self.assertNotEqual(ev["independent_url"],ev["supporting_url"])
            self.assertEqual(a["fingerprint"],d.source_fingerprint(r,portal))
            raw.append(dict(r,district=""))
            self.assertEqual(d.apply_approved([dict(raw[-1],lat=raw[-1]["lat"]+.001)],portal,mapping),0)
        self.assertEqual(d.apply_approved(raw,portal,mapping),len(expected))
        self.assertEqual(raw,[by[k] for k in expected])
        for ident in ("kultur-cfd60d1b2ba34b95","kultur-f47bdbe2e466bd96","kultur-de0c1842539a5260","kultur-ca7b5891a6bb17fb","3987","kultur-5a5c9b54e80d79b0","kultur-556786727dbf7fbd","kultur-798f51c064c451e6","kultur-030f64f548965278"):
            self.assertFalse(by[ident]["district"]);self.assertNotIn(ident,assignments)


class GoogleOfficialFollowupTests(unittest.TestCase):
    def test_seven_exact_labels_fingerprints_and_held_records(self):
        rows=json.loads((ROOT/"data/yerler.json").read_text(encoding="utf-8"))
        portal=json.loads((ROOT/"data/kultur_portali.json").read_text(encoding="utf-8"))
        mapping=ROOT/"data/district_assignments.json"
        assignments=json.loads(mapping.read_text(encoding="utf-8"))["assignments"]
        by={r["id"]:r for r in rows}
        expected={'kultur-d254e15940d5177e': ('Süleymanpaşa', 'near_boundary'), 'kultur-e24e6597217bb2ce': ('Merkez', 'geometry_only'), 'kultur-f0a6891a9344cfb1': ('Kandıra', 'near_boundary'), 'kultur-66bdaaf65dcf2d7e': ('Merkez', 'geometry_only'), 'kultur-824aaa573e177555': ('Merkez', 'geometry_only'), 'kultur-437b5bf20e1ce289': ('Dulkadiroğlu', 'near_boundary'), '7868': ('Fethiye', 'near_boundary')}
        raw=[]
        for ident,(district,status) in expected.items():
            r=by[ident];a=assignments[ident];ev=a["evidence"]
            self.assertEqual(r["district"],district)
            self.assertEqual(r["district"],a["district"])
            self.assertEqual(r["city"],a["city"])
            self.assertEqual(ev["method"],"manual_official_google_web_followup_named_object_district_existing_pin_unverified")
            self.assertEqual(ev["prior_status"],status)
            self.assertEqual(d.fold(ev["prior_candidate"]),d.fold(district))
            self.assertFalse(ev["boundary_rechecked"]);self.assertFalse(ev["coordinates_changed"])
            if ev["portal_record"]:
                self.assertEqual(ev["portal_record"],r["kultur_portali_url"][0])
                self.assertEqual(ev["archive_address"],portal[ev["portal_record"]]["adres"])
            else:
                self.assertFalse(ev["archive_address"])
            self.assertTrue(ev["independent_url"].startswith("https://"))
            self.assertTrue(ev["supporting_url"].startswith("https://"))
            self.assertNotEqual(ev["independent_url"],ev["supporting_url"])
            self.assertEqual(a["fingerprint"],d.source_fingerprint(r,portal))
            raw.append(dict(r,district=""))
            self.assertEqual(d.apply_approved([dict(raw[-1],lat=raw[-1]["lat"]+.001)],portal,mapping),0)
        self.assertEqual(d.apply_approved(raw,portal,mapping),len(expected))
        self.assertEqual(raw,[by[k] for k in expected])
        for ident in ('1275', '13236', '3441', '3826', '4813', '4825', '5048', '5062', '5131', '5133', '5194', '5496', '6239', '6241', '7579', '7585', '7867', '8579', '8704', 'kultur-025ec68ae10e1826', 'kultur-0483a1269dcf2164', 'kultur-10227df1547fe8bb', 'kultur-10bc223bedc1b049', 'kultur-13ab80a336e8ab3b', 'kultur-14cd62cf22ef5935', 'kultur-1525194e63d53656', 'kultur-1767354c3406a4a4', 'kultur-2d8f9b6130f78477', 'kultur-2df377b33009a18a', 'kultur-3893a677f08fa590', 'kultur-3d22edb46279663e', 'kultur-42dc603a7447384d', 'kultur-47c4c40727bd069b', 'kultur-4aa49048b56297a0', 'kultur-4b3f4f24e8cbd450', 'kultur-4bff3fef72028355', 'kultur-560447760a215208', 'kultur-58909211f58d863a', 'kultur-5dd63adb78167e1f', 'kultur-634d85afb6d2c3ca', 'kultur-65d25a62de83f447', 'kultur-670ed3b58cd7ec11', 'kultur-6805ebf9dd1c5d82', 'kultur-68d3421603e710dd', 'kultur-696776ba9ae8b6fb', 'kultur-6bed30efa59253eb', 'kultur-710998ae4ba9ede2', 'kultur-7461360165214682', 'kultur-74a5b5f8906a401c', 'kultur-788932b9ebe2f4a8', 'kultur-79b2b21d0f69e312', 'kultur-7d696eefe58c6549', 'kultur-7e58486234bc6903', 'kultur-7eebd621b464e954', 'kultur-7f9fbd25889678cb', 'kultur-94b2d1fa68d6670a', 'kultur-94b50964bdcaa6b0', 'kultur-979c11d86a88338c', 'kultur-9889d312e51da7a0', 'kultur-99aeeccbfd35c143', 'kultur-9efd077e0ca99394', 'kultur-a296bfd8d296f26c', 'kultur-a521931c4a997489', 'kultur-ab55457ea75a0439', 'kultur-ab6c4e5b6d7bb4ff', 'kultur-ab841c291233d8d4', 'kultur-bb30950c9b0d6b78', 'kultur-c3a15a1007e0eae4', 'kultur-c619ee853243f5c6', 'kultur-c6271d757e6958e7', 'kultur-c821d8f7dc6bd80d', 'kultur-db3d7d344f250123', 'kultur-dc47e4161a6de14a', 'kultur-e2e5011b15f7b5d4', 'kultur-e56c9549fa27cdff', 'kultur-e8b9cdff13a274f8', 'kultur-eac0dcd7d7160793', 'kultur-f00daeea002e9fc1', 'kultur-f5ffd76ac36b9b5e', 'kultur-fff4699982d96ec2', 'osm-relation-21111765', 'osm-way-239173052'):
            self.assertFalse(by[ident]["district"]);self.assertNotIn(ident,assignments)


class ConflictScopeFollowupTests(unittest.TestCase):
    # Sahara was held by Muse until the named landscape scope was resolved;
    # the exact new expected label, fingerprint and provenance are tested here.
    def test_eleven_exact_labels_and_holds(self):
        rows=json.loads((ROOT/"data/yerler.json").read_text(encoding="utf-8"))
        portal=json.loads((ROOT/"data/kultur_portali.json").read_text(encoding="utf-8"))
        mapping=ROOT/"data/district_assignments.json"
        assignments=json.loads(mapping.read_text(encoding="utf-8"))["assignments"]
        by={r["id"]:r for r in rows}
        expected={'kultur-0be55ff944dfa1af': ('Hekimhan', 'Malatya', 'Girmana Kanyonu'), 'kultur-56e96d103771d142': ('Merkez', 'Şırnak', 'Kasrik Kaya Kabartması'), 'kultur-ff44e2c2a59ed78d': ('Ereğli', 'Zonguldak', 'Krispos Anıt Mezarı'), 'kultur-353b6155da8f4882': ('Eyüpsultan', 'İstanbul', 'Rami Kütüphanesi'), 'kultur-735425ffcbb62425': ('Altıntaş', 'Kütahya', 'Şehit Sancaktar Mehmetcik Anıtı'), 'kultur-30e4c9ef30646d2e': ('Nazımiye', 'Tunceli', 'Düzgün Baba Dağı Ve Ziyaretgahı'), 'kultur-9050a3661c6997ff': ('Altındağ', 'Ankara', 'Hacettepe Cami'), 'kultur-7b6abf91a8e1c7cb': ('Merkez', 'Elazığ', 'Sultan 4. Murat Cami'), 'kultur-882eedc6c6cf5e77': ('Süleymanpaşa', 'Tekirdağ', 'Rüstem Efendi Çeşmesi'), 'kultur-04f95b83876b84b7': ('Atabey', 'Isparta', 'Küp Mezarlar'), 'kultur-bb09b2702663c4ab': ('Şavşat', 'Artvin', 'Sahara Yaylası')}
        raw=[]
        for ident,(district,city,name) in expected.items():
            r=by[ident];a=assignments[ident];ev=a["evidence"]
            self.assertEqual((r["district"],r["city"],r["name"]),(district,city,name))
            self.assertEqual((a["district"],a["city"]),(district,city))
            self.assertEqual(ev["method"],"manual_official_identity_scope_conflict_review_existing_pin_unverified")
            self.assertFalse(ev["boundary_rechecked"]);self.assertFalse(ev["coordinates_changed"])
            self.assertEqual(ev["portal_record"],r["kultur_portali_url"][0])
            self.assertEqual(ev["archive_address"],portal[ev["portal_record"]]["adres"])
            self.assertTrue(ev["independent_url"].startswith("https://"))
            self.assertTrue(ev["supporting_url"].startswith("https://"))
            self.assertNotEqual(ev["independent_url"],ev["supporting_url"])
            self.assertEqual(a["fingerprint"],d.source_fingerprint(r,portal))
            raw.append(dict(r,district=""))
            self.assertEqual(d.apply_approved([dict(raw[-1],lat=raw[-1]["lat"]+.001)],portal,mapping),0)
        self.assertEqual(d.apply_approved(raw,portal,mapping),len(expected))
        self.assertEqual(raw,[by[k] for k in expected])
        for ident in ('3987', '5220', 'kultur-030f64f548965278', 'kultur-0816693657423043', 'kultur-0a194e0a95e9d929', 'kultur-0bb442b13f7f2753', 'kultur-1976b63f91ed896e', 'kultur-19bdaa1f100ee5b7', 'kultur-1a114e9d43436c17', 'kultur-1ce0094c683f4c21', 'kultur-2132309c15caf4ca', 'kultur-263684a3273989d1', 'kultur-27347c92712c6ddf', 'kultur-2cc3584c6e3d4794', 'kultur-30a964d8cbb1d25d', 'kultur-30be306acb03b23d', 'kultur-362977f3f63b38c7', 'kultur-379cc85e72c1d513', 'kultur-3c7cab2355f1fa24', 'kultur-3e70664a220cace2', 'kultur-40f75562e282c7ee', 'kultur-425cda479fe1c32a', 'kultur-432af966e691ed1e', 'kultur-54b1a679a9ea1e5f', 'kultur-5522f13d5e6cdbc2', 'kultur-556786727dbf7fbd', 'kultur-599a077086f2b69d', 'kultur-59bd6923741848e8', 'kultur-5a5c9b54e80d79b0', 'kultur-5f27d4ce13fe2e65', 'kultur-5ff8d7308327bd0d', 'kultur-60db7e7507fd136b', 'kultur-61001a3c23f4b6da', 'kultur-630a3132aec2b8b6', 'kultur-6384dc5bafb5615e', 'kultur-661af263ed023071', 'kultur-668239f95a3868a5', 'kultur-66e01152579f4673', 'kultur-67420b869513fb5a', 'kultur-6b86a53b9f244714', 'kultur-6c33044861841df5', 'kultur-701a67a4f6733375', 'kultur-74224f949b4be385', 'kultur-76257d4c5059ec09', 'kultur-798f51c064c451e6', 'kultur-7a4b996863b2973f', 'kultur-7b7eb4820ce841bc', 'kultur-7beff837aa337da6', 'kultur-7dd4395eb47336f0', 'kultur-7f0e5b2643fb9f14', 'kultur-846e0d2e0b6c3da1', 'kultur-84ba4ff7be6f39b6', 'kultur-8642f19d640f8496', 'kultur-8b05f776dbacf313', 'kultur-8b321bbc43328b8d', 'kultur-8e5793690891cdf2', 'kultur-902cdeeaf7f71486', 'kultur-915e8ce9f1180450', 'kultur-97f56aeaea8ea668', 'kultur-9d29d0b52a916b99', 'kultur-a227f4a8719b7fb8', 'kultur-a42bd7556c21d87c', 'kultur-ab1fa4e2497df513', 'kultur-b40c6d25b8fdc39c', 'kultur-b43ee2fa23357867', 'kultur-ba343b0d0fe5cb26', 'kultur-bb2c35855b581893', 'kultur-bf00175a18ae2525', 'kultur-c0274a8075965191', 'kultur-c466b9add8eba211', 'kultur-c6a72f24a6cbd76a', 'kultur-c8f51b803f547600', 'kultur-ca7b5891a6bb17fb', 'kultur-cf8e6aa61fff73b1', 'kultur-cfd60d1b2ba34b95', 'kultur-d556f607e7a6a043', 'kultur-d841e67dc8a87643', 'kultur-da758dea80a0c673', 'kultur-dba09536436bb010', 'kultur-dc19e691fe565005', 'kultur-dc758c96d8504ca1', 'kultur-ddafff6d201dd848', 'kultur-de00048907650941', 'kultur-de0c1842539a5260', 'kultur-e33b55250ba5e1bd', 'kultur-e73dff48bc69f683', 'kultur-e8aa7c7d0815ce16', 'kultur-f47bdbe2e466bd96', 'kultur-f6097a39936ddab9', 'kultur-fe3b8d6bf0b1e7a1') + ('kultur-56cf899993ab6e08', 'kultur-ba1ad18b5f612e1f', 'kultur-eb69daf0760490b8', 'kultur-4c8869ee2110a63b', 'kultur-6ea1f16d72dbe4a7', 'kultur-0d94bddb8561cad1', 'kultur-8c397cf5f38219d2', 'kultur-653de71970089c9f', 'kultur-118b92e3931ada53', 'kultur-89231ba629469641', 'kultur-b72f369ae6a2b70a', 'kultur-48e65a5dea6fa02f', 'kultur-82c9854e4e1810c8', 'kultur-7d1958945019ca8c', 'kultur-cf89f12c97e6c9bc', 'kultur-ff1f7614f48c858e', 'kultur-34f8901035f893a3', 'kultur-022513159556cf58', 'kultur-7f0f0c76f44c0261', 'kultur-43730f434d84a3fc', 'kultur-dc59ae0e47e21df5', 'kultur-8cd01fb89da84de7', 'kultur-9fda6f2b05e46725', 'kultur-1808a672e45d065a', 'kultur-42346d7f9ee5cf41', 'kultur-6d40e442a0a437ea', 'kultur-e37567e9380a45a5'):
            self.assertFalse(by[ident]["district"]);self.assertNotIn(ident,assignments)


class SelimagaPinCorrectionTests(unittest.TestCase):
    def test_correction_and_fingerprint(self):
        ident="kultur-d588866d8fbd90a0"
        rows=json.loads((ROOT/"data/yerler.json").read_text(encoding="utf-8"))
        p=json.loads((ROOT/"data/kultur_portali.json").read_text(encoding="utf-8"))
        mapping=ROOT/"data/district_assignments.json"
        assignments=json.loads(mapping.read_text(encoding="utf-8"))["assignments"]
        rr=[r for r in rows if r["id"]==ident]
        self.assertEqual(len(rr),1)
        row=rr[0];a=assignments[ident]
        self.assertEqual((row["lat"],row["lon"],row["district"],row["city"]),(41.0064,38.8137,"Tirebolu","Giresun"))
        source=p[row["kultur_portali_url"][0]]
        self.assertEqual((source["lat"],source["lon"]),(40.0064,38.8137))
        self.assertTrue(a["evidence"]["coordinates_changed"])
        self.assertEqual(d.source_fingerprint(row,p),a["fingerprint"])
        self.assertEqual(d.apply_approved([dict(row,district="",lat=40.0064)],p,mapping),0)
        raw=[dict(row,district="")]
        self.assertEqual(d.apply_approved(raw,p,mapping),1)
        self.assertEqual(raw,rr)


class MuseHeldFinalReviewTests(unittest.TestCase):
    def test_eleven_new_verified_labels_and_remaining_held(self):
        rows=json.loads((ROOT/"data/yerler.json").read_text(encoding="utf-8"))
        portal=json.loads((ROOT/"data/kultur_portali.json").read_text(encoding="utf-8"))
        mapping=ROOT/"data/district_assignments.json"
        assignments=json.loads(mapping.read_text(encoding="utf-8"))["assignments"]
        by={r["id"]:r for r in rows}
        expected={'kultur-088b50556a27b68c': ('Saraykent', 'geometry_only', 'Yozgat'), 'kultur-18f58a8967ca1850': ('Altınordu', 'geometry_only', 'Ordu'), 'kultur-610bb83f3ff92704': ('Şehzadeler', 'geometry_only', 'Manisa'), 'kultur-9629cd3dcdbb0e84': ('Merkez', 'geometry_only', 'Isparta'), 'kultur-02e86a50b2838b7a': ('Merkez', 'geometry_only', 'Tunceli'), 'kultur-be3c83e308d9319a': ('Dalaman', 'geometry_only', 'Muğla'), 'kultur-eb7ce70941433919': ('Merkez', 'geometry_only', 'Osmaniye'), 'kultur-fa8bcebce0000bc9': ('Adapazarı', 'near_boundary', 'Sakarya'), 'osm-way-1164617779': ('Dikili', 'no_polygon', 'İzmir'), 'kultur-804c774c4e4b5d9a': ('Çankaya', 'geometry_only', 'Ankara'), 'kultur-976487a79bb05c81': ('Sütçüler', 'geometry_only', 'Isparta')}
        raw=[]
        for ident,(district,status,city) in expected.items():
            r=by[ident];a=assignments[ident];ev=a["evidence"]
            self.assertEqual((r["district"],r["city"]),(district,city))
            self.assertEqual((a["district"],a["city"]),(district,city))
            self.assertEqual(ev["method"],"manual_muse_held_followup_official_district_existing_pin_unverified")
            self.assertEqual(ev["prior_status"],status)
            if status!="no_polygon":
                self.assertEqual(d.fold(ev["prior_candidate"]),d.fold(district))
                self.assertIsNotNone(ev["prior_distance_m"])
            else:
                self.assertIsNone(ev["prior_distance_m"])
            self.assertFalse(ev["boundary_rechecked"]);self.assertFalse(ev["coordinates_changed"])
            if ev["portal_record"]:
                self.assertEqual(ev["portal_record"],r["kultur_portali_url"][0])
                self.assertEqual(ev["archive_address"],portal[ev["portal_record"]]["adres"])
            else:
                self.assertFalse(ev["archive_address"])
            self.assertTrue(ev["independent_url"].startswith("https://"))
            self.assertTrue(ev["supporting_url"].startswith("https://"))
            self.assertNotEqual(ev["independent_url"],ev["supporting_url"])
            self.assertEqual(a["fingerprint"],d.source_fingerprint(r,portal))
            raw.append(dict(r,district=""))
            self.assertEqual(d.apply_approved([dict(raw[-1],lat=raw[-1]["lat"]+.001)],portal,mapping),0)
        self.assertEqual(d.apply_approved(raw,portal,mapping),len(expected))
        self.assertEqual(raw,[by[k] for k in expected])
        for ident in ('kultur-9ec7271963a1ca6b', 'kultur-6aeb8483edd12e75', 'kultur-0e9380ed4eb0b1a5', 'kultur-3bb6dd105aee4161', 'kultur-33a98d9c128ae1bf', 'kultur-85119e650cdb9160', 'kultur-b0f0ba7cc9172701', 'kultur-b4dc548b9048e80b', 'kultur-a95dbb47bbcc6d97', 'kultur-e2e99b0e7849ab77', 'kultur-67420b869513fb5a', '1309', '1584', '2185', '270', '2974', '3235', '4817', '5074', '5089', '5138', '5296', '5298', '5309', '5311', '5340', '5377', '5601', '570', '571', 'kultur-0c175caa3e49287e', 'kultur-133e7a236c8f2b09', 'kultur-141e69fe88d25668', 'kultur-14aacaf58d18afab', 'kultur-1c6134c56085f103', 'kultur-1e515b6124ed451c', 'kultur-21311e37ae9583f8', 'kultur-aa7e25b0944b075f', 'kultur-adc48600ba486e28', 'kultur-af55c41c937da1a3', 'kultur-bdb548682375b542', 'kultur-c41214d7930ba7c2', 'kultur-c6cee915d7c4e83b', 'kultur-c6f879b8c5fe6cfc', 'kultur-cbdf4ba0f6193023', 'kultur-d2e2dcbb7045591e', 'kultur-d63de2a6ea4c2c64', 'kultur-d76a91dabb3a8907', 'kultur-db472dfdb9b7bbb9', 'kultur-e26eb53e892a275b', 'kultur-eded1105595f7732', 'kultur-f1619702e6177173', 'kultur-f7d9d1f082f93ee6', 'kultur-f8fe2845df06c963', 'kultur-f97e8e0690f3b0ba', 'kultur-ff78eb16a4105358', 'osm-node-3423637764', 'osm-relation-4297528', 'osm-way-1124859191', 'kultur-213420773218ce94', 'kultur-217387f4e573bca7', 'kultur-22919f88cef00254', 'kultur-2524cb51d3c6646d', 'kultur-3ebb26eb510e281f', 'kultur-419d89ec403e0c60', 'kultur-464cf0b32c33fec5', 'kultur-46679be3df6c696b', 'kultur-472565a002563fda', 'kultur-4cb68d2f057d0262', 'kultur-515c78ec0a129de3', 'kultur-574f4fa53968cbd7', 'kultur-61b5a08b10a821b0', 'kultur-61d64e2f7adc1e51', 'kultur-637f654e5ef3b18e', 'kultur-7251007cd7a0eb0a', 'kultur-76841da71b635f44', 'kultur-7c3fb0147ef92716', 'kultur-7efd78eea345a5da', 'kultur-7f183f06fdf7b543', 'kultur-80c57e7476c29948', 'kultur-8a0c546e3bae67d7', 'kultur-9853a49e4b3972e5', 'kultur-9b41cc63be3dc693', 'kultur-9d44c04aafe16962', 'kultur-a56f43fccd10182b'):
            self.assertFalse(by[ident]["district"]);self.assertNotIn(ident,assignments)
        for ident,district in {'kultur-9050a3661c6997ff': 'Altındağ', 'kultur-7b6abf91a8e1c7cb': 'Merkez', 'kultur-882eedc6c6cf5e77': 'Süleymanpaşa'}.items():
            self.assertEqual(by[ident]["district"],district)

if __name__=="__main__":unittest.main()
