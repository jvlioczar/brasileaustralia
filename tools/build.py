"""Gera o que é de busca e a versão em inglês a partir de index.html.

Edite os cards em index.html (português) e rode: python tools/build.py
"""
import html as H
import json
import re
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SITE = "https://brasileaustralia.biblioverse.org/"
INSTAGRAM = "https://www.instagram.com/brasileaustralia/"
HOJE = date.today().isoformat()
# mostra aos sites listados que a visita veio daqui
MARCA = "?utm_source=brasileaustralia.biblioverse.org"

IDIOMAS = {
    "pt": {
        "url": SITE, "lang": "pt-BR", "locale": "pt_BR", "outro_locale": "en_AU",
        "titulo": "Brasil e Austrália: sites e guias para brasileiros",
        "descricao": "Brasil e Austrália em um só lugar: cultura brasileira e australiana, brasileiros na Austrália, negócios, eventos e guias de Brisbane.",
        "nome": "Brasil e Austrália",
        "sobre": "Diretório de sites e projetos sobre o Brasil, a Austrália e a vida de brasileiros na Austrália.",
        "lista": "Sites e projetos sobre o Brasil e a Austrália",
        "imagem": "og-pt.png",
        "alt": "Brasil e Austrália, diretório de sites e projetos",
    },
    "en": {
        "url": SITE + "en/", "lang": "en", "locale": "en_AU", "outro_locale": "pt_BR",
        "titulo": "Brazil and Australia: sites, guides and communities",
        "descricao": "Brazil and Australia in one place: Brazilian and Australian culture, Brazilians in Australia, businesses, events and Brisbane guides.",
        "nome": "Brazil and Australia",
        "sobre": "A directory of sites and projects about Brazil, Australia and Brazilian life in Australia.",
        "lista": "Sites and projects about Brazil and Australia",
        "imagem": "og-en.png",
        "alt": "Brazil and Australia, a directory of sites and projects",
    },
}

# nome em português -> (nome em inglês, descrição, link em inglês ou None para manter)
EN = {
    "Brasil e Austrália": ("Brazil and Australia", "Content about Brazil and Australia on Instagram, in Portuguese", None),
    "Cultura Brasileira": ("Brazilian Culture", "Geography, history, people and the way of life", "https://brazilianculture.biblioverse.org"),
    "Cultura Australiana": ("Australian Culture", "Geography, history, people and the way of life", "https://australianculture.biblioverse.org"),
    "Brasil vs Austrália": ("Brazil vs Australia", "The two countries compared as a football match", "https://brasilvsaustralia.biblioverse.org/en/"),
    "Brasileiros na Austrália": ("Brazilians in Australia", "Cities, creators, agencies and an arrival guide", "https://brasileirosnaaustralia.biblioverse.org/en/"),
    # no site em português este card se chama "Brazilians in Australia", que aqui já é o de cima
    "Brazilians in Australia": ("Brasileiros.com.au", "Brazilian community groups in 9 cities", None),
    "Austrália Para Todos": ("Austrália Para Todos", "A blog about Australia, in Portuguese", None),
    "Brisbanised": ("Brisbanised", "Encyclopedia and guide to Greater Brisbane", "https://brisbanised.com"),
    "Brissy Op Shops": ("Brissy Op Shops", "Brisbane's second-hand shops", None),
    "Brisbane Vegan Guide": ("Brisbane Vegan Guide", "Vegan restaurants, cafes and groups in Brisbane", "https://brisbaneveganguide.com"),
    "Canguaru": ("Canguaru", "Brazilian events, food and services", None),
    "Bentevi": ("Bentevi", "Brazilian businesses that speak Portuguese", None),
    "The Latin Directory": ("The Latin Directory", "Latin American businesses in Australia", None),
    "G'day, Julio!": ("G'day, Julio!", "Content by a Brazilian living in Brisbane, in Portuguese", None),
}

CARD = re.compile(r'<a class="card" target="_blank" rel="noopener" href="([^"]+)">(<img [^>]+>)<strong>([^<]+)</strong><small>([^<]+)</small></a>')


def esc(t):
    return H.escape(t, quote=True)


def cards(pagina):
    return [(H.unescape(n), H.unescape(d), H.unescape(u).replace(MARCA, "")) for u, _, n, d in CARD.findall(pagina)]


