"""Núcleo do ARA 856 Tatuagem Design.

Gera flash SVG procedural e determinístico (mesma semente = mesmo desenho,
byte a byte) em quatro estilos, a versão stencil (só contorno, com régua
em cm), estimativa de tempo/sessões por tamanho e local do corpo e um
checklist de cuidados. Tudo local, só biblioteca padrão, sem rede.

Ressalva: isto é uma ferramenta de desenho e planejamento. Não substitui
um tatuador profissional habilitado nem orientação de saúde; higiene,
alergias, tipo de pele e cicatrização devem ser conversados com o
profissional (e com um profissional de saúde quando houver dúvida).
"""
import hashlib
import math
import random
from xml.sax.saxutils import escape

RESSALVA = (
    "Ferramenta de desenho e planejamento: não substitui um tatuador "
    "profissional habilitado nem orientação de saúde. Converse sobre "
    "higiene do estúdio, materiais descartáveis, alergias, tipo de pele, "
    "medicamentos e cicatrização com o profissional antes de tatuar; "
    "em caso de dúvida de saúde, procure um profissional de saúde.")

ESTILOS = {
    "tradicional": {
        "rotulo": "Tradicional", "traco": 5.0, "cobertura": 0.62,
        "min_por_cm2": 2.2,
        "paleta": {"primario": "#b23a2e", "secundario": "#d98e32",
                   "acento": "#2e6b4f", "folha": "#3f7d4e",
                   "tinta": "#1d1a16", "papel": "#f3e9d2"},
        "nota": "contorno grosso, cores chapadas, leitura de longe"},
    "fineline": {
        "rotulo": "Fineline", "traco": 1.3, "cobertura": 0.28,
        "min_por_cm2": 3.4,
        "paleta": {"primario": "none", "secundario": "none",
                   "acento": "none", "folha": "none",
                   "tinta": "#26221d", "papel": "#f7f2e7"},
        "nota": "linha fina, quase sem preenchimento; detalhe pede tamanho"},
    "blackwork": {
        "rotulo": "Blackwork", "traco": 3.2, "cobertura": 0.78,
        "min_por_cm2": 2.8,
        "paleta": {"primario": "#171512", "secundario": "#3a352e",
                   "acento": "#171512", "folha": "#26221d",
                   "tinta": "#100e0c", "papel": "#efe7d6"},
        "nota": "preto sólido e hachura; contraste alto"},
    "aquarela": {
        "rotulo": "Aquarela (simulada)", "traco": 1.8, "cobertura": 0.55,
        "min_por_cm2": 2.6,
        "paleta": {"primario": "#c65b4e", "secundario": "#e0a458",
                   "acento": "#4e7d8a", "folha": "#6d9a72",
                   "tinta": "#33302a", "papel": "#f8f3e8"},
        "nota": "manchas translúcidas simuladas por formas no SVG"},
}

MOTIVOS = {
    "rosa": {"rotulo": "Rosa", "complexidade": 1.15},
    "ancora": {"rotulo": "Âncora", "complexidade": 0.9},
    "lua": {"rotulo": "Lua e estrelas", "complexidade": 0.85},
    "borboleta": {"rotulo": "Borboleta", "complexidade": 1.05},
    "cobra": {"rotulo": "Cobra", "complexidade": 1.2},
    "olho": {"rotulo": "Olho", "complexidade": 1.0},
}

# fator: dificuldade relativa de execução (curvatura/movimento), apenas
# para estimativa de tempo; sensibilidade varia muito de pessoa p/ pessoa.
LOCAIS = {
    "antebraco": {"rotulo": "Antebraço", "fator": 1.0, "max_cm": 22,
                  "nota": "superfície relativamente plana"},
    "ombro": {"rotulo": "Ombro", "fator": 1.1, "max_cm": 20,
              "nota": "curvatura pede desenho que acompanhe o braço"},
    "costas": {"rotulo": "Costas", "fator": 1.05, "max_cm": 40,
               "nota": "área ampla; peças grandes viram várias sessões"},
    "peito": {"rotulo": "Peito", "fator": 1.15, "max_cm": 28,
              "nota": "simetria com o centro do corpo importa"},
    "coxa": {"rotulo": "Coxa", "fator": 1.0, "max_cm": 30,
             "nota": "área ampla e plana"},
    "panturrilha": {"rotulo": "Panturrilha", "fator": 1.1, "max_cm": 24,
                    "nota": "curvatura vertical do músculo"},
    "pulso": {"rotulo": "Pulso", "fator": 1.25, "max_cm": 8,
              "nota": "área pequena; detalhe fino some se apertar"},
    "costela": {"rotulo": "Costela", "fator": 1.3, "max_cm": 26,
                "nota": "respiração e curvatura; sensibilidade costuma "
                        "ser relatada como alta, mas varia"},
    "tornozelo": {"rotulo": "Tornozelo", "fator": 1.25, "max_cm": 10,
                  "nota": "osso e movimento do pé limitam o tamanho"},
}

