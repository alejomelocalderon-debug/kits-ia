#!/usr/bin/env python3
"""Genera el PDF editorial de un volumen del kit y sus portadas.

Uso: python3 _plantilla/kit_volumen.py <kit.md> <carpeta_salida> [--volumen 1]
Requiere pandoc, pypdf, Pillow y Playwright (Chromium). Usa el logo (marca/), las letras (fonts/) y las imágenes (img/) del sitio.

Convenciones del Markdown:
- "# N. Título (subtítulo)" abre un módulo en página nueva.
- "**N.M Título**" seguido de un bloque de código = tarjeta de prompt.
- Bloques "::: formula / checklist / caso / resultado / volumen / servicio" = cajas de diseño.
- "- [ ] texto" = casilla para marcar.
"""
import pathlib, re, subprocess, sys, json, io
from pypdf import PdfReader, PdfWriter

args = sys.argv[1:]
MD, SALIDA = pathlib.Path(args[0]), pathlib.Path(args[1])
VOL = args[args.index("--volumen") + 1] if "--volumen" in args else "1"
SALIDA.mkdir(parents=True, exist_ok=True)

C = dict(tinta="#2B1036", tinta2="#3d1c4b", crema="#F8F3FB", crema2="#F0E7F5", tomate="#E5195F",
         azafran="#FFC21A", oliva="#0A8746", borde="#E0D3E8", gris="#6b5676")
RAIZ = pathlib.Path(__file__).resolve().parent.parent
from PIL import Image
(SALIDA / "img").mkdir(exist_ok=True)
for f in (RAIZ / "img").glob("*.webp"):  # en JPG el PDF pesa diez veces menos
    if not f.stem.startswith("corte-") and not f.stem.endswith("-s"):
        Image.open(f).convert("RGB").save(SALIDA / "img" / (f.stem + ".jpg"), quality=84)
IMG = (SALIDA / "img").resolve().as_uri()
# imagen y color de cada módulo
MOD = {"0": ("prompts", "m"), "1": ("menu", "m"), "2": ("cafe", "b"), "3": ("costos", "b"), "4": ("redes", "s"), "5": ("whatsapp", "c"),
       "6": ("resenas", "r"), "7": ("mitad", "m"), "8": ("cocina", "b"), "9": ("equipo", "s"), "10": ("equilibrio", "c"), "11": ("local", "r"),
       "12": ("automatiza", "r"), "13": ("gratis", "s"), "14": ("treinta", "m"), "15": ("enero", "s"), "16": ("sal", "m"), "17": ("medida", "m")}
TONO = {"m": ("#FFC21A", "#2B1036"), "b": ("#2B1036", "#fff"), "s": ("#86D0F7", "#2B1036"), "c": ("#0A8746", "#fff"), "r": ("#E5195F", "#fff")}
def logo(variante="", alto=34):
    return f'<img src="{(RAIZ / "marca").as_uri()}/atajo-ia-logo{variante}.svg" style="height:{alto}px;display:block" alt="Atajo IA">'

