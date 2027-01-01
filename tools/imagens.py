"""Imagens de compartilhamento (1200x630) e ícones, com o logo do perfil e a fonte do título."""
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

# ícones: o logo do perfil
for nome, lado in (("icon-512.png", 512), ("icon-192.png", 192), ("apple-touch-icon.png", 180)):
    logo.resize((lado, lado), Image.LANCZOS).save(RAIZ / nome, optimize=True)
redondo(logo, 48).save(RAIZ / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
# favicon em vetor: o mesmo desenho, com o canto arredondado
vetor = (RAIZ / "assets/logos/brasileaustralia.svg").read_text(encoding="utf-8")
(RAIZ / "favicon.svg").write_text(vetor.replace('height="1000" fill', 'height="1000" rx="220" fill', 1), encoding="utf-8")
print("imagens prontas")