DATA_DEMO = "2026-12-15"


class ErroTatuagem(ValueError):
    pass


def _num(v, nome, minimo, maximo):
    try:
        v = float(v)
    except (TypeError, ValueError):
        raise ErroTatuagem(f"{nome} deve ser um número")
    if not minimo <= v <= maximo:
        raise ErroTatuagem(f"{nome} deve ficar entre {minimo} e {maximo}")
    return v


def normalizar(dados):
    if not isinstance(dados, dict):
        raise ErroTatuagem("entrada deve ser um objeto JSON")
    estilo = str(dados.get("estilo", "tradicional")).lower()
    motivo = str(dados.get("motivo", "rosa")).lower()
    local = str(dados.get("local", "antebraco")).lower()
    if estilo not in ESTILOS:
        raise ErroTatuagem(f"estilo desconhecido: {estilo!r} "
                           f"(use {', '.join(ESTILOS)})")
    if motivo not in MOTIVOS:
        raise ErroTatuagem(f"motivo desconhecido: {motivo!r} "
                           f"(use {', '.join(MOTIVOS)})")
    if local not in LOCAIS:
        raise ErroTatuagem(f"local desconhecido: {local!r} "
                           f"(use {', '.join(LOCAIS)})")
    try:
        semente = int(dados.get("semente", 13))
    except (TypeError, ValueError):
        raise ErroTatuagem("semente deve ser um inteiro")
    return {
        "estilo": estilo, "motivo": motivo, "local": local,
        "semente": semente,
        "tamanho_cm": _num(dados.get("tamanho_cm", 12), "tamanho_cm", 2, 45),
    }


# ---------- desenho procedural (lista de elementos SVG) ----------

def _el(tipo, fill="none", stroke=None, sw=None, opacity=None, dash=None,
        transform=None, **attrs):
    e = {"tipo": tipo, "fill": fill, "attrs": attrs}
    if stroke:
        e["stroke"] = stroke
    if sw:
        e["sw"] = sw
    if opacity is not None:
        e["opacity"] = opacity
    if dash:
        e["dash"] = dash
    if transform:
        e["transform"] = transform
    return e


def _estrela(cx, cy, r, fill, tinta, sw):
    pts = []
    for i in range(8):
        ang = math.pi / 4 * i - math.pi / 2
        raio = r if i % 2 == 0 else r * 0.32
        pts.append(f"{cx + raio * math.cos(ang):.1f},"
                   f"{cy + raio * math.sin(ang):.1f}")
    return _el("polygon", fill=fill, stroke=tinta, sw=sw,
               points=" ".join(pts))


