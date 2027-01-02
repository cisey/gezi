import json, unittest
from pathlib import Path
from public_safety import safe_public_url, script_json
from build_data import wiki_duzelt, gorsel_temizle
from rehber_uret import kompakta_cevir

ROOT = Path(__file__).resolve().parents[1]
class SecurityBuilderTests(unittest.TestCase):
    def test_script_json_roundtrip_and_inert_marker(self):
        payload={"visit":"</ScRiPt><mark data-marker='visit'>literal</mark> & \u2028"}
        rendered=script_json(payload, ensure_ascii=False)
        self.assertNotIn("<", rendered)
        self.assertNotIn(">", rendered)
        self.assertEqual(json.loads(rendered),payload)
    def test_builder_external_urls(self):
        self.assertEqual(wiki_duzelt("javascript:0"), "")
        self.assertEqual(wiki_duzelt("https://tr.wikipedia.org/wiki/Test_(abc"), "https://tr.wikipedia.org/wiki/Test_(abc)")
        self.assertEqual(gorsel_temizle("http://upload.wikimedia.org/wikipedia/commons/test.jpg"), "")
        self.assertEqual(gorsel_temizle("https://upload.wikimedia.org/wikipedia/commons/test.jpg"), "https://upload.wikimedia.org/wikipedia/commons/test.jpg")
        self.assertEqual(safe_public_url("https://www.kulturportali.gov.tr@evil.invalid/turkiye/marker","portal"),"")
    def test_guide_compact_retains_good_url_and_drops_invalid(self):
        compact=kompakta_cevir({"name":"Test","lat":39,"lon":32,"wikipedia_tr":"javascript:0",
            "image_url":"https://commons.wikimedia.org/wiki/Test",
            "kultur_portali_url":["https://www.kulturportali.gov.tr/turkiye/test","data:marker"]})
        self.assertNotIn("w",compact)
        self.assertEqual(compact["img"],"https://commons.wikimedia.org/wiki/Test")
        self.assertEqual(compact["kp"],["https://www.kulturportali.gov.tr/turkiye/test"])
    def test_existing_links_unchanged(self):
        total=0
        for f in ("data/yerler.json","data/yerler_diger.json"):
            rows=json.loads((ROOT/f).read_text(encoding="utf-8"));total+=len(rows)
            for r in rows:
                for field,kind in (("wikipedia_tr","wiki"),("image_url","image")):
                    if r.get(field): self.assertEqual(safe_public_url(r[field],kind),r[field])
                for u in r.get("kultur_portali_url",[]): self.assertEqual(safe_public_url(u,"portal"),u)
        self.assertEqual(total,15777)  # Current unchanged base: 8796 visible + 6981 extra.
