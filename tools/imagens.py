"""Imagens de compartilhamento (1200x630) e ícones, com o logo do perfil e a fonte do título."""
import base64
import io
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
FONTE = str(RAIZ / "assets/fonts/radlush-extrabold.otf")
CREME, OURO = "#f3efe0", "#ffc629"
logo = Image.open(RAIZ / "assets/logos/brasileaustralia.jpg").convert("RGB")


def fundo(w, h):
    cores = [(15, 77, 56), (11, 107, 92), (13, 74, 107), (20, 40, 92)]
    faixa = Image.new("RGB", (len(cores), 1))
    faixa.putdata(cores)
    return faixa.resize((w, h), Image.BILINEAR)


def redondo(img, lado):
    img = img.resize((lado, lado), Image.LANCZOS).convert("RGBA")
    mascara = Image.new("L", (lado * 4, lado * 4), 0)
    ImageDraw.Draw(mascara).rounded_rectangle([0, 0, lado * 4, lado * 4], lado * 4 * 0.22, fill=255)
    img.putalpha(mascara.resize((lado, lado), Image.LANCZOS))
    return img


for arquivo, partes, sub in (
    ("og-pt.png", ("BRASIL ", "e", " AUSTRÁLIA"), "DIRETÓRIO DE SITES E PROJETOS"),
    ("og-en.png", ("BRAZIL ", "and", " AUSTRALIA"), "A DIRECTORY OF SITES AND PROJECTS"),
):
    img = fundo(1200, 630)
    d = ImageDraw.Draw(img)
    marca = redondo(logo, 230)
    img.paste(marca, (485, 80), marca)
    tamanho = 104
    while True:
        f = ImageFont.truetype(FONTE, tamanho)
        larguras = [d.textlength(p, font=f) for p in partes]
        if sum(larguras) <= 1060:
            break
        tamanho -= 2
    x = (1200 - sum(larguras)) / 2
    for i, (parte, largura) in enumerate(zip(partes, larguras)):
        d.text((x, 430), parte, font=f, fill=OURO if i == 1 else CREME, anchor="ls")
        x += largura
    d.text((600, 515), sub, font=ImageFont.truetype(FONTE, 34), fill=CREME, anchor="ms")
    img.save(RAIZ / arquivo, optimize=True)

def bea(lado, canto=0.0):
    """Ícone "BeA": fonte do título sobre o degradê do fundo, com o "e" dourado."""
    g = lado * 4
    base = Image.new("RGB", (64, 64))
    cores = [(15, 77, 56), (11, 107, 92), (13, 74, 107), (20, 40, 92)]
    px = base.load()
    for y in range(64):
        for x in range(64):
            t = (x + y) / 126 * (len(cores) - 1)
            i = min(int(t), len(cores) - 2)
            px[x, y] = tuple(round(a + (b - a) * (t - i)) for a, b in zip(cores[i], cores[i + 1]))
    img = base.resize((g, g), Image.BICUBIC).convert("RGBA")
    d = ImageDraw.Draw(img)
    tamanho = g
    while True:
        f = ImageFont.truetype(FONTE, tamanho)
        if d.textlength("BeA", font=f) <= g * 0.86:
            break
        tamanho -= 4
    x = (g - d.textlength("BeA", font=f)) / 2
    _, topo, _, base_txt = d.textbbox((0, 0), "BA", font=f, anchor="ls")
    y = (g - (base_txt - topo)) / 2 - topo
    for letra, cor in (("B", CREME), ("e", OURO), ("A", CREME)):
        d.text((x, y), letra, font=f, fill=cor, anchor="ls")
        x += d.textlength(letra, font=f)
    if canto:
        mascara = Image.new("L", (g, g), 0)
        ImageDraw.Draw(mascara).rounded_rectangle([0, 0, g, g], g * canto, fill=255)
        img.putalpha(mascara)
    return img.resize((lado, lado), Image.LANCZOS)


for nome, lado in (("icon-512.png", 512), ("icon-192.png", 192), ("apple-touch-icon.png", 180)):
    bea(lado).convert("RGB").save(RAIZ / nome, optimize=True)
bea(48, 0.18).save(RAIZ / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
# o SVG leva a imagem dentro: assim o desenho não depende da fonte no computador de quem visita
buf = io.BytesIO()
bea(96, 0.18).save(buf, "PNG", optimize=True)
(RAIZ / "favicon.svg").write_text(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 96"><image width="96" height="96" href="data:image/png;base64,'
    + base64.b64encode(buf.getvalue()).decode() + '"/></svg>\n', encoding="utf-8")
print("imagens prontas")