def _motivo_rosa(p, tinta, sw, rng):
    els = []
    for i in range(8):  # pétalas externas
        els.append(_el("ellipse", fill=p["primario"], stroke=tinta, sw=sw,
                       cx=200, cy=118, rx=40, ry=64,
                       transform=f"rotate({i * 45 + rng.uniform(-4, 4):.1f} 200 182)"))
    for i in range(5):  # pétalas internas
        els.append(_el("ellipse", fill=p["secundario"], stroke=tinta, sw=sw,
                       cx=200, cy=140, rx=27, ry=44,
                       transform=f"rotate({i * 72 + 20:.1f} 200 182)"))
    els.append(_el("circle", fill=p["primario"], stroke=tinta, sw=sw,
                   cx=200, cy=182, r=30))
    els.append(_el("path", stroke=tinta, sw=sw,
                   d="M186,182 a14,14 0 1,1 28,0 a8,8 0 1,0 -16,0"))
    for lado in (-1, 1):  # folhas
        els.append(_el("ellipse", fill=p["folha"], stroke=tinta, sw=sw,
                       cx=200 + lado * 72, cy=282, rx=52, ry=20,
                       transform=f"rotate({lado * -28} {200 + lado * 72} 282)"))
        els.append(_el("path", stroke=tinta, sw=max(1.0, sw * 0.55),
                       d=f"M{200 + lado * 28},292 Q{200 + lado * 72},272 "
                         f"{200 + lado * 118},262"))
    els.append(_el("path", stroke=p["folha"] if p["folha"] != "none" else tinta,
                   sw=sw * 1.5, d="M200,212 C192,262 208,306 198,352"))
    els.append(_el("polygon", fill=p["folha"], stroke=tinta, sw=sw * 0.7,
                   points="202,286 226,276 206,302"))
    return els


def _motivo_ancora(p, tinta, sw, rng):
    els = [
        _el("circle", stroke=tinta, sw=sw * 1.4, cx=200, cy=84, r=30),
        _el("path", stroke=tinta, sw=sw * 2.0, d="M200,114 L200,316"),
        _el("path", stroke=tinta, sw=sw * 1.6, d="M128,158 L272,158"),
        _el("circle", fill=p["secundario"], stroke=tinta, sw=sw,
            cx=128, cy=158, r=13),
        _el("circle", fill=p["secundario"], stroke=tinta, sw=sw,
            cx=272, cy=158, r=13),
        _el("path", stroke=tinta, sw=sw * 2.0,
             d="M96,238 C104,316 152,344 200,344 C248,344 296,316 304,238"),
        _el("polygon", fill=p["primario"], stroke=tinta, sw=sw,
               points="96,206 72,258 122,252"),
        _el("polygon", fill=p["primario"], stroke=tinta, sw=sw,
               points="304,206 328,258 278,252"),
        _el("path", stroke=p["acento"] if p["acento"] != "none" else tinta,
            sw=sw, dash="7 6",
            d="M200,84 C262,120 150,176 214,224 C262,260 206,300 200,330"),
    ]
    for i in range(3):
        els.append(_estrela(112 + i * 88, 70 + (i % 2) * 22, 13,
                            p["secundario"], tinta, sw * 0.7))
    return els


def _motivo_lua(p, tinta, sw, rng):
    els = [
        _el("path", fill=p["secundario"], stroke=tinta, sw=sw,
            d="M258,66 A142,142 0 1,0 258,334 A112,112 0 1,1 258,66 Z"),
        _el("path", stroke=tinta, sw=sw * 0.8,
            d="M150,186 q16,12 34,0"),  # olho fechado
        _el("circle", fill=tinta, cx=158, cy=238, r=5),
        _el("path", stroke=tinta, sw=sw * 0.8, d="M138,268 q20,14 42,4"),
    ]
    for _ in range(7):
        x, y = rng.uniform(238, 348), rng.uniform(62, 338)
        els.append(_estrela(x, y, rng.uniform(9, 18), p["primario"],
                            tinta, sw * 0.7))
    for _ in range(16):
        els.append(_el("circle", fill=tinta, cx=round(rng.uniform(226, 356), 1),
                       cy=round(rng.uniform(50, 350), 1), r=2.4))
    return els


def _motivo_borboleta(p, tinta, sw, rng):
    els = []
    for lado in (-1, 1):
        els.append(_el("ellipse", fill=p["primario"], stroke=tinta, sw=sw,
                       cx=200 + lado * 82, cy=148, rx=84, ry=54,
                       transform=f"rotate({lado * -24} {200 + lado * 82} 148)"))
        els.append(_el("ellipse", fill=p["acento"], stroke=tinta, sw=sw,
                       cx=200 + lado * 70, cy=262, rx=66, ry=46,
                       transform=f"rotate({lado * 30} {200 + lado * 70} 262)"))
        for dx, dy, r in ((96, 128, 17), (58, 168, 11), (76, 262, 13)):
            els.append(_el("circle", fill=p["secundario"], stroke=tinta,
                           sw=sw * 0.7, cx=200 + lado * dx, cy=dy, r=r))
        els.append(_el("path", stroke=tinta, sw=sw * 0.8,
                       d=f"M200,104 C{200 + lado * 34},66 "
                         f"{200 + lado * 66},54 {200 + lado * 88},44"))
        els.append(_el("circle", fill=tinta, cx=200 + lado * 90, cy=43, r=6))
    els.append(_el("ellipse", fill=p["secundario"], stroke=tinta, sw=sw,
                   cx=200, cy=208, rx=17, ry=92))
    els.append(_el("circle", fill=tinta, cx=200, cy=104, r=16))
    for y in (160, 200, 240):
        els.append(_el("path", stroke=tinta, sw=sw * 0.7,
                       d=f"M186,{y} Q200,{y + 10} 214,{y}"))
    return els