ICONOS = {
 "0": '<path d="M4 6h16M4 12h10M4 18h7"/><circle cx="18" cy="16" r="3"/>',
 "1": '<path d="M12 3v3M12 18v3M3 12h3M18 12h3"/><circle cx="12" cy="12" r="5"/><path d="M10 12l1.5 1.5L14.5 10"/>',
 "2": '<path d="M5 4h14v16H5z"/><path d="M9 8h6M9 12h6M9 16h3"/>',
 "3": '<path d="M4 20h16"/><path d="M6 17a6 6 0 0 1 12 0"/><path d="M12 9V7"/>',
 "4": '<rect x="4" y="4" width="16" height="16" rx="4"/><circle cx="12" cy="12" r="3.5"/><circle cx="17" cy="7" r=".8"/>',
 "5": '<path d="M20 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 20 12z"/>',
 "6": '<path d="M12 3l2.6 5.6 6 .7-4.5 4.1 1.3 6L12 16.5 6.6 19.4l1.3-6L3.4 9.3l6-.7z"/>',
 "7": '<path d="M5 21V10M19 21V10M3 10h18"/><path d="M7 10a5 5 0 0 1 10 0"/>',
 "8": '<path d="M6 13V4M10 13V4M8 4v17"/><path d="M16 21V4c2.5 0 3.5 3 3.5 7H16"/>',
 "9": '<circle cx="9" cy="8" r="3"/><circle cx="17" cy="9" r="2.4"/><path d="M3 20a6 6 0 0 1 12 0M15 20a4.5 4.5 0 0 1 6-4.2"/>',
 "10": '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
 "11": '<path d="M12 21s-7-5.5-7-11a7 7 0 0 1 14 0c0 5.5-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/>',
 "12": '<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>',
 "13": '<path d="M4 7h16v13H4z"/><path d="M9 7V4h6v3M4 12h16"/>',
 "14": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4M8 15l2 2 4-4"/>',
 "15": '<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M9 8l1.5 1.5L13 7M9 14l1.5 1.5L13 13"/>',
 "16": '<path d="M5 4h11a3 3 0 0 1 3 3v13H8a3 3 0 0 1-3-3z"/><path d="M5 17a3 3 0 0 1 3-3h11"/>',
 "17": '<path d="M4 20 20 4M14 4h6v6"/><circle cx="7" cy="7" r="2"/><circle cx="17" cy="17" r="2"/>',
}
def icono(n, size=34, color="#fff", sw=2):
    return (f'<svg viewBox="0 0 24 24" width="{size}" height="{size}" fill="none" stroke="{color}" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICONOS.get(n, ICONOS["0"])}</svg>')

# ---------- Markdown -> HTML ----------
md = MD.read_text(encoding="utf-8")
md = re.sub(r"^---\n.*?\n---\n", "", md, count=1, flags=re.S)
cuerpo = subprocess.run(["pandoc", "-f", "markdown", "-t", "html5", "--wrap=none"], input=md,
                        capture_output=True, text=True, check=True).stdout
cuerpo = re.sub(r"<hr\s*/?>", "", cuerpo)

n_prompts = len(re.findall(r'<p><strong>\d+\.\d+\s', cuerpo))

def tarjeta(m):
    return (f'<div class="prompt"><div class="ph"><span class="num">{m.group(1)}</span><span>{m.group(2)}</span>'
            f'<span class="tag">Prompt</span></div><div class="pt">{m.group(3).strip()}</div></div>')
cuerpo = re.sub(r'<p><strong>(\d+\.\d+)\s+(.*?)</strong></p>\s*<pre><code>(.*?)</code></pre>', tarjeta, cuerpo, flags=re.S)
cuerpo = re.sub(r'<pre><code>(.*?)</code></pre>', lambda m: (
    '<div class="prompt ficha"><div class="ph"><span class="num">★</span><span>Plantilla para copiar y pegar</span></div>'
    f'<div class="pt">{m.group(1).strip()}</div></div>'), cuerpo, flags=re.S)

# casillas
cuerpo = re.sub(r'<li><label><input type="checkbox" ?/?>(.*?)</label></li>', r'<li class="caja"><span class="box"></span><span>\1</span></li>', cuerpo, flags=re.S)
# notas (blockquote)
cuerpo = cuerpo.replace("<blockquote>", '<div class="nota">').replace("</blockquote>", "</div>")

# módulos
modulos = []
def seccion(m):
    titulo = m.group(2)
    n = re.match(r"(\d+)\.\s*(.*)", titulo)
    num, texto = (n.group(1), n.group(2)) if n else ("0", titulo)
    sub = ""
    mm = re.search(r"\((.*?)\)\s*$", texto)
    if mm:
        sub, texto = mm.group(1), texto[:mm.start()].strip()
    modulos.append((num, texto, sub))
    etiqueta = "Introducción" if num == "0" else f"Módulo {num}"
    img, tono = MOD.get(num, ("prompts", "m"))
    fondo, letra = TONO[tono]
    return (f'<section class="sec"><div class="banda" style="background:{fondo};color:{letra}"><img src="{IMG}/{img}.jpg" alt="">'
            f'<div class="btxt"><small>{etiqueta}</small><h1>{texto}</h1>' + (f'<p class="sub">{sub}</p>' if sub else '') + '</div></div>')
