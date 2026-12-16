"""Parede de estúdio de tattoo: flashes emoldurados sobre tijolo aparente,
ficha de papel presa com fita ao lado. Sem CDN, sem fonte externa."""

PAGINA = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 856 · Tatuagem Design — parede de flashes</title>
<style>
  * { box-sizing: border-box; }
  body {
    margin: 0; font-family: Georgia, "Times New Roman", serif; color: #f3e9d2;
    background-color: #6e4a3a;
    background-image:
      repeating-linear-gradient(0deg, transparent 0 46px, rgba(40,24,16,.55) 46px 50px),
      repeating-linear-gradient(90deg, transparent 0 118px, rgba(40,24,16,.45) 118px 122px),
      repeating-linear-gradient(90deg, rgba(255,235,200,.05) 0 59px, rgba(0,0,0,.06) 59px 118px);
  }
  header { text-align: center; padding: 26px 16px 4px; }
  .placa {
    display: inline-block; background: #241d16; border: 3px solid #c9a86a;
    outline: 2px solid #241d16; padding: 12px 34px 10px; transform: rotate(-.6deg);
    box-shadow: 0 10px 22px rgba(0,0,0,.5);
  }
  .placa h1 { margin: 0; font-size: 30px; letter-spacing: 4px; color: #e8d5a8; }
  .placa p { margin: 3px 0 0; font-style: italic; color: #b9a888; font-size: 14px; }
  main {
    display: grid; grid-template-columns: minmax(0,1fr) 330px; gap: 26px;
    max-width: 1180px; margin: 22px auto 34px; padding: 0 20px; align-items: start;
  }
  @media (max-width: 880px) { main { grid-template-columns: 1fr; } }
  .parede { display: grid; grid-template-columns: repeat(2, minmax(0,1fr)); gap: 22px; }
  @media (max-width: 560px) { .parede { grid-template-columns: 1fr; } }
  .moldura {
    background: #3a2a1c; padding: 12px; cursor: pointer; position: relative;
    border: 2px solid #1e150d; box-shadow: inset 0 0 0 3px #5a422a,
      0 14px 26px rgba(0,0,0,.55); transition: transform .15s;
  }
  .moldura:hover { transform: translateY(-3px) rotate(-.4deg); }
  .moldura.ativa { outline: 3px solid #c9a86a; outline-offset: 3px; }
  .moldura::before { /* prego */
    content: ""; position: absolute; top: -9px; left: 50%; width: 12px; height: 12px;
    margin-left: -6px; border-radius: 50%; background: #2b2b2b;
    box-shadow: inset -2px -2px 3px rgba(255,255,255,.35);
  }
  .moldura svg { display: block; width: 100%; height: auto; background: #f3e9d2; }
  .etiqueta {
    margin-top: 9px; text-align: center; color: #e8d5a8; font-size: 15px;
    letter-spacing: 1px;
  }
  .etiqueta small { display: block; color: #a98f66; font-style: italic; }
  .principal { grid-column: 1 / -1; }
  .principal svg { max-height: 560px; }
  /* ficha de papel presa com fita */
  .ficha {
    background: #f7efdb; color: #2c2619; padding: 26px 22px 20px; position: relative;
    transform: rotate(.7deg); box-shadow: 0 16px 30px rgba(0,0,0,.5);
    background-image: repeating-linear-gradient(0deg, transparent 0 27px,
      rgba(90,110,140,.18) 27px 28px);
  }
  .ficha::before, .ficha::after {
    content: ""; position: absolute; top: -12px; width: 92px; height: 26px;
    background: rgba(232,213,168,.75); border-left: 1px dashed rgba(0,0,0,.2);
    border-right: 1px dashed rgba(0,0,0,.2);
  }
  .ficha::before { left: 18px; transform: rotate(-5deg); }
  .ficha::after { right: 18px; transform: rotate(4deg); }
  .ficha h2 { margin: 0 0 4px; font-size: 21px; letter-spacing: 1px; }
  .ficha label { display: block; margin: 14px 0 4px; font-size: 14px;
    text-transform: uppercase; letter-spacing: 1px; color: #6b5b3e; }
  .ficha select, .ficha input[type=number] {
    width: 100%; padding: 8px; font: inherit; background: #fffdf4;
    border: 1px solid #b3a284; color: #2c2619;
  }
  .ficha input[type=range] { width: 100%; accent-color: #b23a2e; }
  .linha { display: flex; gap: 10px; } .linha > div { flex: 1; }
  button {
    font: inherit; cursor: pointer; border: 2px solid #241d16; padding: 10px 14px;
    background: #b23a2e; color: #f7efdb; letter-spacing: 1px; width: 100%;
    margin-top: 16px; box-shadow: 3px 3px 0 #241d16;
  }
  button:active { transform: translate(2px,2px); box-shadow: 1px 1px 0 #241d16; }
  button.secundario { background: #f7efdb; color: #241d16; }
  #resultado { margin-top: 16px; font-size: 15px; line-height: 1.55; }
  #resultado b { color: #8c2b21; }
  #avisos { color: #7a4a12; font-style: italic; }
  details { margin-top: 14px; font-size: 14px; line-height: 1.5; }
  summary { cursor: pointer; font-weight: bold; }
  .ressalva {
    max-width: 1180px; margin: 0 auto 30px; padding: 12px 20px; font-size: 14px;
    background: rgba(36,29,22,.88); border-left: 5px solid #c9a86a; line-height: 1.55;
  }
  @media print { body * { visibility: hidden; }
    .principal, .principal * { visibility: visible; }
    .principal { position: absolute; inset: 0; box-shadow: none; } }
</style>
</head>
<body>
<header>
  <div class="placa">
    <h1>ESTÚDIO 856</h1>
    <p>Tatuagem Design — escolha um flash da parede, ajuste na ficha</p>
  </div>
</header>
<main>
  <section class="parede" id="parede" aria-label="Parede de flashes emoldurados">
    <div class="moldura principal" id="quadro-principal" title="Flash selecionado">
      <div id="arte"></div>
      <div class="etiqueta" id="legenda">carregando a parede…</div>
    </div>
  </section>

  <aside class="ficha" aria-label="Ficha do desenho">
    <h2>Ficha do desenho</h2>
    <label for="motivo">Motivo</label>
    <select id="motivo">
      <option value="rosa">Rosa</option>
      <option value="ancora">Âncora</option>
      <option value="lua">Lua e estrelas</option>
      <option value="borboleta">Borboleta</option>
      <option value="cobra">Cobra</option>
      <option value="olho">Olho</option>
    </select>
    <label for="local">Local do corpo</label>
    <select id="local">
      <option value="antebraco">Antebraço</option>
      <option value="ombro">Ombro</option>
      <option value="costas">Costas</option>
      <option value="peito">Peito</option>
      <option value="coxa">Coxa</option>
      <option value="panturrilha">Panturrilha</option>
      <option value="pulso">Pulso</option>
      <option value="costela">Costela</option>
      <option value="tornozelo">Tornozelo</option>
    </select>
    <label for="tamanho">Tamanho: <span id="tamanho-valor">12</span> cm</label>
    <input type="range" id="tamanho" min="2" max="45" step="0.5" value="12">
    <div class="linha">
      <div>
        <label for="semente">Semente</label>
        <input type="number" id="semente" value="13">
      </div>
      <div>
        <label for="estilo">Estilo</label>
        <select id="estilo">
          <option value="tradicional">Tradicional</option>
          <option value="fineline">Fineline</option>
          <option value="blackwork">Blackwork</option>
          <option value="aquarela">Aquarela (simulada)</option>
        </select>
      </div>
    </div>
    <button id="pendurar">Pendurar novo flash</button>
    <button id="alternar" class="secundario">Ver stencil (só contorno)</button>
    <button id="imprimir" class="secundario">Imprimir o quadro</button>
    <div id="resultado" aria-live="polite"></div>
    <p id="avisos"></p>
    <details id="cuidados">
      <summary>Checklist de cuidados</summary>
      <div id="lista-cuidados"></div>
    </details>
  </aside>
</main>
<p class="ressalva" id="ressalva"></p>

<script>
"use strict";
const $ = id => document.getElementById(id);
let atual = null, mostrandoStencil = false;

function mostrar(projeto) {
  atual = projeto; mostrandoStencil = false;
  $("arte").innerHTML = projeto.svg;
  const p = projeto.parametros, e = projeto.estimativa;
  $("legenda").innerHTML = p.motivo_rotulo + " · " + p.estilo_rotulo +
    "<small>" + p.tamanho_cm + " cm no " + p.local_rotulo.toLowerCase() +
    " · semente " + p.semente + "</small>";
  $("alternar").textContent = "Ver stencil (só contorno)";
  $("resultado").innerHTML =
    "Tempo estimado: <b>" + e.tempo_total_min + " min</b> (" +
    e.faixa_min[0] + "–" + e.faixa_min[1] + " min) · <b>" +
    e.sessoes_sugeridas + " sessão(ões)</b> de ~" + e.min_por_sessao +
    " min<br>Área ~" + e.area_aproximada_cm2 + " cm² · cobertura de tinta ~" +
    e.cobertura_tinta_pct + "% · " + projeto.elementos + " elementos no desenho" +
    "<br><i>" + p.nota_estilo + "</i>";
  $("avisos").textContent = projeto.avisos.join(" ");
  const c = projeto.checklist;
  const bloco = (titulo, itens) => "<h3>" + titulo + "</h3><ul>" +
    itens.map(i => "<li>" + i + "</li>").join("") + "</ul>";
  $("lista-cuidados").innerHTML = bloco("Antes", c.antes) +
    bloco("No dia", c.no_dia) + bloco("Depois", c.depois);
  $("ressalva").textContent = projeto.ressalva;
  document.querySelectorAll(".moldura[data-estilo]").forEach(m =>
    m.classList.toggle("ativa", m.dataset.estilo === p.estilo));
}

async function projetar() {
  const corpo = {
    motivo: $("motivo").value, local: $("local").value,
    estilo: $("estilo").value,
    tamanho_cm: parseFloat($("tamanho").value),
    semente: parseInt($("semente").value || "13", 10)
  };
  const r = await fetch("/api/flash", {method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(corpo)});
  const dados = await r.json();
  if (!r.ok) { $("resultado").textContent = "Erro: " + (dados.erro || r.status); return; }
  mostrar(dados);
}

async function carregarParede() {
  const demo = await (await fetch("/api/demo")).json();
  const parede = $("parede");
  demo.galeria.forEach(g => {
    const div = document.createElement("div");
    div.className = "moldura"; div.dataset.estilo = g.estilo;
    div.title = "Usar o estilo " + g.rotulo;
    div.innerHTML = g.svg + '<div class="etiqueta">' + g.rotulo +
      "<small>~" + g.tempo_total_min + " min p/ 12 cm — clique p/ usar</small></div>";
    div.addEventListener("click", () => { $("estilo").value = g.estilo; projetar(); });
    parede.appendChild(div);
  });
  mostrar(demo.projeto);
}

$("tamanho").addEventListener("input", e =>
  $("tamanho-valor").textContent = e.target.value);
$("pendurar").addEventListener("click", projetar);
$("alternar").addEventListener("click", () => {
  if (!atual) return;
  mostrandoStencil = !mostrandoStencil;
  $("arte").innerHTML = mostrandoStencil ? atual.stencil_svg : atual.svg;
  $("alternar").textContent = mostrandoStencil
    ? "Voltar ao flash colorido" : "Ver stencil (só contorno)";
});
$("imprimir").addEventListener("click", () => window.print());
carregarParede();
</script>
</body>
</html>
"""