def _motivo_cobra(p, tinta, sw, rng):
    pts = []
    for i in range(41):
        t = i / 40
        x = 200 + 92 * math.sin(t * math.pi * 2.6)
        y = 66 + t * 268
        pts.append((x, y))
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    els = [_el("path", stroke=p["acento"] if p["acento"] != "none" else tinta,
               sw=sw * 7, d=d),
           _el("path", stroke=tinta, sw=sw, dash="2 14", d=d)]
    for x, y in pts[4::6]:  # escamas
        els.append(_el("path", stroke=tinta, sw=sw * 0.7,
                       d=f"M{x - 15:.1f},{y:.1f} q15,12 30,0"))
    hx, hy = pts[0]
    els.append(_el("ellipse", fill=p["primario"], stroke=tinta, sw=sw,
                   cx=hx, cy=hy - 12, rx=30, ry=22))
    els.append(_el("circle", fill=tinta, cx=hx - 10, cy=hy - 18, r=4.5))
    els.append(_el("circle", fill=tinta, cx=hx + 10, cy=hy - 18, r=4.5))
    els.append(_el("path", stroke="#b23a2e" if p["primario"] != "none" else tinta,
                   sw=sw * 0.8,
                   d=f"M{hx:.1f},{hy - 32} l0,-18 M{hx:.1f},{hy - 50} "
                     f"l-11,-12 M{hx:.1f},{hy - 50} l11,-12"))
    for i in range(4):
        els.append(_estrela(66 + (i % 2) * 268, 110 + i * 66, 12,
                            p["secundario"], tinta, sw * 0.7))
    return els


def _motivo_olho(p, tinta, sw, rng):
    els = [
        _el("path", fill=p["papel"] if p["primario"] != "none" else "none",
            stroke=tinta, sw=sw,
            d="M52,200 Q200,74 348,200 Q200,326 52,200 Z"),
        _el("circle", fill=p["acento"], stroke=tinta, sw=sw,
            cx=200, cy=200, r=62),
        _el("circle", fill=tinta, cx=200, cy=200, r=28),
        _el("circle", fill="#ffffff", cx=186, cy=184, r=9),
    ]
    for i in range(9):  # cílios / raios
        ang = math.radians(200 + i * 17.5)
        x1, y1 = 200 + 150 * math.cos(ang), 200 + 108 * math.sin(ang)
        x2, y2 = 200 + 178 * math.cos(ang), 200 + 132 * math.sin(ang)
        els.append(_el("path", stroke=tinta, sw=sw * 0.9,
                       d=f"M{x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f}"))
    for _ in range(10):
        els.append(_el("circle", fill=tinta,
                       cx=round(rng.uniform(70, 330), 1),
                       cy=round(rng.choice([rng.uniform(52, 96),
                                            rng.uniform(308, 352)]), 1), r=2.6))
    return els


_MOTIVOS_FN = {"rosa": _motivo_rosa, "ancora": _motivo_ancora,
               "lua": _motivo_lua, "borboleta": _motivo_borboleta,
               "cobra": _motivo_cobra, "olho": _motivo_olho}


