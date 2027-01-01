(() => {
  "use strict";
  const base = new URL("./", document.currentScript.src);
  const get = id => document.getElementById(id);
  const element = (tag, className, text) => {
    const item = document.createElement(tag);
    if (className) item.className = className;
    if (text !== undefined) item.textContent = text;
    return item;
  };
  let installPrompt = null;
  let installed = matchMedia("(display-mode: standalone)").matches || navigator.standalone === true;
  const syncInstall = () => {
    const button = get("install-app");
    if (button) button.hidden = installed;
    if (installed && get("install-note")) get("install-note").hidden = true;
  };
  // Capture before the UI and before an alt-page manifest is inserted.
  window.addEventListener("beforeinstallprompt", event => {
    event.preventDefault();
    installPrompt = event;
    syncInstall();
  });
  window.addEventListener("appinstalled", () => {
    installPrompt = null;
    installed = true;
    syncInstall();
  });
  const standalone = matchMedia("(display-mode: standalone)");
  standalone.addEventListener?.("change", event => {
    installed = event.matches || navigator.standalone === true;
    syncInstall();
  });
  if (!document.querySelector('link[rel="manifest"]')) {
    const link = element("link"); link.rel = "manifest"; link.href = new URL("manifest.webmanifest", base).href; document.head.append(link);
  }
  if (!document.querySelector('link[rel="icon"]')) {
    const link = element("link"); link.rel = "icon"; link.type = "image/svg+xml"; link.href = new URL("favicon.svg", base).href; document.head.append(link);
  }
  if (!document.querySelector("link[data-atlas-shell-css]")) {
    const link = element("link"); link.rel = "stylesheet"; link.href = new URL("atlas-shell.css?v=20270101-compact-rating", base).href; link.dataset.atlasShellCss = ""; document.head.append(link);
  }
  const setupInstall = () => {
    const button = get("install-app"), note = get("install-note");
    if (!button || !note || button.dataset.installBound) return;
    button.dataset.installBound = "true";
    const fallback = () => {
      note.hidden = false;
      note.textContent = "Tarayıcı menüsünden Ana ekrana ekle veya Uygulamayı yükle seçeneğini kullan. iPhone’da Safari’nin Paylaş menüsünde Ana Ekrana Ekle bulunur.";
    };
    button.addEventListener("click", async () => {
      if (!installPrompt) { fallback(); return; }
      const prompt = installPrompt;
      installPrompt = null;
      button.disabled = true;
      try {
        await prompt.prompt();
        const result = await prompt.userChoice;
        if (result.outcome === "accepted") { installed = true; note.hidden = true; syncInstall(); }
      } catch { fallback(); }
      finally { button.disabled = false; }
    });
    syncInstall();
  };
  const links = [
    ["Türkiye Atlası","https://cisey.github.io/turkiye-atlasi/","#0369a1"],
    ["Lezzet Atlası","https://cisey.github.io/yemek/","#ea580c"],
    ["Yakıt ve Şarj Atlası","https://cisey.github.io/akaryakit-sarj/","#2563eb"],
    ["Konaklama Atlası","https://cisey.github.io/konaklama/","var(--atlas-lodging)"]
  ];
  const layoutKey = "gezi-atlasi-layout-v1";
  const layoutMedia = matchMedia("(min-width: 768px)");
  let layoutChoice = "auto";
  function readLayoutChoice() {
    try { const saved = localStorage.getItem(layoutKey); if (["mobile","desktop","auto"].includes(saved)) layoutChoice = saved; } catch {}
  }
  function applySubpageLayout() {
    const mode = layoutChoice === "auto" ? (layoutMedia.matches ? "desktop" : "mobile") : layoutChoice;
    const phoneDesktop = mode === "desktop" && layoutChoice === "desktop" && screen.width < 768;
    const html = document.documentElement;
    html.dataset.layout = mode;
    html.toggleAttribute("data-desktop-phone", phoneDesktop);
    const viewport = document.querySelector('meta[name="viewport"]');
    if (viewport) viewport.content = phoneDesktop ? "width=1100" : "width=device-width, initial-scale=1.0, viewport-fit=cover";
    for (const button of document.querySelectorAll(".atlas-subpage-layout button")) button.setAttribute("aria-pressed", String(button.dataset.layout === mode));
    window.dispatchEvent(new Event("resize"));
  }
  const pagePath = new URL(location.href).pathname;
  const isSubpage = pagePath !== base.pathname && pagePath !== new URL("index.html",base).pathname;
  if (isSubpage) { readLayoutChoice(); applySubpageLayout(); layoutMedia.addEventListener("change", () => { if (layoutChoice === "auto") applySubpageLayout(); }); }

  function setupSubpageFooter() {
    const footer = document.querySelector("footer.foot");
    if (!footer || footer.classList.contains("atlas-subpage-footer")) return;
    const source = element("div","atlas-subpage-footer-source");
    const localLinks = element("div","atlas-subpage-footer-local");
    const projects = element("div","atlas-subpage-footer-projects");
    const projectURLs = ["https://cisey.github.io/","https://github.com/cisey/gezi"];
    const originals = [...footer.querySelectorAll("a")];
    const projectMap = new Map();
    for (const a of originals) {
      if (projectURLs.includes(a.href)) projectMap.set(a.href,a);
      else { if (localLinks.childNodes.length) localLinks.append(element("span",null," · ")); localLinks.append(a); }
    }
    // Keep existing source descriptions; remove only separators left by moving anchors.
    for (const child of [...footer.childNodes]) {
      if (child.nodeType === Node.TEXT_NODE) {
        const value = child.textContent.trim().replace(/[·\s]+$/,"");
        if (value) source.append(document.createTextNode(value));
      } else if (child.nodeType === Node.ELEMENT_NODE && child.tagName === "P") source.append(child);
    }
    for (const [i,url] of projectURLs.entries()) {
      if (i) projects.append(element("span",null,"·"));
      const a = projectMap.get(url) || element("a",null,i===0?"Projeler":"GitHub");
      a.href=url;projects.append(a);
    }
    const layout = element("div","atlas-subpage-layout");layout.setAttribute("role","group");layout.setAttribute("aria-label","Ekran düzeni");
    for (const [mode,label] of [["mobile","Mobil"],["desktop","Masaüstü"]]) {
      const button=element("button",null,label);button.type="button";button.dataset.layout=mode;
      button.addEventListener("click",()=>{layoutChoice=mode;try{localStorage.setItem(layoutKey,mode)}catch{}applySubpageLayout();});layout.append(button);
    }
    footer.classList.add("atlas-source-standard","atlas-subpage-footer");
    footer.replaceChildren(source);
    if(localLinks.childNodes.length) footer.append(localLinks);
    footer.append(projects,layout);
    applySubpageLayout();
  }
  const subpage = () => {
    const nav = document.querySelector(".top-nav") || document.querySelector("header > nav");
    if (!nav || get("atlas-subpage-menu-open")) return;
    const theme = nav.querySelector("#temaBtn,#atlasThemeToggle");
    if (!theme) return;
    // Keep distinct local navigation (the portal's duplicate Home link becomes one).
    const local = new Map();
    for (const anchor of nav.querySelectorAll("a")) local.set(anchor.href, anchor);
    const crumbs = element("div","atlas-subpage-links");
    for (const anchor of local.values()) crumbs.append(anchor);
    const primary = element("div","atlas-shared-header");
    const open = element("button",null,"☰");open.id="atlas-subpage-menu-open";open.type="button";open.setAttribute("aria-label","Menüyü aç");open.setAttribute("aria-controls","atlas-subpage-drawer");open.setAttribute("aria-expanded","false");
    const svg = document.createElementNS("http://www.w3.org/2000/svg","svg");
    for (const [key,value] of Object.entries({viewBox:"0 0 24 24",fill:"none",stroke:"currentColor","stroke-width":"2","stroke-linecap":"round","aria-hidden":"true"})) svg.setAttribute(key,value);
    const path=document.createElementNS("http://www.w3.org/2000/svg","path");path.setAttribute("d","M4 6h16M4 12h16M4 18h16");svg.append(path);open.replaceChildren(svg);
    const brand=element("strong"),home=element("a","atlas-home-link","Gezi Atlası");home.href=base.href;brand.append(home);
    primary.append(open,brand,theme);
    nav.classList.add("atlas-subpage-nav");nav.replaceChildren(primary,crumbs);
    if (nav.classList.contains("top-nav")) {
      const wrap=nav.closest(".wrap");
      if (wrap && wrap.parentElement===document.body) {document.body.classList.add("atlas-guide-shell");document.body.insertBefore(nav,wrap);}
    }
    const updateTheme = () => {
      const dark=document.documentElement.dataset.tema==="dark";
      theme.textContent=dark?"☀":"☾";
      const label=dark?"Açık temaya geç":"Koyu temaya geç";
      theme.setAttribute("aria-label",label);theme.title=label;theme.setAttribute("aria-pressed",String(dark));
    };
    new MutationObserver(updateTheme).observe(document.documentElement,{attributes:true,attributeFilter:["data-tema"]});
    updateTheme();
    const drawer=element("dialog","atlas-side-menu");drawer.id="atlas-subpage-drawer";drawer.setAttribute("aria-labelledby","atlas-subpage-drawer-title");
    const head=element("div","drawer-head");const title=element("h2",null,"Gezi Atlası");title.id="atlas-subpage-drawer-title";
    const close=element("button",null,"×");close.id="atlas-subpage-menu-close";close.type="button";close.setAttribute("aria-label","Menüyü kapat");close.autofocus=true;head.append(title,close);
    const sections=element("div","drawer-links"), atlases=element("section","drawer-nav drawer-atlases");
    atlases.setAttribute("aria-label","Diğer atlaslar");atlases.append(element("h3",null,"Diğer atlaslar"));
    for(const [label,url,color] of links){const a=element("a",null,label+" ");a.href=url;a.target="_blank";a.rel="noopener noreferrer";a.style.setProperty("--atlas-color",color);const arrow=element("span",null,"↗");arrow.setAttribute("aria-hidden","true");a.append(arrow);atlases.append(a);}
    const install=element("button",null,"Ana ekrana ekle");install.id="install-app";install.type="button";install.hidden=true;
    const note=element("p");note.id="install-note";note.setAttribute("role","status");note.hidden=true;
    sections.append(atlases,install,note);drawer.append(head,sections);document.body.append(drawer);
    open.addEventListener("click",()=>{if(!drawer.open){drawer.showModal();open.setAttribute("aria-expanded","true");}});
    close.addEventListener("click",()=>drawer.close());
    drawer.addEventListener("close",()=>open.setAttribute("aria-expanded","false"));
    drawer.addEventListener("click",event=>{if(event.target!==drawer)return;const r=drawer.getBoundingClientRect();if(event.clientX<r.left||event.clientX>r.right||event.clientY<r.top||event.clientY>r.bottom)drawer.close();});
    document.body.classList.add("atlas-subpage-shell");
    setupSubpageFooter();
  };
  const mount=()=>{if(!get("navDrawer"))subpage();setupInstall();};
  if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",mount,{once:true});else mount();
})();