def marca(pagina):
    """Põe a origem no link de cada card (o Instagram não repassa essa informação a ninguém)."""
    def card(m):
        url = m.group(1)
        if "instagram.com" in url or MARCA in url:
            return m.group(0)
        return m.group(0).replace(f'href="{url}"', f'href="{url}{MARCA}"')

    return CARD.sub(card, pagina)


def cabecalho(c, lista):
    img = SITE + c["imagem"]
    dados = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "Organization", "@id": "https://biblioverse.org/#org", "name": "BiblioVerse",
             "url": "https://biblioverse.org"},
            {"@type": "WebSite", "@id": SITE + "#site", "url": SITE, "name": "Brasil e Austrália",
             "alternateName": ["Brazil and Australia", "Brasil & Austrália", "brasileaustralia"],
             "inLanguage": ["pt-BR", "en"], "publisher": {"@id": "https://biblioverse.org/#org"}},
            {"@type": "CollectionPage", "@id": c["url"] + "#pagina", "url": c["url"], "name": c["titulo"],
             "description": c["sobre"], "inLanguage": c["lang"], "isPartOf": {"@id": SITE + "#site"},
             "dateModified": HOJE, "primaryImageOfPage": img, "sameAs": INSTAGRAM,
             "about": [{"@type": "Country", "name": "Brazil", "sameAs": "https://www.wikidata.org/wiki/Q155"},
                       {"@type": "Country", "name": "Australia", "sameAs": "https://www.wikidata.org/wiki/Q408"}],
             "mainEntity": {"@id": c["url"] + "#lista"}},
            {"@type": "ItemList", "@id": c["url"] + "#lista", "name": c["lista"], "numberOfItems": len(lista),
             "itemListElement": [{"@type": "ListItem", "position": i, "name": n, "description": d, "url": u}
                                 for i, (n, d, u) in enumerate(lista, 1)]},
        ],
    }
    t, d, u = esc(c["titulo"]), esc(c["descricao"]), c["url"]
    return f"""<title>{t}</title>
<meta name="description" content="{d}">
<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">
<link rel="canonical" href="{u}">
<link rel="alternate" hreflang="pt-BR" href="{SITE}">
<link rel="alternate" hreflang="en" href="{SITE}en/">
<link rel="alternate" hreflang="x-default" href="{SITE}">
<link rel="icon" href="/favicon.ico?v=3" sizes="48x48">
<link rel="icon" href="/favicon.svg?v=3" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png?v=3">
<link rel="manifest" href="/site.webmanifest">
<meta name="theme-color" content="#0f4d38">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Brasil e Austrália">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{u}">
<meta property="og:locale" content="{c['locale']}">
<meta property="og:locale:alternate" content="{c['outro_locale']}">
<meta property="og:image" content="{img}">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(c['alt'])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{t}">
<meta name="twitter:description" content="{d}">
<meta name="twitter:image" content="{img}">
<meta name="twitter:image:alt" content="{esc(c['alt'])}">
<script type="application/ld+json">{json.dumps(dados, ensure_ascii=False).replace("<", "\\u003c")}</script>"""


def com_cabecalho(pagina, c):
    bloco = "<!-- seo:start -->\n" + cabecalho(c, cards(pagina)) + "\n<!-- seo:end -->"
    return re.sub(r"<!-- seo:start -->.*?<!-- seo:end -->", lambda _: bloco, pagina, flags=re.S)