cuerpo = re.sub(r'<h1([^>]*)>(.*?)</h1>', seccion, cuerpo)
partes = re.split(r'(?=<section class="sec)', cuerpo)
cuerpo = partes[0] + "".join(p + "</section>" for p in partes[1:])
cuerpo = re.sub(r'(<p><strong>Atajo IA</strong> · Kit de IA.*?</p>\s*<p>.*?</p>)', r'<div class="licencia">\1</div>', cuerpo, flags=re.S)

n_checklists = cuerpo.count('class="checklist"')

FUENTES = f'''@font-face{{font-family:"Dela";src:url({(RAIZ / "fonts/dela-gothic.woff2").as_uri()})}}
@font-face{{font-family:"Figtree";font-weight:300 900;src:url({(RAIZ / "fonts/figtree.woff2").as_uri()})}}'''
CSS = FUENTES + f'''
@page{{size:A4;margin:16mm 0 18mm}}
*{{box-sizing:border-box}}
html,body{{margin:0}}
body{{font-family:Figtree,system-ui,sans-serif;color:{C['tinta']};font-size:10.4pt;line-height:1.58;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
h1,h2,h3,.serif{{font-family:Dela,sans-serif;font-weight:400}}
p{{margin:0 0 2.6mm}}
strong{{font-weight:700}}
.sec{{padding:0 18mm;break-before:page}}
.sec:first-child{{break-before:auto}}
.banda{{border-radius:20px;overflow:hidden;margin:0 0 8mm;break-inside:avoid;break-after:avoid}}
.banda img{{display:block;width:100%;height:94mm;object-fit:cover}}
.btxt{{padding:6mm 9mm 8mm}}
.banda small{{font-weight:700;font-size:10pt}}
.banda h1{{font-size:25pt;line-height:1.1;margin:1.5mm 0 0;font-weight:400}}
.banda .sub{{margin:2.5mm 0 0;font-size:11.5pt;font-weight:500}}
h2{{font-size:14pt;color:{C['tinta']};margin:7mm 0 3mm;break-after:avoid;display:flex;align-items:center;gap:8px}}
ul,ol{{padding-left:6mm;margin:0 0 3mm}}
li{{margin:1.1mm 0}}
.prompt{{border:1px solid {C['borde']};border-radius:12px;margin:0 0 3.2mm;break-inside:avoid;overflow:hidden;background:#fff}}
.ph{{display:flex;align-items:center;gap:9px;background:{C['crema2']};padding:2mm 4mm;font-weight:700;font-size:10pt}}
.num{{background:{C['tomate']};color:#fff;border-radius:99px;padding:1px 9px;font-size:8.5pt;flex:none}}
.tag{{margin-left:auto;font-size:7.5pt;letter-spacing:.14em;text-transform:uppercase;color:{C['gris']};font-weight:600}}
.pt{{padding:2.6mm 4mm 2.8mm;white-space:pre-wrap;font-size:9.6pt;border-left:4px solid {C['tomate']};font-family:Figtree,sans-serif}}
.ficha .pt{{border-left-color:{C['azafran']};font-size:9.2pt}}
table{{break-inside:avoid;width:100%;border-collapse:separate;border-spacing:0;border:1px solid {C['borde']};border-radius:12px;overflow:hidden;margin:3mm 0 5mm;font-size:9.6pt}}
th{{background:{C['tinta']};color:#fff;text-align:left;padding:2.6mm 3.5mm;font-size:9.4pt}}
td{{padding:2.4mm 3.5mm;border-top:1px solid {C['borde']};vertical-align:top}}
tr:nth-child(even) td{{background:{C['crema']}}}
td:first-child{{font-weight:700}}
.formula{{background:{C['crema2']};border-radius:14px;padding:5mm 6mm;margin:3mm 0 5mm;break-inside:avoid;border:1px solid {C['borde']}}}
.formula p{{margin:0 0 2mm}}
.formula p:first-child strong{{font:400 12pt Dela,sans-serif;color:{C['tomate']}}}
.nota{{background:#FFF1C9;border-left:4px solid {C['azafran']};border-radius:0 12px 12px 0;padding:3.5mm 5mm;margin:3mm 0 5mm;break-inside:avoid;font-size:9.8pt}}
.nota p{{margin:0}}
.checklist{{background:#DDF3E6;border-radius:14px;padding:5mm 6mm 3mm;margin:6mm 0 4mm;break-inside:avoid}}
.checklist p:first-child strong{{color:{C['oliva']};text-transform:uppercase;letter-spacing:.12em;font-size:8.8pt}}
ul.task-list{{list-style:none;padding:0}}
li.caja{{display:flex;gap:9px;align-items:flex-start}}
.box{{flex:none;width:12px;height:12px;border:1.6px solid {C['oliva']};border-radius:3px;margin-top:3px;background:#fff}}
.resultado{{background:#DDF3E6;border-radius:12px;padding:3.5mm 5mm;margin:2mm 0 6mm;break-inside:avoid}}
.resultado p{{margin:0}}
.resultado strong{{color:{C['oliva']}}}
.caso{{border:1.5px solid {C['tinta']};border-radius:16px;padding:6mm 7mm 3mm;margin:0 0 6mm;break-inside:avoid;position:relative;background:#fff}}
.caso p:first-child{{margin:-6mm -7mm 4mm;padding:4mm 7mm;background:{C['tinta']};color:#fff;border-radius:14px 14px 0 0}}
.caso p:first-child strong{{font:400 12pt Dela,sans-serif}}
.volumen{{border:1px solid {C['borde']};border-left:6px solid {C['azafran']};border-radius:14px;padding:5mm 6mm 2mm;margin:0 0 4mm;break-inside:avoid;background:{C['crema']}}}
.volumen p:first-child strong{{font:400 11pt Dela,sans-serif;color:{C['tinta']}}}
.volumen p:first-child:after{{content:"Próximamente";float:right;font:700 7.5pt Figtree,sans-serif;letter-spacing:.14em;text-transform:uppercase;background:{C['tinta']};color:{C['azafran']};padding:3px 9px;border-radius:99px}}
.servicio{{background:{C['tinta']};color:#fff;border-radius:18px;padding:8mm 8mm 5mm;margin:6mm 0;break-inside:avoid;position:relative;overflow:hidden}}
.servicio:after{{content:"";position:absolute;right:-20mm;bottom:-24mm;width:60mm;height:60mm;border-radius:50%;background:{C['tomate']};opacity:.9}}
.servicio>*{{position:relative;z-index:1}}
.servicio p:first-child strong{{font:400 17pt Dela,sans-serif;color:{C['azafran']}}}
.servicio p:last-child{{background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.25);border-radius:12px;padding:4mm 5mm;max-width:140mm}}
.licencia{{margin-top:10mm;padding-top:5mm;border-top:2px solid {C['borde']};font-size:8.8pt;color:{C['gris']}}}
code{{font-family:Figtree,sans-serif;background:{C['crema2']};padding:0 4px;border-radius:4px;font-size:.95em}}
'''

