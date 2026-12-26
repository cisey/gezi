import json
import tempfile
import unittest
from pathlib import Path
import build_data as b
import kultur_portali_birlestir as kp

def place(ident="sample", name="Deneme Sarayı", lat=39.0, lon=32.0, city="Ankara"):
    return {"id": ident, "name": name, "city": city, "district": "", "lat": lat, "lon": lon, "tur": "Tarihi Konak / Ev"}

def rating(**patch):
    return dict({"durum": "ok", "gmaps_url": "https://www.google.com/maps/place/test/!3d39.0!4d32.0?query_place_id=TestID",
                 "kaynak_ad": "Deneme Sarayı", "mesafe_m": 5, "puan": 4.5, "oy": 20}, **patch)

class BuilderAudit(unittest.TestCase):
    def test_g01_review_and_confirmed_candidates_never_relocate(self):
        for status in ["inceleme", "ok"]:
            with self.subTest(status=status):
                a, d = place("sample0"), place("sample1", lat=39.0001)
                gp = {"sample1": rating(durum=status, gmaps_url="https://www.google.com/maps/place/Baska/!3d39.0100!4d32.0000?query_place_id=TestID", mesafe_m=1100)}
                self.assertEqual(b.cift_kayitlari_birlestir([a, d], gp), 1)
                self.assertEqual((a["lat"], a["lon"]), (39.0, 32.0))
                self.assertEqual((d["lat"], d["lon"]), (39.0001, 32.0))
                self.assertEqual(d["gizli"], "evet")

    def test_g02_url_forms_disagreement_and_missing_identity(self):
        for url in ["https://www.google.com/maps/search/?api=1&query=41.0%2C29.0&query_place_id=TestID",
                    "https://www.google.com/maps/place/other/!3d41.0!4d29.0?query_place_id=TestID", "",
                    "https://www.google.com/maps/search/?query_place_id=TestID",
                    "https://www.google.com.evil.invalid/maps/place/!3d39.0!4d32.0?query_place_id=TestID"]:
            with self.subTest(url=url):
                a = place()
                _, n = b.google_puanlarini_isle([a], {a["id"]: rating(gmaps_url=url, kaynak_ad="Other", mesafe_m=350000)}, {})
                self.assertEqual(n, 0)
                self.assertNotIn("google_puan", a)

    def test_g02_near_evidence_accepted_but_query_only_not(self):
        a = place()
        self.assertEqual(b.google_puanlarini_isle([a], {a["id"]: rating()}, {})[1], 1)
        self.assertEqual(a["google_place_id"], "TestID")
        for missing in [None, "", "n/a", -1, float("nan"), 350000]:
            gp = rating(gmaps_url="https://www.google.com/maps/search/?query=39.0%2C32.0&query_place_id=TestID",
                        mesafe_m=missing)
            self.assertEqual(b.google_puanlarini_isle([a], {a["id"]: gp}, {})[1], 0)

    def test_g02_malformed_coordinates_and_duplicate_ids(self):
        urls = [
            "https://www.google.com/maps/place/test/!3d999!4d32?query_place_id=TestID",
            "https://www.google.com/maps/search/?query=999,32&query_place_id=TestID",
            "https://www.google.com/maps/search/?query_place_id=TestID&query_place_id=Other",
        ]
        for url in urls:
            self.assertEqual(b.google_puanlarini_isle([place()], {"sample": rating(gmaps_url=url)}, {})[1], 0)

    def test_g02_malformed_numeric_ratings_rejected(self):
        for p, y in [(0, 1), (7.5, 1), (4.8, 0), (4.8, -1), (4.8, 1.5), ("NaN", 1), (4.8, "Inf"), (None, 1)]:
            self.assertEqual(b.google_puanlarini_isle([place()], {"sample": rating(puan=p, oy=y)}, {})[1], 0)

    def test_g04_province_matched_unambiguous_polygon_only(self):
        ring = [[31.9, 38.9], [32.1, 38.9], [32.1, 39.1], [31.9, 39.1], [31.9, 38.9]]
        def feat(province, district):
            return {"properties": {"shapeName": district, "province": province}, "geometry":{"type":"Polygon", "coordinates":[ring]}}
        with tempfile.TemporaryDirectory() as td:
            path = Path(td)/"ADM2.json"
            for features, expected in [([feat("Ankara","Altındağ")], "Altındağ"),
                                       ([feat("Bursa","Osmangazi")], ""),
                                       ([feat("", "Altındağ")], ""),
                                       ([feat("Ankara", "Altındağ"), feat("Ankara","Çankaya")], "")]:
                path.write_text(json.dumps({"features": features}),encoding="utf-8")
                a = place()
                b.eksik_ilceleri_doldur([a], path)
                self.assertEqual(a["district"], expected)
            path.write_text(json.dumps({"features": [feat("Ankara","Altındağ")]}),encoding="utf-8")
            boundary = place(lon=31.9)
            self.assertEqual(b.eksik_ilceleri_doldur([boundary],path),0)
            self.assertEqual(boundary["district"],"")

    def test_g05_source_type_preserved(self):
        portal = {}
        for i,(label,lat) in enumerate([("Sinagog",39.0),("Havra",39.1),("Mevlevihane",39.2)]):
            url = f"https://example.invalid/{i}"
            portal[url] = {"url":url, "il_slug":"ankara", "durum":"ok", "baslik":f"Deneme {label}", "lat":lat, "lon":32.0, "tur":label}
        rows = []
        kp.birlestir(rows, portal, b.ILLER)
        self.assertEqual([r["tur"] for r in rows], ["Sinagog / Havra","Sinagog / Havra","Mevlevihane"])
        self.assertEqual([r["kultur_portali_tur"] for r in rows], ["Sinagog","Havra","Mevlevihane"])
        self.assertEqual({r["grup"] for r in rows},{"Dini ve Mezar"})

    def test_g11_all_guides_canonical_current(self):
        import re
        for p in Path("rehberler").glob("*.html"):
            s = p.read_text(encoding="utf-8")
            for pattern in [r'<link rel="canonical" href="([^"]+)"',r'<meta property="og:url" content="([^"]+)"']:
                for url in re.findall(pattern,s):
                    self.assertTrue(url.startswith("https://cisey.github.io/gezi/rehberler/"), f"{p.name}: {url}")
            self.assertIn("noindex",s)

if __name__ == "__main__": unittest.main()