def elementos(estilo, motivo, semente):
    """Elementos do desenho; determinístico por (estilo, motivo, semente)."""
    info = ESTILOS[estilo]
    p, tinta, sw = info["paleta"], info["paleta"]["tinta"], info["traco"]
    chave = f"{estilo}|{motivo}|{semente}".encode()
    rng = random.Random(int(hashlib.sha256(chave).hexdigest()[:12], 16))
    els = []
    if estilo == "aquarela":  # manchas translúcidas atrás do motivo
        for cor in ("#c65b4e", "#e0a458", "#4e7d8a", "#6d9a72", "#c98aa6"):
            for _ in range(3):
                els.append(_el("circle", fill=cor, opacity=0.30,
                               cx=round(rng.uniform(90, 310), 1),
                               cy=round(rng.uniform(80, 320), 1),
                               r=round(rng.uniform(26, 62), 1),
                               **{"class": "mancha"}))
    if estilo == "tradicional":  # raios de fundo do flash clássico
        for i in range(12):
            ang = math.radians(i * 30)
            els.append(_el("path", stroke=p["secundario"], sw=3,
                           d=f"M{200 + 148 * math.cos(ang):.1f},"
                             f"{200 + 148 * math.sin(ang):.1f} "
                             f"L{200 + 176 * math.cos(ang):.1f},"
                             f"{200 + 176 * math.sin(ang):.1f}"))
    els += _MOTIVOS_FN[motivo](p, tinta, sw, rng)
    if estilo == "fineline":  # halo pontilhado e microdetalhe
        els.append(_el("circle", stroke=tinta, sw=1.0, dash="1 7",
                       cx=200, cy=200, r=178))
        for i in range(24):
            ang = math.radians(i * 15)
            els.append(_el("circle", fill=tinta,
                           cx=round(200 + 164 * math.cos(ang), 1),
                           cy=round(200 + 164 * math.sin(ang), 1), r=1.8))
    if estilo == "blackwork":  # hachura na base
        for i in range(9):
            x = 96 + i * 26
            els.append(_el("path", stroke=tinta, sw=2.2,
                           d=f"M{x},352 L{x + 18},318"))
    return els


def _render_el(e, stencil=False):
    attrs = dict(e["attrs"])
    if stencil:
        fill, stroke, sw, opacity = "none", "#141210", 1.6, None
        dash = "5 4" if attrs.pop("class", None) == "mancha" else e.get("dash")
        if e["tipo"] == "path" and e.get("sw", 0) > 6:
            sw = 6  # corpo da cobra vira contorno grosso no stencil
    else:
        fill, stroke, sw = e["fill"], e.get("stroke"), e.get("sw")
        opacity, dash = e.get("opacity"), e.get("dash")
        attrs.pop("class", None)
    partes = [f'fill="{fill}"']
    if stroke:
        partes.append(f'stroke="{stroke}" stroke-width="{sw:g}" '
                      f'stroke-linecap="round" stroke-linejoin="round"')
    if opacity is not None:
        partes.append(f'opacity="{opacity}"')
    if dash:
        partes.append(f'stroke-dasharray="{dash}"')
    if e.get("transform"):
        partes.append(f'transform="{e["transform"]}"')
    for k, v in attrs.items():
        partes.append(f'{k}="{v}"')
    return f'  <{e["tipo"]} ' + " ".join(partes) + "/>"


