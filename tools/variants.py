# Genera les variants de prova de la ludoteca (public/a.html, b.html, c.html) a partir de la plantilla.
import re, sys, pathlib
base = pathlib.Path(sys.argv[1]).read_text()
out = pathlib.Path(sys.argv[2])

# --- canvis comuns ---
s = base
s = s.replace('const isCa = (g) => (g.languages || []).includes("Catalan") || /catal[aà]n?/i.test(g.name);', 'const isCa = (g) => (g.languages || []).includes("Catalan");')
s = s.replace('rating: (a, b) => (b.rating || 0) - (a.rating || 0),', 'rating: (a, b) => (b.bayes || 0) - (a.bayes || 0) || (b.rating || 0) - (a.rating || 0),')
s = s.replace('$("#sr").textContent = g.rating || "—";', '$("#sr").textContent = g.rating || "—";')
# barra per canviar de variant
switch = '''<div class="vbar" role="navigation" aria-label="Variants"><strong>Prototips:</strong><a href="a.html" data-v="a">A · Clàssica</a><a href="b.html" data-v="b">B · Cartell</a><a href="./">Actual</a></div>'''
s = s.replace('$("#openf").addEventListener("click", () => (matchMedia("(max-width:860px)").matches ? openF() : $("#filters").scrollIntoView({ behavior: "smooth" })));', '$("#openf").addEventListener("click", () => {\n  const mob = matchMedia("(max-width:860px)").matches;\n  if (mob || document.body.classList.contains("v-b")) return openF();\n  const hid = document.body.classList.toggle("nofilters");\n  $("#openf").setAttribute("aria-expanded", !hid);\n});\ndocument.addEventListener("click", (e) => { if (e.target.id === "fshade") closeF(); });\ndocument.addEventListener("keydown", (e) => { if (e.key === "Escape" && $("#filters").classList.contains("open")) closeF(); });')
s = s.replace('</aside>', '</aside>\n<div id="fshade" hidden></div>', 1)
s = s.replace('<body>', '<body class="__V__">\n' + switch)
# franja amb el títol (només es veu a la variant B) i "chips" ràpids
s = s.replace('<div class="cover">${img}</div>', '<div class="cover">${img}<span class="band"><span class="bt">${esc(clean(g.name))}</span></span></div>')
quick = '''<div class="quick" id="quick" aria-label="Filtres ràpids">
<button class="qchip" data-k="players" data-v="2">2 jugadors</button><button class="qchip" data-k="players" data-v="4">4 jugadors</button><button class="qchip" data-k="players" data-v="6">6 jugadors</button>
<button class="qchip" data-k="time" data-v="0-30">Ràpids</button><button class="qchip" data-k="time" data-v="121-9999">Llargs</button>
<button class="qchip" data-k="weight" data-v="0-2.25">Fàcils</button><button class="qchip" data-k="weight" data-v="3-5">Experts</button>
<button class="qchip" data-k="type" data-v="ca">En català</button></div>'''
s = s.replace('<p class="count" id="count"></p>', quick + '\n<div class="rhead"><p class="count" id="count"></p><div class="view" role="group" aria-label="Vista"><button id="vgrid" aria-pressed="true" aria-label="Quadrícula"><svg class="i" viewBox="0 0 24 24"><rect x="4" y="4" width="7" height="7"/><rect x="13" y="4" width="7" height="7"/><rect x="4" y="13" width="7" height="7"/><rect x="13" y="13" width="7" height="7"/></svg></button><button id="vlist" aria-pressed="false" aria-label="Llista"><svg class="i" viewBox="0 0 24 24"><path d="M4 6h16M4 12h16M4 18h16"/></svg></button></div></div>')
js = '''
// Variants: vista llista/quadrícula i filtres ràpids
$("#vgrid").addEventListener("click", () => { $("#grid").classList.remove("as-list"); $("#vgrid").setAttribute("aria-pressed", true); $("#vlist").setAttribute("aria-pressed", false); });
$("#vlist").addEventListener("click", () => { $("#grid").classList.add("as-list"); $("#vlist").setAttribute("aria-pressed", true); $("#vgrid").setAttribute("aria-pressed", false); });
$("#quick").addEventListener("click", (e) => {
  const b = e.target.closest(".qchip"); if (!b) return;
  const box = document.querySelector(`.chips[data-key="${b.dataset.k}"]`);
  const chip = [...box.querySelectorAll(".chip")].find((c) => c.dataset.v === b.dataset.v);
  if (chip) chip.click(); else { state[b.dataset.k] = b.getAttribute("aria-pressed") === "true" ? null : b.dataset.v.split("-").map(Number); render(); }
  document.querySelectorAll(".qchip").forEach((q) => {
    const k = q.dataset.k, v = q.dataset.v;
    const on = k === "type" ? state.type.has(v) : JSON.stringify(state[k]) === JSON.stringify(k === "players" ? +v : v.split("-").map(Number));
    q.setAttribute("aria-pressed", on);
  });
});
document.querySelectorAll(".vbar a").forEach((a) => a.dataset.v && document.body.classList.contains("v-" + a.dataset.v) && a.setAttribute("aria-current", "page"));
</script>'''
s = s.replace('</script>\n</body>', js + '\n</body>')