body_html = f'<!doctype html><html lang="es"><head><meta charset="utf-8"><style>{CSS}</style></head><body>{cuerpo}</body></html>'
(SALIDA / "cuerpo.html").write_text(body_html, encoding="utf-8")

PIE = (f'<div style="width:100%;font-family:Figtree,sans-serif;font-size:7.5pt;color:{C["gris"]};padding:0 18mm;display:flex;justify-content:space-between;align-items:center">'
       f'<span><b style="color:{C["tomate"]}">Atajo IA</b> · Kit de IA para Restaurantes · Volumen {VOL}</span>'
       '<span style="font-weight:700;color:#2B1036"><span class="pageNumber"></span></span></div>')

def render(jobs):
    (SALIDA / "jobs.json").write_text(json.dumps(jobs))
    js = r'''
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const jobs=JSON.parse(fs.readFileSync(process.argv[2]));const b=await chromium.launch();
for(const j of jobs){
 if(j.tipo==='pdf'){const p=await b.newPage();await p.goto('file://'+j.html);await p.waitForTimeout(300);
  await p.pdf({path:j.out,format:'A4',printBackground:true,preferCSSPageSize:!j.pie,displayHeaderFooter:!!j.pie,
   headerTemplate:'<span></span>',footerTemplate:j.pie||'<span></span>',margin:j.pie?{top:'16mm',bottom:'18mm'}:undefined});await p.close();}
 else{const q=await b.newPage({viewport:{width:j.w,height:j.h},deviceScaleFactor:2});await q.goto('file://'+j.html);await q.waitForTimeout(300);
  await q.screenshot({path:j.out});await q.close();}}
await b.close();})();'''
    (SALIDA / "render.js").write_text(js)
    subprocess.run(["node", str(SALIDA / "render.js"), str(SALIDA / "jobs.json")], check=True)