def ingles(pagina):
    def troca(antes, depois):
        nonlocal pagina
        if antes not in pagina:
            raise SystemExit(f"não achei na página em português: {antes}")
        pagina = pagina.replace(antes, depois)

    nomes = sorted(n for n, _, _ in cards(pagina))
    if nomes != sorted(EN):
        raise SystemExit(f"os cards mudaram: atualize EN em tools/build.py ({set(nomes) ^ set(EN)})")

    def card(m):
        url, img, nome, _ = m.groups()
        novo, texto, link = EN[H.unescape(nome)]
        return (f'<a class="card" target="_blank" rel="noopener" href="{link or url}">{img}<strong>{H.escape(novo, quote=False)}</strong>'
                f"<small>{H.escape(texto, quote=False)}</small></a>")

    pagina = CARD.sub(card, pagina)
    troca('<html lang="pt-BR">', '<html lang="en">')
    troca("url(assets/", "url(../assets/")
    pagina = pagina.replace('src="assets/', 'src="../assets/')
    troca("<h1>Brasil <span>e</span> Austrália</h1>", "<h1>Brazil <span>and</span> Australia</h1>")
    troca("Diretório de sites e projetos</p>", "A directory of sites and projects</p>")
    troca('aria-label="Idioma"><a href="/" aria-current="page">PT</a><a href="/en/" lang="en" hreflang="en">EN</a>',
          'aria-label="Language"><a href="/" lang="pt-BR" hreflang="pt-BR">PT</a><a href="/en/" aria-current="page">EN</a>')
    troca("Um projeto da <a", "A project by <a")
    troca("Bentevi, Canguaru, The Latin Directory e Brazilians in Australia são projetos de outros autores.",
          "Bentevi, Canguaru, The Latin Directory and Brasileiros.com.au are projects by other authors.")
    return pagina


def grava(nome, texto):
    caminho = RAIZ / nome
    caminho.parent.mkdir(exist_ok=True)
    caminho.write_text(texto, encoding="utf-8", newline="\n")


pt = com_cabecalho(marca((RAIZ / "index.html").read_text(encoding="utf-8")), IDIOMAS["pt"])
grava("index.html", pt)
en = com_cabecalho(marca(ingles(pt)), IDIOMAS["en"])
grava("en/index.html", en)

alternativas = "".join(f'<xhtml:link rel="alternate" hreflang="{h}" href="{u}"/>'
                       for h, u in (("pt-BR", SITE), ("en", SITE + "en/"), ("x-default", SITE)))
grava("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n'
      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
      + "".join(f"  <url><loc>{c['url']}</loc><lastmod>{HOJE}</lastmod>{alternativas}</url>\n" for c in IDIOMAS.values())
      + "</urlset>\n")

robos = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User",
         "PerplexityBot", "Google-Extended", "Applebot-Extended"]
grava("robots.txt", "User-agent: *\nAllow: /\n\n" + "".join(f"User-agent: {r}\nAllow: /\n\n" for r in robos)
      + f"Sitemap: {SITE}sitemap.xml\n")

llms = ["# Brasil e Austrália / Brazil and Australia", "",
        "> " + IDIOMAS["pt"]["sobre"], "> " + IDIOMAS["en"]["sobre"], "",
        f"Um projeto da BiblioVerse. Instagram: {INSTAGRAM}",
        "Bentevi, Canguaru, The Latin Directory e Brazilians in Australia (brasileiros.com.au) são projetos de outros autores.", ""]
for titulo, pagina in (("Sites e projetos (português)", pt), ("Sites and projects (English)", en)):
    llms += [f"## {titulo}", ""] + [f"- [{n}]({u}): {d}" for n, d, u in cards(pagina)] + [""]
grava("llms.txt", "\n".join(llms))

grava("site.webmanifest", json.dumps({
    "name": "Brasil e Austrália", "short_name": "Brasil e Austrália", "lang": "pt-BR", "start_url": "/",
    "display": "browser", "background_color": "#0f4d38", "theme_color": "#0f4d38",
    "icons": [{"src": "/icon-192.png", "sizes": "192x192", "type": "image/png"},
              {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png"}],
}, ensure_ascii=False, indent=2) + "\n")

grava("404.html", '<!doctype html>\n<html lang="pt-BR"><head><meta charset="utf-8">'
      '<meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex">'
      "<title>Página não encontrada</title><style>body{margin:0;min-height:100vh;display:grid;place-content:center;"
      "text-align:center;background:#0f4d38;color:#f3efe0;font-family:system-ui,sans-serif}a{color:#ffc629}</style></head>"
      '<body><h1>Página não encontrada</h1><p><a href="/">Brasil e Austrália</a> · <a href="/en/">Brazil and Australia</a></p></body></html>\n')
grava("CNAME", SITE.split("//")[1].strip("/") + "\n")
grava(".nojekyll", "")

for c in IDIOMAS.values():
    print(c["lang"], "título", len(c["titulo"]), "descrição", len(c["descricao"]))
print(len(cards(pt)), "cards em pt,", len(cards(en)), "em en")