def flash_svg(par, stencil=False):
    """SVG 400x440 do flash (ou do stencil, só contorno + régua em cm)."""
    info = ESTILOS[par["estilo"]]
    papel = "#fdfcf8" if stencil else info["paleta"]["papel"]
    titulo = (f"{'Stencil' if stencil else 'Flash'} — "
              f"{MOTIVOS[par['motivo']]['rotulo']} · {info['rotulo']} · "
              f"{par['tamanho_cm']:g} cm · {LOCAIS[par['local']]['rotulo']}")
    linhas = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 440" '
        'role="img">',
        f"  <title>{escape(titulo)}</title>",
        f'  <rect x="0" y="0" width="400" height="440" fill="{papel}"/>',
        '  <rect x="10" y="10" width="380" height="380" fill="none" '
        'stroke="#8a7a5c" stroke-width="1.5"/>',
    ]
    linhas += [_render_el(e, stencil)
               for e in elementos(par["estilo"], par["motivo"],
                                  par["semente"])]
    if stencil:  # marcas de registro + régua proporcional ao tamanho
        for x, y in ((24, 24), (376, 24), (24, 376), (376, 376)):
            linhas.append(f'  <path d="M{x - 8},{y} L{x + 8},{y} '
                          f'M{x},{y - 8} L{x},{y + 8}" stroke="#141210" '
                          f'stroke-width="1.2"/>')
        largura, x0, y = 320, 40, 412
        linhas.append(f'  <path d="M{x0},{y} L{x0 + largura},{y}" '
                      f'stroke="#141210" stroke-width="1.4"/>')
        passos = max(1, round(par["tamanho_cm"]))
        for i in range(passos + 1):
            x = x0 + largura * i / passos
            linhas.append(f'  <path d="M{x:.1f},{y} L{x:.1f},{y - 8}" '
                          f'stroke="#141210" stroke-width="1.2"/>')
        linhas.append(f'  <text x="200" y="434" text-anchor="middle" '
                      f'font-family="monospace" font-size="13" '
                      f'fill="#141210">0 — {par["tamanho_cm"]:g} cm '
                      f'(imprimir em 100%)</text>')
    else:
        linhas.append(f'  <text x="200" y="420" text-anchor="middle" '
                      f'font-family="Georgia,serif" font-size="17" '
                      f'fill="#33302a">{escape(titulo)}</text>')
    linhas.append("</svg>")
    return "\n".join(linhas) + "\n"


# ---------- estimativa, avisos e checklist ----------

def estimativa(par):
    est, loc = ESTILOS[par["estilo"]], LOCAIS[par["local"]]
    area = par["tamanho_cm"] ** 2 * 0.72
    area_tinta = area * est["cobertura"]
    minutos = (25 + area_tinta * est["min_por_cm2"] * loc["fator"]
               * MOTIVOS[par["motivo"]]["complexidade"])
    sessoes = max(1, math.ceil(minutos / 180))
    return {
        "area_aproximada_cm2": round(area, 1),
        "cobertura_tinta_pct": round(est["cobertura"] * 100),
        "tempo_total_min": round(minutos),
        "tempo_total_h": round(minutos / 60, 1),
        "faixa_min": [round(minutos * 0.8), round(minutos * 1.25)],
        "sessoes_sugeridas": sessoes,
        "min_por_sessao": round(minutos / sessoes),
        "nota": "estimativa de planejamento (±20–25%); o tempo real "
                "depende do profissional, da pele e do desenho final. "
                "Sem estimativa de preço: varia por estúdio e cidade.",
    }


def avisos(par):
    loc, lista = LOCAIS[par["local"]], []
    if par["tamanho_cm"] > loc["max_cm"]:
        lista.append(f"{par['tamanho_cm']:g} cm passa da referência de "
                     f"{loc['max_cm']} cm para {loc['rotulo'].lower()} — "
                     "confira a anatomia com o profissional.")
    if par["estilo"] == "fineline" and par["tamanho_cm"] < 6:
        lista.append("fineline muito pequeno tende a perder detalhe com o "
                     "tempo; considere simplificar ou aumentar.")
    if par["estilo"] == "aquarela":
        lista.append("aquarela aqui é simulação por formas; pigmento e "
                     "envelhecimento da cor são conversa com o tatuador.")
    lista.append(loc["nota"].capitalize() + ".")
    return lista


def checklist():
    return {
        "ressalva": RESSALVA,
        "antes": [
            "Escolher profissional habilitado: ver portfólio cicatrizado, "
            "não só foto do dia.",
            "Visitar o estúdio e observar higiene: materiais descartáveis "
            "abertos na sua frente, superfícies protegidas.",
            "Conversar sobre alergias, tipo de pele, medicamentos e "
            "condições de saúde; dúvida de saúde vai para profissional "
            "de saúde, não para o estúdio.",
            "Confirmar idade mínima e documentos exigidos na sua cidade.",
            "Não tatuar sobre pele lesionada, irritada ou queimada de sol "
            "— remarque e converse com o profissional.",
            "Seguir as orientações do estúdio para a véspera (sono, "
            "alimentação, hidratação) e levar o stencil impresso.",
        ],
        "no_dia": [
            "Conferir o stencil no espelho, em pé e em movimento, antes "
            "de começar.",
            "Confirmar tamanho final em cm com régua sobre a pele.",
            "Pedir pausas quando precisar; avisar se passar mal.",
        ],
        "depois": [
            "Seguir as instruções escritas do estúdio à risca — elas "
            "valem mais que qualquer lista genérica, inclusive esta.",
            "Lavar as mãos antes de tocar na tatuagem; não coçar nem "
            "arrancar casquinhas.",
            "Evitar sol direto, piscina e mar pelo prazo que o "
            "profissional indicar.",
            "Sinais de alerta (vermelhidão crescente, dor aumentando, "
            "inchaço, pus ou febre): procurar atendimento de saúde sem "
            "esperar e avisar o estúdio.",
        ],
    }