S = str(SALIDA.resolve())
render([{"tipo": "pdf", "html": S + "/cuerpo.html", "out": S + "/cuerpo.pdf", "pie": PIE}])

# páginas donde empieza cada módulo (para el índice)
lector = PdfReader(str(SALIDA / "cuerpo.pdf"))
paginas = {}
for i, pg in enumerate(lector.pages, 1):
    t = pg.extract_text() or ""
    if i == 1: paginas.setdefault("0", 1)
    for num, tit, _ in modulos:
        if num != "0" and num not in paginas and re.search(rf"Módulo\s*{num}\s+{re.escape(tit.split()[0])}", t[:120]):
            paginas[num] = i
total_body = len(lector.pages)

# ---------- Portada, presentación e índice ----------
stats = [(f"{n_prompts}", "prompts listos"), (f"{len([m for m in modulos if m[0] != '0'])}", "módulos"),
         ("5", "automatizaciones"), ("3", "casos prácticos"), (f"{n_checklists}", "listas de verificación")]
CSS_F = CSS.replace("@page{size:A4;margin:16mm 0 18mm}", "@page{size:A4;margin:0}") + f'''
.pagina{{width:210mm;height:297mm;position:relative;overflow:hidden;page-break-after:always}}
.portada{{background:#FFC61F;color:{C['tinta']};padding:17mm 17mm}}
.portada h1{{font:400 44pt/1.02 Dela,sans-serif;margin:13mm 0 0;position:relative;z-index:2;letter-spacing:-.01em}}
.portada .vol{{font-weight:700;font-size:13pt;margin:5mm 0 0;position:relative;z-index:2}}
.portada .plato{{position:absolute;left:0;bottom:0;width:210mm;height:196mm;object-fit:cover;object-position:0 50%;-webkit-mask-image:linear-gradient(#0000,#000 16%)}}
.portada .logo{{position:relative;z-index:2}}
.stats{{position:absolute;z-index:2;left:0;right:0;bottom:0;background:{C['tinta']};color:#fff;display:grid;grid-template-columns:repeat(5,1fr);padding:6mm 17mm}}
.stats b{{display:block;font:400 21pt/1.1 Dela,sans-serif;color:{C['azafran']}}}.stats span{{font-size:9pt}}
.crema{{background:{C['crema']};padding:22mm 20mm}}
.etq{{color:{C['tomate']};font-weight:700;font-size:11pt}}
.crema h2{{font-size:26pt;color:{C['tinta']};margin:2mm 0 6mm;display:block}}.crema h2:before{{display:none}}
.idx{{list-style:none;padding:0;margin:0;columns:1}}
.idx li{{display:flex;align-items:center;gap:10px;padding:1.25mm 0;border-bottom:1px solid {C['borde']};font-size:11pt;margin:0}}
.idx .n{{font:400 13pt Dela,sans-serif;color:{C['tomate']};width:9mm}}
.idx .t{{flex:1}}.idx .t small{{display:block;color:{C['gris']};font-size:8.6pt}}
.idx .p{{font-weight:700;color:{C['tinta']};font-size:10pt}}
.ii{{width:30px;height:30px;border-radius:9px;background:#FFE0EB;display:grid;place-items:center;flex:none}}
.cols{{display:grid;grid-template-columns:1fr 1fr;gap:6mm;margin-top:6mm}}
.tarj{{background:#fff;border:1px solid {C['borde']};border-radius:14px;padding:5mm 6mm}}
.tarj b{{display:block;font:400 12pt Dela,sans-serif;margin-bottom:2mm}}
.tarj p{{font-size:9.8pt;margin:0}}
.colec{{display:grid;grid-template-columns:repeat(4,1fr);gap:3mm;margin-top:8mm}}
.colec div{{border-radius:12px;padding:4mm;background:#fff;border:1px solid {C['borde']};font-size:9pt}}
.colec div.on{{background:{C['tinta']};color:#fff;border-color:{C['tinta']}}}
.colec b{{display:block;font:400 18pt Dela,sans-serif;color:{C['tomate']}}}.colec div.on b{{color:{C['azafran']}}}
.colec small{{display:block;margin-top:2mm;font-weight:700;letter-spacing:.12em;text-transform:uppercase;font-size:7pt;color:{C['gris']}}}.colec div.on small{{color:{C['azafran']}}}
'''