common_css = '''
.vbar{display:flex;flex-wrap:wrap;gap:6px 14px;align-items:center;justify-content:center;background:#111;color:#eee;font:13px Inter,sans-serif;padding:8px 12px}
.vbar a{color:#ccc;text-decoration:none;padding:2px 8px;border-radius:6px}
.vbar a[aria-current]{background:#fff;color:#111;font-weight:700}
.rhead{display:flex;justify-content:space-between;align-items:center;margin-bottom:12px}
.rhead .count{margin:0}
.view{display:flex;border:1px solid var(--line);border-radius:10px;overflow:hidden;background:#fff}
.view button{width:40px;height:36px;border:0;background:transparent;display:flex;align-items:center;justify-content:center}
.view button[aria-pressed=true]{background:var(--brown);color:var(--cream)}
.quick{display:none}
@media (min-width:861px){body.nofilters aside.filters{display:none!important}}
#openf[aria-expanded=false]{background:transparent!important;color:var(--orange-d)!important}
.band{display:none}
.grid.as-list{grid-template-columns:1fr!important;gap:8px}
.grid.as-list .card{flex-direction:row;align-items:center;border-radius:10px}
.grid.as-list .cover{width:64px;flex:none;aspect-ratio:4/5}
.grid.as-list .badges{position:static;order:3;width:auto;padding-right:10px}
.grid.as-list .band{display:none!important}
.grid.as-list .body{flex-direction:row;flex-wrap:wrap;align-items:center;gap:4px 14px}
.grid.as-list .name{flex:1 1 220px}
.grid.as-list .pips{margin:0}
'''
variants = {
  "a": '''
/* A · Clàssica: molt a prop de Darkstone, amb els colors del CROM */
.v-a .h{font-family:Inter,sans-serif;font-weight:900;text-transform:none;letter-spacing:-.03em}
.v-a .hero{padding:64px 20px 48px}
.v-a .hero h1{font-size:clamp(40px,7vw,68px)}
.v-a .torn{display:none}
.v-a .card{background:#fff;border:0;border-radius:18px;box-shadow:0 1px 2px rgba(63,32,32,.08),0 8px 20px rgba(63,32,32,.06)}
.v-a .cover{aspect-ratio:1/1}
.v-a .tools .btn.fill{background:var(--orange-d);border-color:var(--orange-d)}
.v-a .tools .btn:not(.fill),.v-a select.sort{border-color:var(--orange-d);color:var(--orange-d)}
.v-a .pips i.on{background:var(--orange-d)}
.v-a aside.filters{background:#fff;border:0;box-shadow:0 1px 2px rgba(63,32,32,.08)}
''',
  "b": '''
/* B · Cartell: estructura de Darkstone amb la gràfica dels cartells del CROM */
.v-b aside.filters{display:none}
.v-b aside.filters.open{display:flex}
.v-b .layout{display:block}
.v-b .quick{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 14px}
.v-b .qchip{height:38px;padding:0 14px;border-radius:999px;border:1px solid #C9B497;background:var(--paper);font-weight:600;font-size:14px}
.v-b .qchip[aria-pressed=true]{background:var(--brown);border-color:var(--brown);color:var(--cream)}
.v-b .grid{grid-template-columns:repeat(auto-fill,minmax(190px,1fr))}
.v-b .card{border-radius:8px;border:0;background:var(--brown);color:var(--cream)}
.v-b .cover{position:relative;aspect-ratio:3/4}
.v-b .band{display:block;position:absolute;left:0;right:0;bottom:0;background:var(--brown);padding:12px 12px 4px}
.v-b .band::before{content:"";position:absolute;left:0;right:0;top:-9px;height:10px;background:var(--brown);clip-path:polygon(0 60%,6% 20%,13% 70%,21% 10%,29% 60%,37% 30%,46% 80%,54% 20%,62% 70%,70% 10%,79% 60%,87% 25%,94% 70%,100% 30%,100% 100%,0 100%)}
.v-b .bt{font:700 19px/1.05 Oswald,sans-serif;text-transform:uppercase;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.v-b .body .name{display:none}
.v-b .body{padding:2px 12px 12px}
.v-b .facts{color:#E5D3C4}
.v-b .pips i{background:#6E3B30}.v-b .pips i.on{background:#F2B08E}
.v-b .count{color:var(--muted)}
@media (min-width:861px){.v-b #openf{display:inline-flex}
.v-b aside.filters.open{position:fixed;top:0;right:0;bottom:0;left:auto;width:400px;max-height:none;z-index:60;border-radius:0;border:0;padding:0;flex-direction:column;box-shadow:-20px 0 40px rgba(40,15,10,.25)}
.v-b aside.filters.open .fhead{display:flex;align-items:center;justify-content:space-between;padding:18px 22px;border-bottom:1px solid var(--line)}
.v-b aside.filters.open .fbody{flex:1;overflow:auto;padding:18px 22px}
.v-b aside.filters.open .fapply{display:block;padding:14px 22px 22px;border-top:1px solid var(--line)}
.v-b aside.filters.open .fapply .btn{width:100%}
.v-b aside.filters.open ~ #fshade{display:block;position:fixed;inset:0;z-index:55;background:rgba(40,15,10,.4)}}

/* B · vista de llista: files clares, com un inventari */
.v-b .grid.as-list{grid-template-columns:1fr!important;gap:0;background:var(--paper);border:1px solid var(--line);border-radius:12px;overflow:hidden}
.v-b .grid.as-list .card{flex-direction:row;align-items:center;gap:14px;background:transparent;color:var(--brown);border:0;border-bottom:1px solid var(--line);border-radius:0;padding:10px 16px}
.v-b .grid.as-list .card:last-child{border-bottom:0}
.v-b .grid.as-list .card:hover{transform:none;box-shadow:none;background:#F7EFE2}
.v-b .grid.as-list .cover{width:46px;aspect-ratio:3/4;border-radius:5px;flex:none}
.v-b .grid.as-list .body{padding:0;flex-direction:column;align-items:flex-start;flex-wrap:nowrap;gap:4px;flex:1;min-width:0}
.v-b .grid.as-list .body .name{display:block;flex:none;max-width:100%;font:600 17px/1.15 Oswald,sans-serif;text-transform:uppercase;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.v-b .grid.as-list .facts{color:var(--muted)}
.v-b .grid.as-list .pips i{background:#E2D4BC}.v-b .grid.as-list .pips i.on{background:var(--orange)}
.v-b .grid.as-list .badges{position:static;order:3;flex:none;width:auto;padding:0;gap:6px;justify-content:flex-end}
.v-b .grid.as-list .badges span:empty{display:none}
.v-b .grid.as-list .badge{background:#EADBC4;color:var(--brown)}
.v-b .grid.as-list .badge.cat{background:#F4D23C}
@media (min-width:861px){
.v-b .grid.as-list .body{flex-direction:row;align-items:center;gap:24px}
.v-b .grid.as-list .body .name{flex:1 1 0;min-width:0;font-size:18px}
.v-b .grid.as-list .facts{flex:none;width:250px;font-size:14px}
.v-b .grid.as-list .pips{flex:none;margin:0;padding:0}
.v-b .grid.as-list .badges{width:170px}}
@media (max-width:860px){.v-b .grid.as-list .body .name{white-space:normal;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;font-size:16px}}
@media (max-width:560px){.v-b .grid{grid-template-columns:1fr 1fr;gap:12px}.v-b .bt{font-size:15px}.v-b .band{padding:10px 10px 3px}.v-b .body{padding:2px 10px 10px}.v-b .quick{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;margin-right:-20px;padding-right:20px}.v-b .quick::-webkit-scrollbar{display:none}.v-b .qchip{flex:none}}
''',
}
for v, css in variants.items():
    page = s.replace("__V__", "v-" + v).replace("</style>", common_css + css + "</style>")
    page = page.replace("<title>Ludoteca · CROM", f"<title>Prototip {v.upper()} · Ludoteca · CROM")
    (out / f"{v}.html").write_text(page)
    if v == "b":  # la B és la versió triada: index.html sense la barra de prototips
        main = re.sub(r'<div class="vbar".*?</div>\n', '', page, count=1, flags=re.S)
        main = main.replace("<title>Prototip B · Ludoteca · CROM", "<title>Ludoteca · CROM")
        (out / "index.html").write_text(main)
print("ok")