def projetar(dados):
    par = normalizar(dados)
    els = elementos(par["estilo"], par["motivo"], par["semente"])
    return {
        "parametros": {**par,
                       "estilo_rotulo": ESTILOS[par["estilo"]]["rotulo"],
                       "motivo_rotulo": MOTIVOS[par["motivo"]]["rotulo"],
                       "local_rotulo": LOCAIS[par["local"]]["rotulo"],
                       "nota_estilo": ESTILOS[par["estilo"]]["nota"]},
        "elementos": len(els),
        "estimativa": estimativa(par),
        "avisos": avisos(par),
        "checklist": checklist(),
        "svg": flash_svg(par),
        "stencil_svg": flash_svg(par, stencil=True),
        "ressalva": RESSALVA,
    }


def demo():
    base = {"motivo": "rosa", "tamanho_cm": 12, "local": "antebraco",
            "semente": 13}
    projeto = projetar({**base, "estilo": "tradicional"})
    galeria = []
    for estilo in ESTILOS:
        par = normalizar({**base, "estilo": estilo})
        galeria.append({"estilo": estilo,
                        "rotulo": ESTILOS[estilo]["rotulo"],
                        "svg": flash_svg(par),
                        "tempo_total_min": estimativa(par)["tempo_total_min"]})
    return {"data_referencia": DATA_DEMO, "projeto": projeto,
            "galeria": galeria, "ressalva": RESSALVA}


def grafico_svg():
    """Tempo estimado por estilo (rosa, 12 cm, antebraço) — determinístico."""
    base = {"motivo": "rosa", "tamanho_cm": 12, "local": "antebraco",
            "semente": 13}
    dados = [(ESTILOS[e]["rotulo"],
              estimativa(normalizar({**base, "estilo": e}))["tempo_total_min"],
              ESTILOS[e]["paleta"]["primario"]
              if ESTILOS[e]["paleta"]["primario"] != "none" else "#8a7a5c")
             for e in ESTILOS]
    maximo = max(v for _, v, _ in dados)
    linhas = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 520" '
        'role="img">',
        "  <title>Tempo estimado por estilo — rosa 12 cm no antebraço</title>",
        '  <rect x="0" y="0" width="900" height="520" fill="#f3e9d2"/>',
        '  <rect x="18" y="18" width="864" height="484" fill="none" '
        'stroke="#8a7a5c" stroke-width="2"/>',
        '  <text x="450" y="66" text-anchor="middle" '
        'font-family="Georgia,serif" font-size="27" fill="#26221d">'
        "Tempo estimado por estilo</text>",
        '  <text x="450" y="94" text-anchor="middle" '
        'font-family="Georgia,serif" font-size="16" fill="#5c5344">'
        "rosa · 12 cm · antebraço · semente 13 (estimativa, não promessa)"
        "</text>",
    ]
    for i, (rotulo, minutos, cor) in enumerate(dados):
        y = 140 + i * 84
        largura = 520 * minutos / maximo
        linhas += [
            f'  <text x="56" y="{y + 30}" font-family="Georgia,serif" '
            f'font-size="19" fill="#26221d">{escape(rotulo)}</text>',
            f'  <rect x="300" y="{y}" width="{largura:.1f}" height="42" '
            f'fill="{cor}" stroke="#26221d" stroke-width="1.5"/>',
            f'  <text x="{312 + largura:.1f}" y="{y + 29}" '
            f'font-family="monospace" font-size="18" fill="#26221d">'
            f"{minutos} min</text>",
        ]
    linhas.append("</svg>")
    return "\n".join(linhas) + "\n"
