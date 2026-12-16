import argparse
import json
import os
import sys

from . import __version__, core
from .server import servir


def _imprimir_projeto(titulo, proj):
    p, e = proj["parametros"], proj["estimativa"]
    print(titulo)
    print(f"  {p['motivo_rotulo']} · {p['estilo_rotulo']} · "
          f"{p['tamanho_cm']:g} cm · {p['local_rotulo']} · "
          f"semente {p['semente']} · {proj['elementos']} elementos")
    print(f"  tempo estimado {e['tempo_total_min']} min "
          f"({e['faixa_min'][0]}–{e['faixa_min'][1]} min) · "
          f"{e['sessoes_sugeridas']} sessão(ões) de "
          f"~{e['min_por_sessao']} min")
    print(f"  área ~{e['area_aproximada_cm2']} cm² · cobertura de tinta "
          f"~{e['cobertura_tinta_pct']}%")
    for aviso in proj["avisos"]:
        print(f"  aviso: {aviso}")


def _escrever(caminho, conteudo):
    pasta = os.path.dirname(os.path.abspath(caminho))
    os.makedirs(pasta, exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as f:
        f.write(conteudo)
    print(f"escrito em {caminho}")


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="ara856",
        description="ARA 856 Tatuagem Design — flash SVG procedural, "
                    "stencil e estimativa, 100% local.")
    p.add_argument("--version", action="version",
                   version=f"ARA 856 Tatuagem Design {__version__}")
    sub = p.add_subparsers(dest="comando")
    sub.add_parser("demo", help="demonstração determinística offline")
    g = sub.add_parser("grafico", help="SVG do tempo estimado por estilo")
    g.add_argument("arquivo", nargs="?", default="assets/grafico.svg")
    s = sub.add_parser("serve", help="parede de flashes em 127.0.0.1:8560")
    s.add_argument("--porta", type=int, default=8560)
    pr = sub.add_parser("projetar", help="projeta um flash de um JSON")
    pr.add_argument("json", help="arquivo JSON (veja exemplo/flash.json)")
    pr.add_argument("--svg", help="grava o flash SVG neste caminho")
    pr.add_argument("--stencil", help="grava o stencil SVG neste caminho")
    pr.add_argument("--json", action="store_true", dest="saida_json",
                    help="imprime o projeto completo em JSON")
    sub.add_parser("cuidados", help="checklist pré/pós com a ressalva")
    args = p.parse_args(argv)
    try:
        if args.comando in (None, "demo"):
            d = core.demo()
            print(f"ARA 856 · Tatuagem Design — demo "
                  f"({d['data_referencia']}, dados fictícios)")
            _imprimir_projeto("Flash da parede:", d["projeto"])
            print("Mesma rosa, 12 cm, nos quatro estilos:")
            for gitem in d["galeria"]:
                print(f"  {gitem['rotulo']}: ~{gitem['tempo_total_min']} min")
            print(f"Checklist: {len(d['projeto']['checklist']['antes'])} "
                  f"itens antes · "
                  f"{len(d['projeto']['checklist']['depois'])} depois")
            print(f"Ressalva: {d['ressalva']}")
        elif args.comando == "grafico":
            _escrever(args.arquivo, core.grafico_svg())
        elif args.comando == "serve":
            servir(args.porta)
        elif args.comando == "projetar":
            with open(args.json, encoding="utf-8") as f:
                proj = core.projetar(json.load(f))
            if args.saida_json:
                print(json.dumps(proj, ensure_ascii=False, indent=2))
            else:
                _imprimir_projeto(f"Projeto de {args.json}:", proj)
            if args.svg:
                _escrever(args.svg, proj["svg"])
            if args.stencil:
                _escrever(args.stencil, proj["stencil_svg"])
        elif args.comando == "cuidados":
            c = core.checklist()
            print(f"Ressalva: {c['ressalva']}")
            for titulo, chave in (("Antes", "antes"), ("No dia", "no_dia"),
                                  ("Depois", "depois")):
                print(f"\n{titulo}:")
                for item in c[chave]:
                    print(f"  [ ] {item}")
    except (core.ErroTatuagem, OSError, json.JSONDecodeError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0
