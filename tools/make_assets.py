#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif com PIL: a parede de tijolos do
estúdio com flashes emoldurados e a ficha; o GIF desenha a rosa pétala a
pétala e termina mostrando o stencil."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "src"))
from tatuagem import core  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

W, H = 1200, 760
TIJOLO, ARGAMASSA = (110, 74, 58), (70, 46, 34)
MADEIRA, MADEIRA_ESC = (58, 42, 28), (30, 21, 13)
PAPEL, TINTA, CREME, DOURADO = (243, 233, 210), (29, 26, 22), (232, 213, 168), (201, 168, 106)
VERMELHO, VERDE, AMBAR, AZUL = (178, 58, 46), (63, 125, 78), (217, 142, 50), (78, 125, 138)


def fonte(tamanho, negrito=False):
    caminho = ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
               if negrito else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    if os.path.exists(caminho):
        return ImageFont.truetype(caminho, tamanho)
    return ImageFont.load_default()


def parede(dr):
    dr.rectangle([0, 0, W, H], fill=TIJOLO)
    for y in range(0, H, 50):
        dr.line([0, y, W, y], fill=ARGAMASSA, width=4)
        desloc = 60 if (y // 50) % 2 else 0
        for x in range(desloc, W, 122):
            dr.line([x, y, x, y + 50], fill=ARGAMASSA, width=4)


def moldura(dr, caixa, rotulo):
    x0, y0, x1, y1 = caixa
    dr.ellipse([((x0 + x1) // 2 - 6, y0 - 16), ((x0 + x1) // 2 + 6, y0 - 4)],
               fill=(43, 43, 43))
    dr.rectangle([x0 + 8, y0 + 14, x1 + 8, y1 + 14], fill=(0, 0, 0))
    dr.rectangle(caixa, fill=MADEIRA, outline=MADEIRA_ESC, width=3)
    dr.rectangle([x0 + 12, y0 + 12, x1 - 12, y1 - 44], fill=PAPEL,
                 outline=(138, 122, 92), width=2)
    dr.text(((x0 + x1) // 2, y1 - 22), rotulo, font=fonte(19, True),
            fill=CREME, anchor="mm")
    return x0 + 12, y0 + 12, x1 - 12, y1 - 44


def rosa(dr, cx, cy, r, petalas=8, stencil=False):
    for i in range(petalas):
        ang = math.radians(i * 45)
        px, py = cx + r * 0.52 * math.cos(ang), cy + r * 0.52 * math.sin(ang)
        pr = r * 0.48
        dr.ellipse([px - pr, py - pr, px + pr, py + pr],
                   fill=None if stencil else VERMELHO, outline=TINTA, width=4)
    for i in range(5):
        ang = math.radians(i * 72 + 20)
        px, py = cx + r * 0.3 * math.cos(ang), cy + r * 0.3 * math.sin(ang)
        pr = r * 0.32
        dr.ellipse([px - pr, py - pr, px + pr, py + pr],
                   fill=None if stencil else AMBAR, outline=TINTA, width=3)
    dr.ellipse([cx - r * .3, cy - r * .3, cx + r * .3, cy + r * .3],
               fill=None if stencil else VERMELHO, outline=TINTA, width=4)
    dr.arc([cx - r * .16, cy - r * .16, cx + r * .16, cy + r * .16],
           0, 300, fill=TINTA, width=3)
    for lado in (-1, 1):
        lx, ly = cx + lado * r * 0.85, cy + r * 1.05
        dr.ellipse([lx - r * .5, ly - r * .2, lx + r * .5, ly + r * .2],
                   fill=None if stencil else VERDE, outline=TINTA, width=3)
    dr.line([cx, cy + r * .3, cx - 4, cy + r * 1.55], fill=VERDE, width=6)


def ancora(dr, cx, cy, r):
    dr.ellipse([cx - r * .3, cy - r * 1.25, cx + r * .3, cy - r * .65],
               outline=TINTA, width=7)
    dr.line([cx, cy - r * .65, cx, cy + r * 1.15], fill=TINTA, width=9)
    dr.line([cx - r * .8, cy - r * .25, cx + r * .8, cy - r * .25],
            fill=TINTA, width=8)
    dr.arc([cx - r * 1.05, cy - r * .1, cx + r * 1.05, cy + r * 1.5],
           15, 165, fill=TINTA, width=9)
    for lado in (-1, 1):
        dr.polygon([(cx + lado * r * 1.05, cy + r * .25),
                    (cx + lado * r * .72, cy + r * .72),
                    (cx + lado * r * 1.3, cy + r * .75)],
                   fill=VERMELHO, outline=TINTA)


def lua(dr, cx, cy, r):
    dr.ellipse([cx - r, cy - r * 1.2, cx + r, cy + r * 1.2],
               fill=AMBAR, outline=TINTA, width=4)
    dr.ellipse([cx - r * .25, cy - r * 1.2, cx + r * 1.35, cy + r * 1.2],
               fill=PAPEL)
    dr.arc([cx - r * .72, cy - r * .25, cx - r * .3, cy + r * .15],
           15, 165, fill=TINTA, width=4)
    for dx, dy, s in ((.75, -.8, 16), (1.0, -.1, 12), (.7, .65, 14)):
        x, y = cx + dx * r, cy + dy * r
        dr.polygon([(x, y - s), (x + s * .3, y - s * .3), (x + s, y),
                    (x + s * .3, y + s * .3), (x, y + s),
                    (x - s * .3, y + s * .3), (x - s, y),
                    (x - s * .3, y - s * .3)], fill=VERMELHO, outline=TINTA)


def borboleta(dr, cx, cy, r):
    for lado in (-1, 1):
        dr.ellipse([cx + lado * r * .15 - (r * .85 if lado < 0 else 0),
                    cy - r * .95,
                    cx + lado * r * .15 + (r * .85 if lado > 0 else 0),
                    cy - r * .05], fill=AZUL, outline=TINTA, width=4)
        dr.ellipse([cx + lado * r * .12 - (r * .7 if lado < 0 else 0),
                    cy + r * .1,
                    cx + lado * r * .12 + (r * .7 if lado > 0 else 0),
                    cy + r * .85], fill=VERDE, outline=TINTA, width=4)
        dr.ellipse([cx + lado * r * .62 - 13, cy - r * .62 - 13,
                    cx + lado * r * .62 + 13, cy - r * .62 + 13],
                   fill=AMBAR, outline=TINTA, width=3)
        dr.line([cx, cy - r * .8, cx + lado * r * .55, cy - r * 1.3],
                fill=TINTA, width=4)
    dr.ellipse([cx - 13, cy - r * .95, cx + 13, cy + r * .95],
               fill=AMBAR, outline=TINTA, width=4)


def ficha(dr, caixa, linhas):
    x0, y0, x1, y1 = caixa
    dr.rectangle([x0 + 8, y0 + 10, x1 + 8, y1 + 10], fill=(0, 0, 0))
    dr.rectangle(caixa, fill=(247, 239, 219), outline=(179, 162, 132), width=2)
    for x in (x0 + 26, x1 - 118):
        dr.rectangle([x, y0 - 12, x + 92, y0 + 14], fill=(232, 213, 168))
    y = y0 + 34
    for texto, tam, negrito, cor in linhas:
        dr.text((x0 + 24, y), texto, font=fonte(tam, negrito), fill=cor)
        y += tam + 16


def cena(petalas=8, stencil=False, rotulo_principal="Rosa · Tradicional"):
    im = Image.new("RGB", (W, H), TIJOLO)
    dr = ImageDraw.Draw(im)
    parede(dr)
    # placa
    dr.rectangle([372, 26, 828, 108], fill=(36, 29, 22), outline=DOURADO, width=4)
    dr.text((600, 58), "ESTÚDIO 856", font=fonte(36, True), fill=CREME,
            anchor="mm")
    dr.text((600, 92), "Tatuagem Design — parede de flashes",
            font=fonte(17), fill=(185, 168, 136), anchor="mm")
    # quadro principal + três flashes menores
    cx0, cy0, cx1, cy1 = moldura(dr, (56, 148, 520, 612), rotulo_principal)
    rosa(dr, (cx0 + cx1) // 2, cy0 + 185, 118, petalas, stencil)
    if stencil:
        dr.line([cx0 + 40, cy1 - 34, cx1 - 40, cy1 - 34], fill=TINTA, width=3)
        for i in range(13):
            x = cx0 + 40 + i * (cx1 - cx0 - 80) / 12
            dr.line([x, cy1 - 34, x, cy1 - 46], fill=TINTA, width=2)
        dr.text(((cx0 + cx1) // 2, cy1 - 14), "0 — 12 cm (imprimir em 100%)",
                font=fonte(16), fill=TINTA, anchor="mm")
    for caixa, desenho, rotulo in (
            ((556, 148, 790, 372), ancora, "Âncora"),
            ((816, 148, 1050, 372), lua, "Lua"),
            ((556, 404, 790, 628), borboleta, "Borboleta")):
        a, b, c, d = moldura(dr, caixa, rotulo)
        desenho(dr, (a + c) // 2, (b + d) // 2, 62)
    demo = core.demo()["projeto"]["estimativa"]
    ficha(dr, (816, 404, 1144, 700), [
        ("FICHA DO DESENHO", 22, True, (44, 38, 25)),
        ("motivo: rosa · 12 cm", 19, False, (44, 38, 25)),
        ("local: antebraço", 19, False, (44, 38, 25)),
        (f"tempo: ~{demo['tempo_total_min']} min", 19, True, (140, 43, 33)),
        (f"sessões: {demo['sessoes_sugeridas']}", 19, False, (44, 38, 25)),
        ("stencil: só contorno", 19, False, (44, 38, 25)),
        ("127.0.0.1:8560", 17, False, (107, 91, 62)),
    ])
    dr.text((56, H - 34), "profissional habilitado · higiene · alergias/pele",
            font=fonte(16), fill=CREME)
    return im


def main():
    pasta = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "..", "assets")
    os.makedirs(pasta, exist_ok=True)
    cena().save(os.path.join(pasta, "print.png"))
    quadros = [cena(petalas=n).resize((900, 570)) for n in (1, 3, 5, 7, 8, 8)]
    quadros += [cena(stencil=True,
                     rotulo_principal="Stencil · só contorno").resize((900, 570))] * 3
    quadros[0].save(os.path.join(pasta, "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=420, loop=0)
    print("assets/print.png e assets/demo.gif gerados")


if __name__ == "__main__":
    main()