portada = f'''<div class="pagina portada">
<img class="plato" src="{IMG}/hero-movil.jpg" alt="">
<div class="logo">{logo("-sobre-amarillo", 48)}</div>
<h1>Kit de IA para<br>Restaurantes</h1>
<p class="vol">Volumen {VOL}. Venda más, atienda mejor y controle sus costos.</p>
<div class="stats">{''.join(f'<div><b>{a}</b><span>{b}</span></div>' for a, b in stats)}</div>
</div>'''

presentacion = f'''<div class="pagina crema">
<div class="etq">Sobre este volumen</div>
<h2>Un manual de trabajo, no una lista de trucos</h2>
<p style="font-size:11.5pt;max-width:160mm">Este volumen reúne en un solo sistema lo que un restaurante necesita para empezar a trabajar con inteligencia artificial gratuita: cómo pedirle las cosas a la IA, cómo ganar más por cada plato, cómo atender por WhatsApp sin perder pedidos, cómo cuidar su reputación en Google y cómo ordenar la cocina, el equipo y los números.</p>
<div class="cols">
<div class="tarj"><b>Cómo está organizado</b><p>Cada módulo incluye una explicación breve, prompts listos para copiar, plantillas y una lista de verificación para comprobar que quedó implementado.</p></div>
<div class="tarj"><b>Qué necesita</b><p>Un asistente de IA gratuito (ChatGPT, Claude o Gemini), WhatsApp Business, una cuenta de Google y la hoja de cálculo que acompaña el kit.</p></div>
<div class="tarj"><b>Cuánto tiempo toma</b><p>Una hora al día durante cuatro semanas con el plan del Módulo 14. Después, una rutina de menos de dos horas por semana.</p></div>
<div class="tarj"><b>Incluye</b><p>Hoja de cálculo de costeo y rentabilidad con pestañas de ingeniería de menú, punto de equilibrio, inventario y ventas semanales.</p></div>
</div>
<div class="etq" style="margin-top:12mm">La colección</div>
<div class="colec">
<div class="on"><b>01</b>Bases: método, carta, atención, reputación, operación y números<small>Usted está aquí</small></div>
<div><b>02</b>Ventas y crecimiento digital<small>Próximamente</small></div>
<div><b>03</b>Operación inteligente y control financiero<small>Próximamente</small></div>
<div><b>04</b>Escalar: sedes, marcas y franquicias<small>Próximamente</small></div>
</div>
<div class="nota" style="margin-top:10mm"><p><strong>Uso responsable.</strong> La IA puede equivocarse. Verifique siempre precios, cifras, alérgenos y normas antes de publicar o aplicar una respuesta.</p></div>
</div>'''

