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

if __name__=="__main__":unittest.main()
