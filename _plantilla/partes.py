# Piezas comunes del sitio Atajo IA (las usa construir.py)
import pathlib

U = "https://images.unsplash.com/photo-{}?auto=format&fit=crop&w={}&q=70"
def foto(i, w=1200): return U.format(i, w)

HOTMART = "https://pay.hotmart.com/R108737787C"
GUMROAD = "https://alejo82.gumroad.com/l/bpneej"
AFILIADOS = "https://affiliate.hotmart.com/affiliate-recruiting/view/7240K108737808"
PRECIO = "27"  # USD, debe coincidir con Hotmart y Gumroad
CONTACTO = "info@kunamedios.com"  # servicio a la medida (elegido por Alejo, 3-dic-2026)

LOGO = ('<svg viewBox="0 0 40 40" width="34" height="34" aria-hidden="true"><circle cx="20" cy="20" r="20" fill="#d9472b"/>'
        '<path d="M9 26h22" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/>'
        '<path d="M11 24a9 9 0 0 1 18 0" fill="#fff"/><circle cx="20" cy="13.2" r="1.8" fill="#fff"/>'
        '<path d="M29 9l1 2.4 2.4 1-2.4 1-1 2.4-1-2.4-2.4-1 2.4-1z" fill="#f2b134"/></svg>')

# Sello "Producto creado por KUNA Medios" (pedido por Alejo, 26-dic-2026; KUNA siempre con K).
# Usa solo el logo oficial para fondo oscuro (kunamedios.com/assets/img/logo-negativo.png), guardado como marca/kuna-medios.svg, .png o .webp. No recrearlo.
# Mientras el archivo no exista, el sello no se muestra.
_RAIZ = pathlib.Path(__file__).resolve().parent.parent
LOGO_KUNA = next((f"marca/kuna-medios.{e}" for e in ("svg", "png", "webp")
                  if (_RAIZ / f"marca/kuna-medios.{e}").exists()), None)

def sello(raiz):
    if not LOGO_KUNA:
        return ""
    return (f'<div class="wrap hecho-por"><span>Producto creado por KUNA Medios</span>'
            f'<a href="https://kunamedios.com"><img src="{raiz}{LOGO_KUNA}" alt="KUNA Medios" loading="lazy"></a></div>\n')

def head(titulo, desc, raiz, extra=""):
    return f'''<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{titulo}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#1c1714">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,600;0,9..144,700;1,9..144,600&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{raiz}style.css?v=5">
{extra}</head>
<body>
<header class="top"><div class="wrap">
<a class="logo" href="{raiz}index.html">{LOGO}Atajo IA</a>
<nav class="menu"><a href="{raiz}index.html#incluye">Qué incluye</a><a href="{raiz}index.html#guias">Guías gratis</a><a href="{raiz}index.html#coleccion">Colección</a><a href="{raiz}afiliados.html">Afiliados</a><a class="btn" href="{HOTMART}">Comprar el kit</a></nav>
</div></header>
'''

def pie(raiz):
    return f'''<footer><div class="wrap">
<div><a class="logo" href="{raiz}index.html" style="color:#fff">{LOGO}Atajo IA</a><p>Kits de inteligencia artificial para restaurantes y negocios de comida.</p></div>
<div><p><a href="{raiz}index.html#guias">Guías gratuitas</a><br><a href="{raiz}afiliados.html">Programa de afiliados</a><br><a href="{HOTMART}">Comprar el kit</a></p></div>
<div><p>© 2026 Atajo IA. Los pagos y la entrega son procesados por Hotmart y Gumroad.<br>Fotografías: <a href="https://unsplash.com/es/licencia">Unsplash</a> (licencia libre).</p></div>
</div>
{sello(raiz)}</footer>
</body>
</html>
'''

LIBRO = '<div class="libro" aria-hidden="true"><small>Atajo IA · Volumen 1</small><b>Kit de IA para Restaurantes</b><span>Volumen 1 · 109 prompts · 17 módulos</span></div>'

# Fotos elegidas (Unsplash, licencia libre)
F = {
 "hero": "1600565193348-f74bd3c7ccdf",      # chef con llamas en cocina
 "arepa": "1792426419167-2b4695af7d5a",
 "parrilla": "1786052599586-344b949de861",
 "plato_morado": "1539735776517-befcae86494d",
 "plato_vino": "1614597135278-3ba43add6ad3",
 "chef_sonrie": "1577219491135-ce391730fb2c",
 "carne": "1614597135007-b25cf837af2b",
 "mesa_compartir": "1717250180256-2cedbc62180d",
 "mesero_pedido": "1753351055117-f24d8baa682e",
 "mesero_pago": "1753351057259-c3c6fdd5fcf3",
 "atencion_mesa": "1777680174389-e98bc55d8265",
 "chef_decora": "1775497950071-965cf9e20b2f",
 "cocina_equipo": "1674671550197-66e7d9fa1348",
 "salon_calido": "1771574205963-0c1d84ac7354",
 "linternas": "1723401502523-47a7c0ac744f",
 "chef_humo": "1761095596591-a56b0296c190",
}