filas = "".join(
    f'<li><span class="ii">{icono(n, 17, C["tomate"])}</span><span class="n">{"" if n == "0" else int(n)}</span>'
    f'<span class="t">{t}<small>{s}</small></span><span class="p">{paginas.get(n, "")}</span></li>' for n, t, s in modulos)
indice = f'''<div class="pagina crema" style="padding-top:15mm"><div class="etq">Contenido</div><h2 style="margin-bottom:3mm">Índice</h2><ol class="idx">{filas}</ol></div>'''

(SALIDA / "frente.html").write_text(f'<!doctype html><html lang="es"><head><meta charset="utf-8"><style>{CSS_F}</style></head><body>{portada}{presentacion}{indice}</body></html>', encoding="utf-8")

# Portadas para Hotmart / Gumroad
def portada_img(w, h):
    horizontal = w > h
    datos = f'{n_prompts} prompts, {len(modulos)-1} módulos<br>y hoja de costeo en Excel'
    if horizontal:
        cont = f'''<img src="{IMG}/hero.jpg" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">
<div style="position:absolute;left:60px;top:54px">{logo("-sobre-amarillo", 62)}</div>
<div style="position:absolute;left:60px;top:200px;width:600px"><div style="font:400 53px/1.06 Dela,sans-serif">Kit de IA<br>para<br>Restaurantes</div>
<div style="font-weight:700;font-size:25px;line-height:1.35;margin-top:22px">{datos}</div></div>
<div style="position:absolute;left:60px;bottom:54px;background:{C['tomate']};color:#fff;font:400 24px Dela;padding:12px 22px;border-radius:14px">Volumen {VOL}</div>'''
    else:
        cont = f'''<img src="{IMG}/hero.jpg" style="position:absolute;right:-70px;bottom:-80px;height:530px;-webkit-mask-image:linear-gradient(#0000,#000 7%)">
<div style="position:absolute;left:36px;top:30px">{logo("-sobre-amarillo", 44)}</div>
<div style="position:absolute;left:36px;top:92px;font:400 45px/1.03 Dela,sans-serif">Kit de IA para<br>Restaurantes</div>
<div style="position:absolute;left:36px;bottom:34px;background:{C['tomate']};color:#fff;font:400 20px Dela;padding:10px 18px;border-radius:12px">Volumen {VOL}</div>'''
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>{FUENTES}*{{box-sizing:border-box}}body{{margin:0;font-family:Figtree,sans-serif}}</style></head>
<body><div style="position:relative;width:{w}px;height:{h}px;background:#FFC61F;color:{C['tinta']};overflow:hidden">{cont}</div></body></html>'''

(SALIDA / "portada-600.html").write_text(portada_img(600, 600), encoding="utf-8")
(SALIDA / "portada-1280.html").write_text(portada_img(1280, 720), encoding="utf-8")

render([{"tipo": "pdf", "html": S + "/frente.html", "out": S + "/frente.pdf"},
        {"tipo": "img", "html": S + "/portada-600.html", "out": S + "/portada-kit-restaurantes.png", "w": 600, "h": 600},
        {"tipo": "img", "html": S + "/portada-1280.html", "out": S + "/portada-kit-restaurantes-1280x720.png", "w": 1280, "h": 720}])

w = PdfWriter()
for f in ("frente.pdf", "cuerpo.pdf"):
    for pg in PdfReader(str(SALIDA / f)).pages:
        w.add_page(pg)
w.add_metadata({"/Title": f"Kit de IA para Restaurantes · Volumen {VOL}", "/Author": "Atajo IA"})
with open(SALIDA / "Kit-IA-Restaurantes.pdf", "wb") as fh:
    w.write(fh)
print(json.dumps({"prompts": n_prompts, "modulos": len(modulos), "paginas_cuerpo": total_body, "indice": paginas}, ensure_ascii=False))
