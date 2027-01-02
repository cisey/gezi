import http.server
import json
import os
import re
from pathlib import Path
import threading
import unittest
from playwright.sync_api import sync_playwright

BASE = Path(__file__).resolve().parents[1]

class Handler(http.server.SimpleHTTPRequestHandler):
    changed = None
    fail = False
    shell_marker = None
    shell_requests = []
    def __init__(self,*args,**kwargs):
        super().__init__(*args,directory=str(BASE),**kwargs)
    def log_message(self,*args): pass
    def do_GET(self):
        if not self.path.startswith("/gezi/"):
            self.send_error(404); return
        self.path = self.path[len("/gezi"):]
        if self.path in ("/","/index.html") and Handler.shell_marker is not None:
            body=(BASE/"index.html").read_bytes().replace(b"<title>", b'<meta name="test-shell" content="'+Handler.shell_marker.encode()+b'"><title>',1)
            tag='"'+Handler.shell_marker+'"'
            Handler.shell_requests.append((Handler.shell_marker,self.headers.get("Cache-Control")))
            if self.headers.get("If-None-Match")==tag:
                self.send_response(304); self.send_header("ETag",tag);self.send_header("Cache-Control","max-age=600");self.end_headers();return
            self.send_response(200);self.send_header("Content-Type","text/html; charset=utf-8");self.send_header("Content-Length",str(len(body)));self.send_header("Cache-Control","max-age=600");self.send_header("ETag",tag);self.end_headers();self.wfile.write(body);return
        if self.path.split("?")[0] == "/data/yerler.json":
            if Handler.fail:
                self.send_error(503); return
            if Handler.changed is not None:
                data = Handler.changed
                self.send_response(200); self.send_header("Content-Type","application/json")
                self.send_header("Content-Length",str(len(data))); self.end_headers()
                self.wfile.write(data); return
        super().do_GET()

class BrowserAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1",0),Handler)
        threading.Thread(target=cls.server.serve_forever,daemon=True).start()
        cls.url = f"http://127.0.0.1:{cls.server.server_port}/gezi/"
        cls.p = sync_playwright().start()
        args = {"headless":True}
        if os.environ.get("GEZI_CHROME"):
            args["executable_path"] = os.environ["GEZI_CHROME"]
        cls.browser = cls.p.chromium.launch(**args)
    @classmethod
    def tearDownClass(cls):
        cls.browser.close(); cls.p.stop(); cls.server.shutdown(); cls.server.server_close()
    def setUp(self):
        Handler.changed = None; Handler.fail = False; Handler.shell_marker = None; Handler.shell_requests = []
        self.errors=[]; self.ctxs=[]
    def tearDown(self):
        for c in self.ctxs: c.close()
        self.assertFalse(self.errors, self.errors)
    def page(self,w=390,h=844,seed_all=True):
        ctx=self.browser.new_context(viewport={"width":w,"height":h},has_touch=True)
        self.ctxs.append(ctx)
        if seed_all: ctx.add_init_script("""if(!localStorage.getItem('gezi_location_v1')) localStorage.setItem('gezi_location_v1',JSON.stringify({v:1,city:"",district:""}))""")
        ctx.route(re.compile(".*"),lambda route: route.continue_() if route.request.url.startswith(self.url) else route.abort())
        p=ctx.new_page()
        p.on("pageerror",lambda e:self.errors.append(str(e)))
        p.goto(self.url)
        p.wait_for_selector(".place-item",timeout=20000)
        p.evaluate("() => navigator.serviceWorker.ready")
        p.wait_for_function("() => !!navigator.serviceWorker.controller",timeout=20000)
        return p,ctx
    def count(self,p): return p.evaluate("window.__GEZI_APP__.getState().filteredPlaces.length")
    def pull(self,p):
        p.evaluate("""() => {
          const list=document.querySelector('#placeList'); list.scrollTop=0;
          const touch=(y)=>new Touch({identifier:1,target:list,clientX:50,clientY:y});
          list.dispatchEvent(new TouchEvent('touchstart',{touches:[touch(100)],bubbles:true}));
          list.dispatchEvent(new TouchEvent('touchmove',{touches:[touch(225)],bubbles:true}));
          list.dispatchEvent(new TouchEvent('touchend',{touches:[],changedTouches:[touch(225)],bubbles:true}));
        }""")
    def test_g06_layout_and_theme(self):
        for w,h in [(360,800),(390,844),(1366,768),(844,390),(768,1024)]:
            with self.subTest(w=w,h=h):
                p,_=self.page(w,h)
                self.assertTrue(p.locator(".place-item").first.is_visible())
                self.assertRegex(p.locator(".place-item .g-rating-tag").first.inner_text(),r"^★ [0-9],[0-9] \([0-9.]+ oy\)$")
                self.assertEqual(p.locator(".archive-rating-note").count(),1)
                p.locator(".place-item").first.scroll_into_view_if_needed()
                self.assertTrue(p.locator(".place-item").first.evaluate("""el=>{let r=el.getBoundingClientRect();return r.bottom>0&&r.top<innerHeight}"""))
                self.assertTrue(p.evaluate("document.documentElement.scrollWidth<=innerWidth"))
                p.locator(".atlas-theme-toggle").first.click()
                self.assertEqual(p.locator("html").get_attribute("data-tema"),"dark")
                p.locator(".place-item").first.scroll_into_view_if_needed()
                self.assertTrue(p.evaluate("document.documentElement.scrollWidth<=innerWidth"))
    def test_desktop_card_rows_and_gaps(self):
        # Same real Gaziantep/Şahinbey results, desktop and desktop mode on a phone.
        for w,h,mobile,forced in [(1366,768,False,False),(980,820,False,False),(390,844,True,True),(390,844,True,False)]:
            for theme in ("light","dark"):
                with self.subTest(w=w,h=h,mobile=mobile,forced=forced,theme=theme):
                    ctx=self.browser.new_context(viewport={"width":w,"height":h},screen={"width":w,"height":h},is_mobile=mobile,has_touch=mobile)
                    self.ctxs.append(ctx)
                    ctx.route(re.compile(".*"),lambda r:r.continue_() if r.request.url.startswith(self.url) else r.abort())
                    ctx.add_init_script("localStorage.setItem('gezi_location_v1',JSON.stringify({v:1,city:'Gaziantep',district:'Şahinbey'}));localStorage.setItem('tema',"+json.dumps(theme)+");"+("localStorage.setItem('gezi-atlasi-layout-v1','desktop');" if forced else ""))
                    page=ctx.new_page();page.on("pageerror",lambda e:self.errors.append(str(e)))
                    page.goto(self.url)
                    page.wait_for_function("window.__GEZI_APP__?.getState().filteredPlaces.length >= 20")
                    page.locator("#placeList .place-item").first.wait_for()
                    values=page.locator("#placeList").evaluate("""el=>{
                      const style=getComputedStyle(el),cards=[...el.querySelectorAll('.place-item')];
                      const rects=cards.map(c=>{const r=c.getBoundingClientRect();return {x:r.x,y:r.y,bottom:r.bottom,height:r.height,w:r.width}});
                      return {rects,gap:parseFloat(style.rowGap),layout:document.documentElement.dataset.layout,city:document.querySelector('#ilSelect').value,theme:document.documentElement.dataset.tema,display:style.display,overflow:document.documentElement.scrollWidth>innerWidth};
                    }""")
                    self.assertEqual(values["city"],"Gaziantep")
                    self.assertEqual(values["theme"],theme)
                    self.assertFalse(values["overflow"],values)
                    self.assertEqual(values["gap"],8)
                    cards=values["rects"]
                    self.assertGreaterEqual(len(cards),20)
                    if not mobile or forced:
                        self.assertEqual(values["layout"],"desktop")
                        self.assertEqual(values["display"],"grid")
                        for i in range(0,len(cards)-1,2):
                            left,right=cards[i:i+2]
                            self.assertAlmostEqual(left["y"],right["y"],delta=0.5)
                            self.assertAlmostEqual(left["bottom"],right["bottom"],delta=0.5)
                            self.assertAlmostEqual(right["x"]-(left["x"]+left["w"]),8,delta=0.5)
                            if i+2<len(cards):
                                self.assertAlmostEqual(cards[i+2]["y"]-left["bottom"],8,delta=0.5)
                    else:
                        self.assertEqual(values["layout"],"mobile")
                        self.assertEqual(values["display"],"flex")
                        for a,b in zip(cards,cards[1:]):
                            self.assertAlmostEqual(b["y"]-a["bottom"],8,delta=0.5)

    def test_header_city_selector_neutral_theme(self):
        for w,h in [(320,800),(390,844),(1366,768)]:
            with self.subTest(w=w,h=h):
                p,_=self.page(w,h,seed_all=False)
                select=p.locator("#ilSelect")
                def verify():
                    layout=select.evaluate("""el=>{
                      const probe=document.createElement('span');
                      probe.style.cssText='background:var(--card2);border:1px solid var(--line);color:var(--ink)';
                      el.parentElement.append(probe);
                      const a=getComputedStyle(el),b=getComputedStyle(probe),r=el.getBoundingClientRect();
                      const result={actual:[a.backgroundColor,a.borderTopColor,a.color],expected:[b.backgroundColor,b.borderTopColor,b.color],width:r.width,height:r.height,inside:r.left>=0&&r.right<=innerWidth,theme:document.documentElement.dataset.tema};
                      probe.remove();return result
                    }""")
                    self.assertEqual(layout["actual"],layout["expected"],layout)
                    self.assertGreaterEqual(layout["height"],44)
                    self.assertTrue(layout["inside"],layout)
                self.assertEqual(select.input_value(),"Gaziantep")
                verify()
                select.select_option("")
                verify()
                select.select_option("Ankara")
                verify()
                p.locator(".atlas-theme-toggle").first.click()
                self.assertEqual(p.locator("html").get_attribute("data-tema"),"dark")
                verify()
                select.select_option("")
                verify()
                select.select_option("Ankara")
                verify()
    def marker_weight(self,p):
        return p.evaluate("""() => {
          const b=document.querySelector('#map').getBoundingClientRect();
          return [...document.querySelectorAll('.leaflet-marker-icon')].reduce((sum,n)=>{
            let r=n.getBoundingClientRect(),x=r.x+r.width/2,y=r.y+r.height/2;
            return sum+(x>=b.left&&x<=b.right&&y>=b.top&&y<=b.bottom?(parseInt(n.innerText,10)||1):0);
          },0);
        }""")
    def test_g07_map_resize(self):
        # Area records remain in the list but must never produce a map point.
        rows=json.loads((BASE/"data/yerler.json").read_text(encoding="utf-8"))
        scopes={x["id"] for x in json.loads((BASE/"data/scope_areas.json").read_text(encoding="utf-8"))}
        self.assertEqual(len(rows),8796)
        self.assertEqual(len(scopes),44)
        self.assertTrue(scopes.issubset({x["id"] for x in rows}))
        point_count=sum(x["id"] not in scopes for x in rows)
        self.assertEqual(point_count,8752)
        p,_=self.page(1440,1050)
        self.assertEqual(self.count(p),8796)
        self.assertFalse(p.locator("#map").is_visible())
        p.locator("#desktopMapBtn").click()
        p.wait_for_timeout(500)
        self.assertEqual(self.marker_weight(p),point_count)
        p.set_viewport_size({"width":390,"height":844})
        p.locator("#viewMapBtn").click()
        p.wait_for_timeout(700)
        self.assertEqual(self.marker_weight(p),point_count)
        p.set_viewport_size({"width":1366,"height":768})
        p.wait_for_timeout(700)
        if not p.locator("#map").is_visible():
            p.locator("#desktopMapBtn").click()
            p.wait_for_timeout(700)
        self.assertEqual(self.marker_weight(p),point_count)
        for _ in range(3):
            p.locator(".leaflet-control-zoom-in").click()
            p.wait_for_timeout(750)
        p.wait_for_timeout(800)
        zoomed = self.marker_weight(p)
        self.assertLess(zoomed,point_count)
        p.set_viewport_size({"width":1300,"height":740})
        p.wait_for_timeout(1000)
        self.assertLess(self.marker_weight(p),point_count)
    def test_verified_giresun_district_filter_and_guide(self):
        dataset=json.loads((BASE/"data/yerler.json").read_text(encoding="utf-8"))
        assigned=[x for x in dataset if x["city"]=="Giresun" and x.get("district")=="Yağlıdere"]
        self.assertGreaterEqual(len(assigned),4)
        for w,h in [(390,844),(1366,768)]:
            p,_=self.page(w,h)
            p.locator("#ilSelect").select_option("Giresun")
            if p.locator("#ilceSelect").is_visible():
                p.locator("#ilceSelect").select_option("Yağlıdere")
            else:
                p.locator("#filterDistrictSelect").select_option("Yağlıdere")
                p.locator("#applyFiltersBtn").click()
            p.wait_for_function("window.__GEZI_APP__.getState().filteredPlaces.length === "+str(len(assigned)))
            self.assertEqual(set(p.evaluate("window.__GEZI_APP__.getState().filteredPlaces.map(x=>x.id)")),{x["id"] for x in assigned})
            p.locator("#searchInput").fill("Gölyanı")
            p.wait_for_function("window.__GEZI_APP__.getState().filteredPlaces.length === 1")
            p.goto(self.url+"rehberler/Giresun-Yaglidere.html")
            p.wait_for_selector("#list")
            self.assertGreater(p.locator("#list").get_by_text("Gölyanı Obası Yaylası",exact=True).count(),0)

    def test_g08_guide_category_remains(self):
        p,_=self.page()
        p.goto(self.url+"rehberler/Ankara.html")
        p.locator("#tabs button[data-a='Müze']").click()
        p.locator("#q").fill("Gençlik Parkı")
        p.wait_for_timeout(350)
        self.assertIn("(0)",p.locator("#tabs button[data-a='Müze']").inner_text())
        p.locator("#tabs button[data-a='']").click()
        self.assertTrue(p.locator("#list").get_by_text("Gençlik Parkı",exact=True).count())
    def test_g09_single_pull_preserves_filter_and_failure(self):
        p,ctx=self.page()
        p.locator("#ilSelect").select_option("Ankara")
        data=json.loads((BASE/"data/yerler.json").read_text(encoding="utf-8"))
        target=next(x for x in data if x["city"]=="Ankara")
        Handler.changed=json.dumps([x for x in data if x["id"]!=target["id"]],ensure_ascii=False).encode()
        before=self.count(p)
        self.pull(p)
        p.wait_for_function(f"window.__GEZI_APP__.getState().filteredPlaces.length === {before-1}",timeout=15000)
        self.assertEqual(p.locator("#ilSelect").input_value(),"Ankara")
        Handler.fail=True
        self.pull(p)
        p.get_by_text("Güncellenemedi; mevcut veriler korunuyor.",exact=True).wait_for()
        self.assertEqual(self.count(p),before-1)
    def test_g12_g13_g14_filters(self):
        p,_=self.page()
        search=p.locator("#searchInput")
        p.locator("#ilSelect").select_option("Ankara")
        search.fill("zelve")
        p.locator("#activeFilterChips button",has_text="Ara: zelve").click()
        self.assertEqual(search.input_value(),"")
        self.assertEqual(p.locator("#ilSelect").input_value(),"Ankara")
        self.assertEqual(p.locator("#activeFilterChips button").count(),1)
        self.assertFalse(p.locator("#clearFiltersInlineBtn").is_visible())
        p.locator("#toggleFiltersBtn").click()
        p.locator("#resetFiltersBtn").click()
        p.locator("#applyFiltersBtn").click()
        self.assertEqual(p.locator("#ilSelect").input_value(),"Ankara")
        p.wait_for_timeout(300)
        self.assertEqual(self.count(p),323)
        p.locator("#ilSelect").select_option("")
        self.assertFalse(p.locator("#activeFilterChips").is_visible())
        self.assertEqual(self.count(p),8796)
        p.locator(".more-btn").click()
        p.evaluate("window.scrollTo(0,800)")
        self.assertGreater(p.evaluate("window.scrollY"),0)
        p.locator("#ilSelect").select_option("Ankara")
        self.assertEqual(p.evaluate("window.scrollY"),0)
        p.locator("#toggleFiltersBtn").click()
        p.locator("#extraFilterDisclosure > summary").click()
        p.locator("#showHiddenRecords").check()
        p.wait_for_function("window.__GEZI_APP__.getState().extraLoaded")
        p.locator("#resetFiltersBtn").click()
        p.locator("#applyFiltersBtn").click()
        p.locator("#ilSelect").select_option("Ankara")
        self.assertEqual(p.locator("#ilSelect option:checked").inner_text(),"Ankara")
        p.locator("#toggleFiltersBtn").click()
        self.assertIn("(323)",p.locator("#filterCitySelect option:checked").inner_text())
        p.locator("#applyFiltersBtn").click()
        p.locator("#ilceSelect").select_option("__unknown_district__")
        # District enrichment changes expected counts; use the committed source, not app state.
        dataset=json.loads((BASE/"data/yerler.json").read_text(encoding="utf-8"))
        scoped={r["id"] for r in json.loads((BASE/"data/scope_areas.json").read_text(encoding="utf-8"))}
        expected={r["id"] for r in dataset if r["city"]=="Ankara" and not r.get("district") and r["id"] not in scoped}
        self.assertTrue(expected)
        self.assertEqual(set(p.evaluate("window.__GEZI_APP__.getState().filteredPlaces.map(x=>x.id)")),expected)
    def test_g10_hidden_favorite(self):
        p,_=self.page()
        p.locator("#toggleFiltersBtn").click()
        p.locator("#extraFilterDisclosure > summary").click()
        p.locator("#showHiddenRecords").check()
        p.wait_for_function("window.__GEZI_APP__.getState().extraLoaded")
        p.locator("#applyFiltersBtn").click()
        p.locator("#searchInput").fill("Hacıbektaş")
        p.wait_for_timeout(350)
        card=p.locator(".place-item").filter(has_text="Atatürk Evi").filter(has_text="çift kayıt").first
        card.locator(".star-btn").click()
        p.reload()
        p.wait_for_function("window.__GEZI_APP__.getState().extraLoaded")
        p.locator("#favQuickBtn").click()
        self.assertEqual(self.count(p),1)
        p.locator("#openPlanBtn").evaluate("el=>el.click()")
        self.assertIn("en az bir",p.locator("#planContent").inner_text())
        p.locator("#includeExtraPlan").check()
        self.assertIn("Atatürk Evi",p.locator("#planContent").inner_text())
        p.locator("#planModal .modal-close").click()
        p.locator(".place-item .star-btn").click()
        self.assertEqual(self.count(p),0)
    def test_g15_vote_badge(self):
        p,_=self.page()
        p.locator("#searchInput").fill("Zelve")
        p.wait_for_timeout(350)
        p.locator(".place-item").first.click()
        p.locator("#detailModal").get_by_text("İstemiyorum",exact=False).first.click()
        p.locator("#detailModal .modal-close").click()
        p.locator(".place-item .star-btn").first.click()
        self.assertEqual(p.locator(".place-item").first.locator(".vote-tag.x").count(),0)
    def test_security_links_and_csv(self):
        import csv
        # Synthetic marker and formula-like text; no actual attack or remote browsing.
        base = json.loads((BASE / "data" / "yerler.json").read_text(encoding="utf-8"))[0]
        bad = dict(base, id="security-test-a", name='=1+1 <mark data-security-marker="true">literal</mark>',
                   lat=39.0, lon=32.0, ziyaret_suresi='<mark data-security-marker="duration">literal</mark>',
                   ziyaret_dk='<mark data-security-marker="minutes">literal</mark>',
                   wikipedia_tr="javascript:/*/wiki/fake*/0", image_url="https://upload.wikimedia.org.evil.invalid/wiki/fake",
                   kultur_portali_url=["https://www.kulturportali.gov.tr@evil.invalid/turkiye/fake"])
        bad.pop("google_cid", None)
        bad.pop("google_place_id", None)
        good = dict(base, id="security-test-b", name="Güvenli Deneme", lat=39.01, lon=32.01,
                    wikipedia_tr="https://tr.wikipedia.org/wiki/Ankara",
                    image_url="", kultur_portali_url=["https://www.kulturportali.gov.tr/turkiye/ankara/gezilecekyer/ankara-kalesi"])
        Handler.changed = json.dumps([bad, good], ensure_ascii=False).encode("utf-8")
        p, _ = self.page()
        card = p.locator(".place-item").filter(has_text="=1+1")
        card.click()
        body = p.locator("#detailBody")
        self.assertIn("literal", body.inner_text())
        self.assertEqual(p.locator("[data-security-marker]").count(), 0)
        self.assertFalse(body.locator('a[href^="javascript:"], a[href*="evil.invalid"]').count())
        self.assertIn("query=39%2C32", body.locator('a[href*="google.com/maps"]').first.get_attribute("href"))
        p.locator("#detailModal .modal-close").click()
        card.locator(".star-btn").click()
        p.locator(".place-item").filter(has_text="Güvenli Deneme").click()
        self.assertEqual(body.locator('a[href="https://tr.wikipedia.org/wiki/Ankara"]').count(), 1)
        self.assertEqual(body.locator('a[href="https://www.kulturportali.gov.tr/turkiye/ankara/gezilecekyer/ankara-kalesi"]').count(), 1)
        p.locator("#detailModal .modal-close").click()
        p.locator("#openPlanBtn").evaluate("el=>el.click()")
        with p.expect_download() as d:
            p.locator("#exportCsvBtn").click()
        rows = list(csv.reader(d.value.path().read_text(encoding="utf-8-sig").splitlines()))
        self.assertTrue(any(row[2] == "'" + bad["name"] for row in rows[1:]))
        print("PASS actual browser detail links + text + CSV")

    def test_shared_atlas_drawer(self):
        for w,h in [(390,844),(1366,768)]:
            p,_ = self.page(w,h)
            for theme in ("light","dark"):
                if theme == "dark":
                    p.locator(".atlas-theme-toggle").first.click()
                p.locator("#openNavBtn").click()
                links = p.locator("#navDrawer .drawer-atlases a")
                self.assertEqual(links.count(),4)
                self.assertEqual(links.evaluate_all("els=>els.map(e=>e.getAttribute('href'))"),[
                    "https://cisey.github.io/turkiye-atlasi/",
                    "https://cisey.github.io/yemek/",
                    "https://cisey.github.io/akaryakit-sarj/",
                    "https://cisey.github.io/konaklama/"])
                links.first.wait_for(state="visible", timeout=5000)
                self.assertTrue(links.first.is_visible())
                self.assertEqual(links.first.evaluate("el=>getComputedStyle(el).borderInlineStartWidth"),"4px")
                self.assertTrue(p.locator("#navDrawer .nav-primary-link").is_visible())
                self.assertEqual(p.locator("#navDrawer [data-nav-action=share]").count(),1)
                self.assertEqual(p.locator("html").get_attribute("data-tema"),theme)
                p.locator("#closeNavBtn").click()
                self.assertEqual(p.locator("#navDrawer").get_attribute("aria-hidden"),"true")
                p.locator("#navDrawer").wait_for(state="hidden", timeout=5000)

    def assert_rating_plain(self, badge):
        evidence=badge.evaluate("""el=>{
          const style=getComputedStyle(el);
          const parent=el.closest('.place-item,.modal-card');
          const rgb=value=>value.match(/\\d+/g).slice(0,3).map(Number);
          const linear=x=>{x/=255;return x<=.04045?x/12.92:((x+.055)/1.055)**2.4};
          const luminance=color=>rgb(color).map(linear).reduce((sum,x,i)=>sum+x*[.2126,.7152,.0722][i],0);
          const fg=luminance(style.color);
          const card=getComputedStyle(parent).backgroundColor;
          const surface=luminance(card);
          const probe=document.createElement('span');probe.style.background='var(--card2)';
          parent.append(probe);const hover=luminance(getComputedStyle(probe).backgroundColor);probe.remove();
          const ratio=bg=>(Math.max(bg,fg)+.05)/(Math.min(bg,fg)+.05);
          return {bg:style.backgroundColor,fg:style.color,ratio:ratio(surface),hover:ratio(hover)}
        }""")
        self.assertEqual(evidence["bg"],"rgba(0, 0, 0, 0)")
        self.assertEqual(evidence["fg"],"rgb(251, 191, 36)" if badge.evaluate("el=>document.documentElement.dataset.tema")=="dark" else "rgb(146, 64, 14)")
        self.assertGreaterEqual(evidence["ratio"],4.5,evidence)
        self.assertGreaterEqual(evidence["hover"],4.5,evidence)

    def test_archive_rating_compact_exact_count(self):
        for w,h in [(320,720),(390,844),(1366,768)]:
            p,_=self.page(w,h)
            for theme in ("light","dark"):
                if theme=="dark": p.locator('.atlas-theme-toggle').first.click()
                p.locator('#ilSelect').select_option('Ankara')
                p.locator('.place-item .g-rating-tag').first.wait_for()
                card=p.locator('.place-item').filter(has=p.locator('.g-rating-tag')).first
                badge=card.locator('.g-rating-tag');label=badge.inner_text()
                self.assertRegex(label,r"^★ [0-9],[0-9] \([0-9.]+ oy\)$")
                self.assertIn('Arşiv',badge.get_attribute('title'))
                self.assert_rating_plain(badge)
                mzk_colors=p.locator('.place-item .mzk-tag').evaluate_all('els=>els.map(el=>getComputedStyle(el).backgroundColor)')
                self.assertTrue(all(c==('rgb(65, 46, 23)' if theme=='dark' else 'rgb(254, 243, 199)') for c in mzk_colors))
                self.assertEqual(p.locator('.archive-rating-note').count(),1)
                card.locator('.place-item-title').click()
                chip=p.locator('.g-rating-chip');chip.wait_for();self.assertEqual(chip.inner_text(),label)
                self.assertIn('Arşiv',chip.get_attribute('title'))
                self.assert_rating_plain(chip)
                p.goto(self.url+'rehberler/Ankara-Altindag.html')
                p.locator('.atlas-guide-shell #list .pt b').first.wait_for()
                self.assertEqual(p.locator('.archive-guide-note').count(),1)
                self.assertRegex(p.locator('#list .pt b[title]').first.inner_text(),r"^★ [0-9],[0-9]$")
                self.assertRegex(p.locator('#list .pt small[title]').first.inner_text(),r"^\([0-9.]+ oy\)$")
                guide_colors=p.locator('#list .pt, #list .pt b[title], #list .pt small[title]').evaluate_all('els=>els.map(el=>getComputedStyle(el).backgroundColor)')
                self.assertTrue(all(c=='rgba(0, 0, 0, 0)' for c in guide_colors))
                self.assertFalse(p.evaluate('document.documentElement.scrollWidth>innerWidth'))
                p.goto(self.url);p.locator('.place-item').first.wait_for()

    def test_atlas_title_links_to_canonical_home(self):
        for w,h in [(390,844),(1366,768)]:
            p,ctx=self.page(w,h)
            for theme in ("light","dark"):
                for path in ("", "kultur-portali.html", "rehberler/", "rehberler/Adiyaman.html", "rehberler/Ankara-Altindag.html"):
                    with self.subTest(w=w,theme=theme,path=path):
                        p.goto(self.url+path)
                        p.locator('.atlas-shared-header .atlas-home-link').wait_for()
                        p.evaluate("theme=>{localStorage.setItem('tema',theme);localStorage.setItem('gezi_location_v1',JSON.stringify({v:1,city:'Ankara',district:''}));localStorage.setItem('gezi-atlasi-layout-v1',innerWidth<768?'mobile':'desktop');document.documentElement.dataset.tema=theme}",theme)
                        link=p.locator('.atlas-shared-header .atlas-home-link')
                        self.assertEqual(link.count(),1)
                        self.assertEqual(link.evaluate("el=>getComputedStyle(el.closest('.atlas-shared-header')).borderRadius"),"12px")
                        self.assertEqual(link.evaluate("el=>getComputedStyle(el.closest('.atlas-shared-header')).borderTopWidth"),"1px")
                        self.assertEqual(link.inner_text(),"Gezi Atlas\u0131")
                        self.assertEqual(link.evaluate("el=>el.href"),self.url)
                        self.assertIsNone(link.get_attribute('target'))
                        self.assertEqual(link.evaluate("el=>getComputedStyle(el).color"),link.evaluate("el=>getComputedStyle(el.parentElement).color"))
                        link.focus()
                        self.assertTrue(link.evaluate("el=>el===document.activeElement"))
                        link.press('Enter') if path else link.click()
                        p.wait_for_url(self.url)
                        p.wait_for_selector('.place-item')
                        self.assertEqual(p.locator('#ilSelect').input_value(),'Ankara')
                        self.assertEqual(p.locator('html').get_attribute('data-tema'),theme)

    def test_compact_filter_toolbar_and_sidebar(self):
        for w,h in [(320,800),(390,844),(1366,768)]:
            for theme in ("light","dark"):
                with self.subTest(w=w,theme=theme):
                    p,_=self.page(w,h)
                    if theme=="dark": p.locator(".atlas-theme-toggle").first.click()
                    p.locator("#ilSelect").select_option("Ankara")
                    baseline=self.count(p)
                    self.assertGreater(baseline,10)
                    toolbar=p.locator(".compact-filters")
                    for name in ("favQuickBtn","sortSelect","minRatingSelect","minReviewsSelect"):
                        control=toolbar.locator("#"+name)
                        self.assertEqual(p.locator("#"+name).count(),1)
                        self.assertTrue(control.is_visible())
                        box=control.bounding_box()
                        self.assertGreaterEqual(box["height"],44)
                        self.assertGreaterEqual(box["width"],44)
                        self.assertGreaterEqual(box["x"],0)
                        self.assertLessEqual(box["x"]+box["width"],w+0.5)
                    self.assertEqual(p.locator("#filtersModal #sortSelect,#filtersModal #minRatingSelect,#filtersModal #minReviewsSelect,#filterStatusPills").count(),0)
                    p.locator("#sortSelect").select_option("oy")
                    p.locator("#minRatingSelect").select_option("4.0")
                    p.locator("#minReviewsSelect").select_option("50")
                    self.assertIn("Yoruma",p.locator("#sortHint").inner_text())
                    self.assertTrue(p.evaluate("""()=>{const s=window.__GEZI_APP__.getState(),p=s.filteredPlaces;return p.length>0&&p.every(x=>x.google_puan>=4&&x.google_oy>=50)&&p.every((x,i)=>i===0||p[i-1].google_oy>=x.google_oy)}"""))
                    self.assertLessEqual(self.count(p),baseline)
                    if w<768: p.locator("#toggleFiltersBtn").click()
                    self.assertEqual(p.locator("#filtersModal .filters-body > :last-child #durationChips").count(),1)
                    self.assertEqual(p.locator("#typeDisclosure,#typeChips").count(),0)
                    self.assertEqual(p.locator("#filtersModal").get_by_text("Alt Türler",exact=True).count(),0)
                    self.assertFalse(p.evaluate("Object.hasOwn(window.__GEZI_APP__.getState().filters,'types')"))
                    category=p.locator("#groupChips button").first
                    group=category.evaluate("el=>el.firstChild.textContent.trim()")
                    category.click()
                    self.assertTrue(p.evaluate("group=>{const s=window.__GEZI_APP__.getState();return s.filters.groups.has(group)&&s.filteredPlaces.length>0&&s.filteredPlaces.every(x=>x.grup===group)&&s.filteredPlaces.every(x=>typeof x.tur==='string')}",group))
                    summary=p.locator("#extraFilterDisclosure > summary")
                    self.assertTrue(summary.is_visible())
                    self.assertEqual(summary.get_attribute("aria-expanded"),"false")
                    self.assertGreaterEqual(summary.bounding_box()["height"],44)
                    self.assertEqual(summary.evaluate("el=>getComputedStyle(el,'::after').borderBottomWidth"),"2px")
                    summary.focus();summary.press("Enter")
                    p.wait_for_function("document.querySelector('#extraFilterDisclosure > summary').getAttribute('aria-expanded')==='true'")
                    self.assertTrue(p.locator("#onlyMuzekart").is_visible())
                    summary.focus();summary.press("Space")
                    p.wait_for_function("document.querySelector('#extraFilterDisclosure > summary').getAttribute('aria-expanded')==='false'")
                    self.assertFalse(p.locator("#extraFilterOptions").is_visible())
                    p.locator("#resetFiltersBtn").click()
                    if w<768: p.locator("#applyFiltersBtn").click()
                    self.assertEqual(p.locator("#sortSelect").input_value(),"puan")
                    self.assertEqual(p.locator("#minRatingSelect").input_value(),"0")
                    self.assertEqual(p.locator("#minReviewsSelect").input_value(),"0")
                    self.assertEqual(self.count(p),baseline)
                    self.assertFalse(p.evaluate("document.documentElement.scrollWidth>innerWidth"))
                    self.assertEqual(p.locator("html").get_attribute("data-tema"),theme)
                    self.assertEqual(p.locator(".g-rating-tag").first.evaluate("el=>getComputedStyle(el).backgroundColor"),"rgba(0, 0, 0, 0)")

    def test_obsolete_type_filter_cannot_hide_places(self):
        p,_=self.page()
        p.locator("#ilSelect").select_option("Ankara")
        baseline=self.count(p)
        # The old type selector existed only in in-memory state. No storage
        # or URL codec ever created it. Even a stale injected property must
        # no longer participate in results, counts or active filter chips.
        p.evaluate("window.__GEZI_APP__.getState().filters.types=new Set(['obsolete type'])")
        p.locator("#sortSelect").select_option("oy")
        self.assertEqual(self.count(p),baseline)
        self.assertFalse(p.locator("#activeFilterChips").get_by_text("obsolete type",exact=False).count())
        p.reload();p.locator(".place-item").first.wait_for()
        self.assertEqual(self.count(p),baseline)
        self.assertFalse(p.evaluate("Object.hasOwn(window.__GEZI_APP__.getState().filters,'types')"))
        self.assertEqual(p.locator("#typeDisclosure,#typeChips").count(),0)

    def test_compact_home_navigation(self):
        p,ctx=self.page()
        self.assertTrue(p.locator("#viewMapBtn").is_visible())
        self.assertFalse(p.locator("#viewListBtn").is_visible())
        p.locator("#viewMapBtn").click()
        self.assertTrue(p.locator("#viewListBtn").is_visible())
        self.assertTrue(p.locator("#map").is_visible())
        p.locator("#viewListBtn").click()
        self.assertTrue(p.locator(".place-item").first.is_visible())
        p.locator("#ilSelect").select_option("Ankara")
        self.assertFalse(p.locator("#ilceSelect").is_disabled())
        p.locator("#sortSelect").select_option("oy")
        self.assertIn("Yoruma",p.locator("#sortHint").inner_text())
        p.locator("#toggleFiltersBtn").click()
        self.assertEqual(p.locator("#filterCitySelect").input_value(),"Ankara")
        p.locator("#extraFilterDisclosure > summary").click()
        p.locator("#onlyMuzekart").check()
        self.assertTrue(p.locator("#activeFilterChips").is_visible())
        p.locator("#applyFiltersBtn").click()
        self.assertFalse(p.locator("#filtersModal").is_visible())
        p.locator("#toggleFiltersBtn").click()
        p.locator("#resetFiltersBtn").click()
        p.locator("#applyFiltersBtn").click()
        for trigger,modal in [("openPlanBtn","planModal"),("openOrtakBtn","ortakModal"),("kumeBtn","kumeModal"),
                              ("shareBtn","shareModal"),("importBtn","importModal"),("editNameBtn","nameModal")]:
            p.locator("#openNavBtn").click()
            p.locator("#"+trigger).click()
            self.assertEqual(p.locator("#navDrawer").get_attribute("aria-hidden"),"true")
            self.assertTrue(p.locator("#"+modal).is_visible(),modal)
            p.locator("#"+modal+" .modal-close").first.click()
        self.assertEqual(p.locator(".footer-sources summary").count(),0)
        self.assertTrue(p.locator(".footer-sources a[href='./kultur-portali.html']").is_visible())
        self.assertEqual(p.locator(".layout-footer").count(),1)
        p.locator(".layout-switch button[data-layout=desktop]").click()
        self.assertEqual(p.locator("html").get_attribute("data-layout"),"desktop")
        p.locator(".layout-switch button[data-layout=mobile]").click()
        self.assertEqual(p.locator("html").get_attribute("data-layout"),"mobile")
        self.assertTrue(p.evaluate("document.documentElement.scrollWidth<=innerWidth"))

    def test_guide_responsive_text_and_shared_layout_preferences(self):
        for w,h,mobile in [(320,720,True),(360,800,True),(390,844,True),(414,896,True),(1366,768,False)]:
            for theme in ("light","dark"):
                ctx=self.browser.new_context(viewport={"width":w,"height":h},screen={"width":w,"height":h},is_mobile=mobile,has_touch=mobile)
                self.ctxs.append(ctx)
                ctx.route(re.compile(".*"),lambda r:r.continue_() if r.request.url.startswith(self.url) else r.abort())
                ctx.add_init_script(f"localStorage.setItem('tema','{theme}')")
                page=ctx.new_page()
                page.on("pageerror",lambda e:self.errors.append(str(e)))
                page.goto(self.url+"rehberler/")
                page.locator(".atlas-subpage-layout button").first.wait_for()
                expect="mobile" if mobile else "desktop"
                self.assertEqual(page.locator("html").get_attribute("data-layout"),expect)
                page.locator('a[href="./Adiyaman.html"],a[href="Adiyaman.html"]').first.click()
                page.locator(".atlas-subpage-layout button").first.wait_for()
                page.wait_for_function("getComputedStyle(document.querySelector('footer.foot')).fontSize==='11.84px'")
                page.locator("#list .row").first.wait_for()
                self.assertEqual(page.locator("html").get_attribute("data-layout"),expect)
                self.assertIn("Cendere Köprüsü",page.locator("#list .row").first.inner_text())
                data=page.evaluate("""()=>({width:innerWidth,doc:document.documentElement.scrollWidth,wrap:document.querySelector('.wrap').getBoundingClientRect().width,body:document.querySelector('#list .row .body').getBoundingClientRect().width,h:document.querySelector('#list .row').getBoundingClientRect().height})""")
                self.assertEqual(data["width"],data["doc"],data)
                self.assertGreaterEqual(data["body"],130,data)
                self.assertLess(data["h"],200,data)
                self.assertGreaterEqual(data["wrap"],(w-48 if not mobile else w-24),data)
                footer=page.locator("footer.foot")
                href=footer.locator("a").evaluate_all("xs=>xs.map(x=>x.getAttribute('href'))")
                for url in ("./index.html","../","https://cisey.github.io/","https://github.com/cisey/gezi"):
                    self.assertIn(url,href)
                self.assertEqual(footer.evaluate("e=>getComputedStyle(e).fontSize"),"11.84px")
                self.assertEqual(footer.evaluate("e=>getComputedStyle(e).lineHeight"),"18.944px")
                if w==390:
                    page.locator("#tabs").get_by_text("Harita",exact=False).click()
                    page.locator("#map").wait_for(state="visible")
                    page.locator(".leaflet-marker-icon").first.wait_for()
                    page.locator('#tabs button[data-a=""]').click()
                    page.locator("#list .row").first.wait_for()
                    page.locator('.atlas-subpage-layout button[data-layout="desktop"]').click()
                    self.assertEqual(page.locator("html").get_attribute("data-layout"),"desktop")
                    self.assertEqual(page.locator("meta[name=viewport]").get_attribute("content"),"width=1100")
                    page.goto(self.url+"rehberler/Ankara-Altindag.html")
                    page.locator(".atlas-subpage-layout button").first.wait_for()
                    page.wait_for_function("getComputedStyle(document.querySelector('footer.foot')).fontSize==='11.84px'")
                    self.assertEqual(page.locator("html").get_attribute("data-layout"),"desktop")
                    self.assertGreaterEqual(page.locator(".wrap").evaluate("e=>e.getBoundingClientRect().width"),1050)
                    page.locator('.atlas-subpage-layout button[data-layout="mobile"]').click()
                    page.goto(self.url+"kultur-portali.html")
                    page.locator(".atlas-subpage-layout button").first.wait_for()
                    self.assertEqual(page.locator("html").get_attribute("data-layout"),"mobile")
                    self.assertEqual(page.locator("footer.foot .atlas-subpage-footer-projects a").count(),2)
                    page.goto(self.url);page.locator(".place-item").first.wait_for()
                    self.assertEqual(page.locator("html").get_attribute("data-layout"),"mobile")

    def test_footer_rows_native_and_phone_desktop(self):
        for w,h,mobile,forced in [(320,720,True,False),(390,844,True,False),(390,844,True,True),(1366,768,False,False)]:
            for theme in ("light","dark"):
                ctx=self.browser.new_context(viewport={"width":w,"height":h},screen={"width":w,"height":h},is_mobile=mobile,has_touch=mobile)
                self.ctxs.append(ctx)
                ctx.route(re.compile(".*"),lambda r:r.continue_() if r.request.url.startswith(self.url) else r.abort())
                ctx.add_init_script(f"localStorage.setItem('tema','{theme}');" + ("localStorage.setItem('gezi-atlasi-layout-v1','desktop')" if forced else ""))
                page=ctx.new_page();page.goto(self.url);page.locator(".place-item").first.wait_for()
                footer=page.locator(".layout-footer");footer.scroll_into_view_if_needed()
                values=page.evaluate("""() => { const b=q=>{let e=document.querySelector(q),r=e.getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height}};let f=document.querySelector('.layout-footer');return {f:b('.layout-footer'),s:b('.footer-sources'),p:b('.footer-project-links'),l:b('.layout-switch'),style:getComputedStyle(f).fontSize,links:[...f.querySelectorAll('a')].map(x=>x.getAttribute('href')),overflow:document.documentElement.scrollWidth>innerWidth,layout:document.documentElement.dataset.layout,summary:!!f.querySelector('summary')}}""")
                self.assertFalse(values["summary"])
                self.assertEqual(footer.get_by_text("Kaynaklar",exact=True).count(),0)
                self.assertLessEqual(values["p"]["y"]-(values["s"]["y"]+values["s"]["h"]),1)
                self.assertLessEqual(values["f"]["h"],125,(w,h,mobile,forced,theme,values))
                self.assertFalse(values["overflow"])
                self.assertEqual(values["style"],"11.84px")
                self.assertEqual(values["links"],["https://github.com/topografya/veri/tree/v2026.10.0/sinirlar","https://opendatacommons.org/licenses/odbl/1-0/","./kultur-portali.html","https://cisey.github.io/","https://github.com/cisey/gezi"])
                self.assertLessEqual(values["s"]["y"]+values["s"]["h"],values["p"]["y"]+1)
                self.assertLessEqual(values["p"]["y"]+values["p"]["h"],values["l"]["y"]+1)
                for name in ("s","p","l"):
                    self.assertAlmostEqual(values[name]["x"]+values[name]["w"]/2,values["f"]["x"]+values["f"]["w"]/2,delta=2)
                self.assertEqual(values["layout"],"desktop" if forced or not mobile else "mobile")

    def test_navigation_revalidates_warm_http_cache_after_reopen(self):
        # No Playwright routing here: routing disables the actual browser HTTP cache.
        Handler.shell_marker="old"
        ctx=self.browser.new_context(viewport={"width":390,"height":844},has_touch=True,is_mobile=True)
        self.ctxs.append(ctx)
        p=ctx.new_page()
        cdp=ctx.new_cdp_session(p);cdp.send("Network.enable");cdp.send("Network.setBlockedURLs",{"urls":["https://*"]})
        p.goto(self.url);p.locator(".place-item").first.wait_for()
        p.wait_for_function("!!navigator.serviceWorker.controller")
        self.assertEqual(p.locator('meta[name="test-shell"]').get_attribute("content"),"old")
        Handler.shell_marker="new";Handler.shell_requests=[]
        other=ctx.new_page();p.close()
        cdp=ctx.new_cdp_session(other);cdp.send("Network.enable");cdp.send("Network.setBlockedURLs",{"urls":["https://*"]})
        other.goto(self.url);other.locator(".place-item").first.wait_for()
        self.assertEqual(other.locator('meta[name="test-shell"]').get_attribute("content"),"new")
        self.assertTrue(any(v=="new" and cc in ("no-cache","max-age=0") for v,cc in Handler.shell_requests),Handler.shell_requests)
        self.assertEqual(other.locator("#ilSelect").input_value(),"Gaziantep")
        ctx.set_offline(True)
        other.reload();other.locator(".place-item").first.wait_for()
        self.assertEqual(other.locator('meta[name="test-shell"]').get_attribute("content"),"new")

    def test_gaziantep_default_and_explicit_location_persistence(self):
        p,ctx=self.page(seed_all=False)
        self.assertEqual(p.locator("#ilSelect").input_value(),"Gaziantep")
        self.assertEqual(self.count(p),92)
        self.assertFalse(p.evaluate("window.__GEZI_APP__.getState().nearby.active"))
        p.locator("#ilSelect").select_option("Ankara")
        p.locator("#ilceSelect").select_option("Altındağ")
        dataset=json.loads((BASE/"data/yerler.json").read_text(encoding="utf-8"))
        expected={r["id"] for r in dataset if r["city"]=="Ankara" and r.get("district")=="Altındağ"}
        self.assertTrue(expected)
        self.assertEqual(set(p.evaluate("window.__GEZI_APP__.getState().filteredPlaces.map(x=>x.id)")),expected)
        p.reload();p.wait_for_selector(".place-item")
        self.assertEqual(p.locator("#ilSelect").input_value(),"Ankara")
        self.assertEqual(p.locator("#ilceSelect").input_value(),"Altındağ")
        p.locator("#clearFiltersInlineBtn").click()
        self.assertEqual(p.locator("#ilSelect").input_value(),"Ankara")
        self.assertEqual(p.locator("#ilceSelect").input_value(),"")
        self.assertEqual(self.count(p),323)
        p.locator("#ilSelect").select_option("")
        p.reload();p.wait_for_selector(".place-item")
        self.assertEqual(p.locator("#ilSelect").input_value(),"")
        self.assertEqual(self.count(p),8796)
        ctx.grant_permissions(["geolocation"])
        ctx.set_geolocation({"latitude":39.9334,"longitude":32.8597})
        p.reload();p.wait_for_selector(".place-item");p.wait_for_timeout(300)
        self.assertFalse(p.evaluate("window.__GEZI_APP__.getState().nearby.active"))
        p.locator("#nearbyBtn").click()
        p.wait_for_function("window.__GEZI_APP__.getState().nearby.active")
        self.assertGreater(self.count(p),0)

    def test_scope_memberships_no_point_actions_or_exports(self):
        p,ctx=self.page()
        area="kultur-89231ba629469641"
        name="100. Yıl Atatürk Kültür Parkı"
        raw=json.loads((BASE/"data/yerler.json").read_text(encoding="utf-8"))
        a=next(x for x in raw if x["id"]==area)
        ordinary=next(x for x in raw if x["city"]=="Gaziantep" and x.get("district")=="Şahinbey")
        p.locator("#ilSelect").select_option("Gaziantep")
        for district in ("Şahinbey","Şehitkamil",""):
            p.locator("#ilceSelect").select_option(district)
            self.assertEqual(p.evaluate("id=>window.__GEZI_APP__.getState().filteredPlaces.filter(x=>x.id===id).length",area),1)
        self.assertEqual(p.evaluate("id=>{const x=window.__GEZI_APP__.getState().placesById.get(id);return [x.district,x.lat,x.lon]}",area),[a["district"],a["lat"],a["lon"]])
        p.locator("#searchInput").fill(name)
        card=p.locator(".place-item").filter(has_text=name)
        self.assertIn("Birden çok ilçe",card.inner_text())
        card.locator(".star-btn").click()
        card.click()
        body=p.locator("#detailBody")
        self.assertEqual(body.locator('a[href*="google.com/maps"], #detailShowOnMapBtn').count(),0)
        self.assertTrue(body.locator('a[href*="kulturportali.gov.tr"]').count())
        p.locator("#detailModal .modal-close").click()
        # Legacy stored favorite and start ID remain persisted but are not route stops.
        p.evaluate("id=>window.__GEZI_APP__.getState().planStartByCity.Gaziantep=id",area)
        p.locator("#openPlanBtn").evaluate("el=>el.click()")
        self.assertIn("rota planına eklenmez",p.locator("#planContent").inner_text())
        p.locator("#planModal .modal-close").click()
        p.reload();p.wait_for_selector(".place-item")
        self.assertEqual(p.evaluate("id=>window.__GEZI_APP__.getState().votes[id]",area),"g")
        p.evaluate("id=>{const x=JSON.parse(localStorage.getItem('gezi_votes_v1'));x[id]='g';localStorage.setItem('gezi_votes_v1',JSON.stringify(x))}",ordinary["id"])
        p.reload();p.wait_for_selector(".place-item")
        p.locator("#openPlanBtn").evaluate("el=>el.click()")
        for selector in ("#exportCsvBtn","#exportKmlBtn"):
            with p.expect_download() as d:p.locator(selector).click()
            data=d.value.path().read_text(encoding="utf-8-sig")
            self.assertNotIn(name,data)
            self.assertIn(ordinary["name"],data)
        p.locator("#planModal .modal-close").click()
        p.locator("#searchInput").fill("")
        ctx.grant_permissions(["geolocation"])
        ctx.set_geolocation({"latitude":a["lat"],"longitude":a["lon"]})
        p.locator("#nearbyBtn").click()
        p.wait_for_function("window.__GEZI_APP__.getState().nearby.active")
        self.assertFalse(p.evaluate("id=>window.__GEZI_APP__.getState().filteredPlaces.some(x=>x.id===id)",area))
        for file in ("Gaziantep.html","Gaziantep-Sahinbey.html","Gaziantep-Sehitkamil.html"):
            p.goto(self.url+"rehberler/"+file)
            p.locator("#q").fill(name)
            card=p.locator(".row").filter(has_text=name)
            self.assertTrue(card.count())
            self.assertFalse(card.locator(".map-btn").count())
            self.assertIn("Birden çok ilçe",card.inner_text())
        p.goto(self.url+"kultur-portali.html")
        p.locator("#query").fill(name)
        card=p.locator("#cards article").filter(has_text=name)
        self.assertTrue(card.count())
        self.assertFalse(card.locator('a[href*="google.com/maps"]').count())
        self.assertIn("Tek konum yok",card.inner_text())

    def test_favorite_only_filter_preserves_marks_and_period_metadata(self):
        for w,h in [(390,844),(1366,768)]:
            p,_=self.page(w,h)
            p.evaluate("""() => localStorage.setItem('gezi_votes_v1',JSON.stringify({'9016':'g','1':'b','2':'x'}))""")
            p.reload();p.wait_for_selector(".place-item")
            if w<1000: p.locator("#toggleFiltersBtn").click()
            self.assertEqual(p.locator("#filterStatusPills").count(),0)
            self.assertEqual(p.locator("#periodChips").count(),0)
            self.assertTrue(p.locator("#durationChips").is_visible())
            if w<1000: p.locator("#applyFiltersBtn").click()
            favorite=p.locator("#favQuickBtn")
            self.assertIn("Favoriler",favorite.inner_text())
            favorite.click()
            self.assertEqual(self.count(p),1)
            self.assertEqual(favorite.get_attribute("aria-pressed"),"true")
            favorite.click()
            self.assertEqual(self.count(p),8796)
            self.assertEqual(favorite.get_attribute("aria-pressed"),"false")
            self.assertEqual(p.evaluate("JSON.parse(localStorage.getItem('gezi_votes_v1'))"),{'9016':'g','1':'b','2':'x'})
            self.assertTrue(p.evaluate("window.__GEZI_APP__.getState().places.find(x=>x.id==='9016').donem === 'Osmanlı'"))

    def test_reviewed_exclusions_preserve_tomb_favorite(self):
        p,_=self.page()
        p.evaluate("""() => {
          localStorage.setItem('gezi_votes_v1',JSON.stringify({'osm-way-331191334':'g','1':'b'}))
          localStorage.setItem('gezi_friends_v1',JSON.stringify([{n:'Test',g:['osm-way-331191334'],b:[],x:[]}]))
        }""")
        p.reload()
        p.wait_for_selector(".place-item")
        p.wait_for_function("window.__GEZI_APP__.getState().places.length===8796")
        self.assertEqual(p.evaluate("JSON.parse(localStorage.getItem('gezi_votes_v1'))"),{'9016':'g','1':'b'})
        self.assertEqual(p.evaluate("JSON.parse(localStorage.getItem('gezi_friends_v1'))[0].g"),['9016'])
        p.locator("#searchInput").fill("Fatih Sultan Mehmet Türbesi")
        p.wait_for_timeout(400)
        self.assertEqual(self.count(p),1)
        self.assertIn("681",p.locator(".place-item").first.inner_text())
        p.locator("#searchInput").fill("gelinlik")
        p.wait_for_timeout(400)
        self.assertEqual(self.count(p),0)
        p.locator("#searchInput").fill("SPA & Wellness")
        p.wait_for_timeout(400)
        self.assertEqual(self.count(p),0)
        p.locator("#searchInput").fill("")
        p.wait_for_timeout(400)
        p.locator("#favQuickBtn").click()
        self.assertEqual(self.count(p),1)
        self.assertIn("Fatih Sultan Mehmet Türbesi",p.locator(".place-item").first.inner_text())

    def test_g16_cold_offline_and_missing_guide(self):
        p,ctx=self.page()
        ctx.set_offline(True)
        p.reload()
        p.wait_for_selector(".place-item",timeout=15000)
        self.assertEqual(self.count(p),8796)
        res=p.goto(self.url+"rehberler/Ankara.html")
        self.assertEqual(res.status,503)
        self.assertEqual(p.title(),"Çevrimdışı")
        result=p.evaluate("""async()=>{try{const r=await fetch('./missing.js');return r.ok?await r.text():r.status}catch{return 'network-error'}}""")
        self.assertEqual(result,"network-error")

if __name__ == "__main__": unittest.main()
