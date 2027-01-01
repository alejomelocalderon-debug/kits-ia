# Piezas comunes del sitio Atajo IA (las usa construir.py)
import pathlib

HOTMART = "https://pay.hotmart.com/R108737787C"
GUMROAD = "https://alejo82.gumroad.com/l/bpneej"
AFILIADOS = "https://affiliate.hotmart.com/affiliate-recruiting/view/7240K108737808"
PRECIO = "27"  # USD, debe coincidir con Hotmart y Gumroad
CONTACTO = "info@kunamedios.com"  # servicio a la medida (elegido por Alejo, 3-dic-2026)
SITIO = "https://alejomelocalderon-debug.github.io/kits-ia/"
V = "6"  # subir cuando cambie style.css

# Escenas: img/<nombre>.webp (1600x1000) e img/<nombre>-s.webp (800x500).
# Cada una tiene su color de fondo: m maíz, r remolacha, c cilantro, b berenjena, s cielo.
ESCENAS = {
 "prompts": "m", "whatsapp": "c", "resenas": "r", "costos": "b", "burger": "b", "redes": "s", "enero": "s", "sal": "m",
 "equilibrio": "c", "menu": "m", "mitad": "m", "automatiza": "r", "local": "r", "cafe": "b", "gratis": "s",
 "treinta": "b", "navidad": "r", "cocina": "b", "equipo": "s", "medida": "m",
}

def logo(raiz, variante=""):
    return f'<img src="{raiz}marca/atajo-ia-logo{variante}.svg" alt="Atajo IA" width="532" height="100">'

# Sello "Producto creado por KUNA Medios" (pedido por Alejo, 26-dic-2026; KUNA siempre con K).
# Usa solo el logo oficial para fondo oscuro (kunamedios.com/assets/img/logo-negativo.png). No recrearlo.
_RAIZ = pathlib.Path(__file__).resolve().parent.parent
LOGO_KUNA = next((f"marca/kuna-medios.{e}" for e in ("svg", "png", "webp")
                  if (_RAIZ / f"marca/kuna-medios.{e}").exists()), None)

def sello(raiz):
    if not LOGO_KUNA:
        return ""
    return (f'<div class="wrap hecho-por"><span>Producto creado por KUNA Medios</span>'
            f'<a href="https://kunamedios.com"><img src="{raiz}{LOGO_KUNA}" alt="KUNA Medios" loading="lazy"></a></div>\n')

def head(titulo, desc, raiz, extra="", imagen="prompts", tono="m"):
    """tono: color de la primera franja de la página; el encabezado toma el mismo color."""
    variante = {"m": "-sobre-amarillo", "s": "-sobre-amarillo", "r": "-sobre-rosa", "c": "-sobre-rosa", "b": "-negativo"}[tono]
    return f'''<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{titulo}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{titulo}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{SITIO}img/{imagen}.webp">
<meta property="og:type" content="website">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#FFC21A">
<link rel="icon" href="{raiz}marca/atajo-ia-icono.svg" type="image/svg+xml">
<link rel="icon" href="{raiz}marca/favicon-64.png" sizes="64x64">
<link rel="apple-touch-icon" href="{raiz}marca/atajo-ia-icono-512.png">
<link rel="preload" href="{raiz}fonts/dela-gothic.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{raiz}style.css?v={V}">
{extra}</head>
<body>
<a class="saltar" href="#contenido">Ir al contenido</a>
<header class="top t-{tono}"><div class="wrap">
<a class="logo" href="{raiz}index.html">{logo(raiz, variante)}</a>
<nav class="menu" aria-label="Principal"><a href="{raiz}index.html#dentro">Qué incluye</a><a href="{raiz}index.html#guias">Guías gratis</a><a href="{raiz}index.html#coleccion">Colección</a><a href="{raiz}afiliados.html">Afiliados</a><a class="btn" href="{HOTMART}">Comprar el kit</a></nav>
</div></header>
<main id="contenido">
'''

def pie(raiz):
    return f'''</main>
<footer><div class="wrap">
<div><a class="logo" href="{raiz}index.html">{logo(raiz, "-negativo")}</a><p>Kits de inteligencia artificial para restaurantes y negocios de comida.</p></div>
<ul><li><a href="{raiz}index.html#guias">Guías gratuitas</a></li><li><a href="{raiz}guia-gratis.html">10 prompts gratis</a></li><li><a href="{raiz}afiliados.html">Programa de afiliados</a></li><li><a href="{HOTMART}">Comprar el kit</a></li></ul>
<p>© 2027 Atajo IA. Los pagos y la entrega son procesados por Hotmart y Gumroad.<br>Parte de las fotografías: <a href="https://unsplash.com/es/licencia">Unsplash</a> (licencia libre).</p>
</div>
{sello(raiz)}</footer>
</body>
</html>
'''
