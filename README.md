# ARA 856 · Tatuagem Design

![Demo do ARA 856: a rosa sendo desenhada na parede e o stencil](assets/demo.gif)

<img src="assets/logo.svg" alt="Logo do ARA 856: rosa tradicional emoldurada" width="120">

**Flash autoral na parede, stencil na mão — desenhe antes de decidir.**

Agente local e privado da família ARA (8xx Criação & Mídia): gera desenhos
de tatuagem (*flash*) em SVG de forma procedural e determinística, estima
tempo e sessões pelo tamanho e pelo local do corpo, produz o stencil só de
contorno com régua em cm e traz um checklist de cuidados. Roda só na sua
máquina, sem conta, sem nuvem e sem dependências — só a biblioteca padrão
do Python.

> **Ressalva de saúde:** isto é uma ferramenta de desenho e planejamento.
> Não substitui um tatuador profissional habilitado nem orientação de
> saúde. Converse sobre higiene do estúdio, materiais descartáveis,
> alergias, tipo de pele, medicamentos e cicatrização com o profissional
> antes de tatuar; em caso de dúvida de saúde, procure um profissional de
> saúde. O checklist incluído é genérico e não vale mais que as instruções
> do estúdio que vai te atender.

## O que faz

- **Flash SVG procedural determinístico** — mesma semente, mesmo desenho,
  byte a byte. Quatro estilos: **tradicional** (contorno grosso, cores
  chapadas, raios de fundo), **fineline** (linha fina, halo pontilhado,
  quase sem preenchimento), **blackwork** (preto sólido e hachura) e
  **aquarela simulada** por manchas translúcidas de formas no SVG.
- **Seis motivos**: rosa, âncora, lua e estrelas, borboleta, cobra e olho.
- **Tamanho (cm) e local do corpo** (antebraço, ombro, costas, peito,
  coxa, panturrilha, pulso, costela, tornozelo) com fator de dificuldade
  por curvatura/movimento e aviso quando o tamanho passa da referência
  do local.
- **Estimativa de tempo e sessões** com faixa de incerteza (±20–25%),
  área aproximada e cobertura de tinta. Sem estimativa de preço: varia
  por estúdio e cidade.
- **Stencil** — a mesma arte só em contorno, com marcas de registro e
  régua proporcional ao tamanho em cm, para imprimir em 100% e levar ao
  estúdio.
- **Checklist de cuidados** antes / no dia / depois, incluindo sinais de
  alerta para procurar atendimento de saúde.

## Demo (saída real, determinística, dados fictícios)

```text
$ ./bin/ara856 demo
ARA 856 · Tatuagem Design — demo (2026-12-15, dados fictícios)
Flash da parede:
  Rosa · Tradicional · 12 cm · Antebraço · semente 13 · 33 elementos
  tempo estimado 188 min (150–235 min) · 2 sessão(ões) de ~94 min
  área ~103.7 cm² · cobertura de tinta ~62%
  aviso: Superfície relativamente plana.
Mesma rosa, 12 cm, nos quatro estilos:
  Tradicional: ~188 min
  Fineline: ~139 min
  Blackwork: ~285 min
  Aquarela (simulada): ~196 min
Checklist: 6 itens antes · 4 depois
Ressalva: Ferramenta de desenho e planejamento: não substitui um tatuador
profissional habilitado nem orientação de saúde. …
```

![Parede do estúdio com flashes emoldurados e a ficha do desenho](assets/print.png)

![Tempo estimado por estilo para a rosa de 12 cm](assets/grafico.svg)

## Como rodar

Requer Python 3.10+ (sem nenhuma dependência externa).

```sh
./bin/ara856 demo                       # demonstração offline
./bin/ara856 projetar exemplo/flash.json
./bin/ara856 projetar exemplo/flash.json --svg flash.svg --stencil stencil.svg
./bin/ara856 cuidados                   # checklist pré/pós
./bin/ara856 grafico assets/grafico.svg # gráfico determinístico
./bin/ara856 serve                      # parede de flashes em 127.0.0.1:8560
./bin/ara856 --version
```

O arquivo de exemplo [`exemplo/flash.json`](exemplo/flash.json) é
`{"motivo": "borboleta", "estilo": "fineline", "tamanho_cm": 9, "local": "ombro", "semente": 42}`
e projeta ~89 min em 1 sessão.

Na página web você vê a **parede de tijolos do estúdio**: o flash escolhido
no quadro grande, os quatro estilos emoldurados em volta (clique num quadro
para usar o estilo), a ficha de papel presa com fita para ajustar motivo,
local, tamanho e semente, o botão para alternar entre flash e stencil e a
impressão do quadro.

## API local (127.0.0.1:8560)

| Rota | Descrição |
|---|---|
| `GET /` | parede de flashes (HTML, sem CDN) |
| `GET /api/health` | `{"ok": true, "agente": "ara856", "porta": 8560}` |
| `GET /api/demo` | projeto da demo + galeria dos 4 estilos |
| `GET /api/cuidados` | checklist com a ressalva |
| `POST /api/flash` | corpo JSON `{motivo, estilo, tamanho_cm, local, semente}` → parâmetros, estimativa, avisos, checklist, `svg` e `stencil_svg` |

## Testes

```sh
make test    # 13 testes: núcleo, determinismo, stencil, servidor
make check   # testes + demo + exemplo + diff do gráfico byte a byte
make assets  # regenera print.png e demo.gif (requer Pillow)
```

## Privacidade

Tudo roda em `127.0.0.1`, sem rede externa, sem telemetria e sem enviar
desenho ou dado algum para fora da máquina. Os desenhos são gerados por
código a partir da semente que você escolher — nenhum flash de terceiros
é copiado.

## Licença

MIT — Copyright (c) 2026 allyxzs. Veja [LICENSE](LICENSE).
