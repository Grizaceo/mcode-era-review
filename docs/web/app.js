/* mcode-era-review · static report
 * The numbers come from the payload injected by docs/scripts/build_web.py,
 * which reads docs/data/*.json. Nothing here is typed by hand.
 */
(function () {
  "use strict";

  var DATA = JSON.parse(document.getElementById("payload").textContent);

  var I18N = {
    es: {
      "nav.work": "Qué se construyó",
      "nav.pace": "Ritmo",
      "nav.projects": "Proyectos",
      "nav.errors": "Fallos",
      "nav.friction": "Fricción",
      "nav.asks": "Peticiones",
      "nav.inventory": "Inventario",
      "hero.kicker": "Informe de uso · MiniMax Code",
      "hero.title": "Nueve semanas de trabajo real, medidas contra el propio almacén de sesiones del agente",
      "hero.lead": "No es un benchmark ni un testimonio. Es lo que se ve al medir nueve semanas de trabajo de ingeniería con MiniMax Code contra los datos que el propio runtime guarda: 55 sesiones de trabajo, 7.600 tool calls, 491 archivos escritos y un informe honesto de lo que salió bien y de lo que no.",
      "hero.note1": "Cada cifra sale de la base local de sesiones del runtime y se regenera con un script de solo lectura.",
      "hero.note2": "Los transcripts no se publican; cada sesión se referencia por su identificador.",
      "work.title": "Qué se construyó",
      "work.sub": "El trabajo del periodo no fueron prompts de juguete: auditorías de repos reales, juegos que corren en el navegador, un informe de ingeniería inversa y la preparación de dos repos para publicación.",
      "pace.title": "Ritmo",
      "pace.sub": "Tool calls por semana. El pico no coincide con el volumen de sesiones: el trabajo se concentró en pocas sesiones largas.",
      "pace.note": "Diez semanas con actividad sobre una ventana de 63 días. Las semanas más cortas no son semanas flojas: son semanas con una o dos sesiones muy largas.",
      "projects.title": "Dónde se fue el tiempo",
      "projects.sub": "Tool calls por proyecto. El workspace es el repositorio o worktree donde la sesión abrió.",
      "projects.note": "Las barras se cuentan por tool call, no por sesión: una sesión larga sobre un repo pesa más que varias cortas sobre el mismo.",
      "errors.title": "El arnés se sostuvo",
      "errors.sub": "Los 268 estados de error de las 7.600 tool calls de las sesiones de trabajo, clasificados por su causa real.",
      "errors.note": "Las dos primeras filas son el 61 % del total y ninguna es un fallo del arnés: son comandos que podían fallar. Cero timeouts dentro de una sesión de trabajo; los tres del periodo cayeron en subagentes.",
      "friction.title": "La parte honesta",
      "friction.sub": "Lo que el agente hizo bien y lo que no. Esta sección es la razón de que el informe exista.",
      "friction.good": "Lo que funcionó de verdad",
      "friction.bad": "Lo que dolió",
      "asks.title": "Qué pediría al equipo",
      "asks.sub": "Siete peticiones concretas, todas medibles contra los datos de este informe.",
      "inventory.title": "Inventario de sesiones",
      "inventory.sub": "Las 55 sesiones de trabajo de la ventana. Los transcripts no se publican; cada sesión se referencia por su identificador para que los conteos se puedan rastrear.",
      "inventory.th.date": "Fecha",
      "inventory.th.session": "Sesión",
      "inventory.th.status": "Estado",
      "inventory.th.calls": "Tool calls",
      "inventory.th.failed": "Fallidos",
      "inventory.th.files": "Archivos",
      "inventory.th.workspace": "Workspace",
      "inventory.th.title": "Título",
      "repro.title": "Cómo reproducirlo",
      "repro.sub": "El script de minería abre el almacén en modo solo lectura y nunca escribe en él.",
      "repro.note": "La primera clasificación de fallos, por substring, era incorrecta: el runtime incluye el timeout de comando en el payload de temporización de toda llamada de shell, así que marcaba como timeout a llamadas que en realidad salían con código 1. La versión final lee el campo estructurado de ejecución.",
      "foot.left": "Informe generado por MiniMax Code (mcode) el 2026-11-29 desde datos locales.",
      "foot.right": "MIT · Cristobal / Grizaceo",
      "filter.placeholder": "Filtrar por título, workspace o sesión…",
      "count.one": "sesión",
      "count.many": "sesiones"
    },
    en: {
      "nav.work": "What it built",
      "nav.pace": "Pace",
      "nav.projects": "Projects",
      "nav.errors": "Failures",
      "nav.friction": "Friction",
      "nav.asks": "Asks",
      "nav.inventory": "Inventory",
      "hero.kicker": "Usage report · MiniMax Code",
      "hero.title": "Nine weeks of real work, measured against the agent's own session store",
      "hero.lead": "Not a benchmark and not a testimonial. It is what nine weeks of engineering work with MiniMax Code look like when you measure them against the data the runtime itself keeps: 55 work sessions, 7,600 tool calls, 491 files written, and an honest account of what worked and what did not.",
      "hero.note1": "Every figure comes from the runtime's local session store and is regenerated by a read-only script.",
      "hero.note2": "Transcripts are not published; each session is referenced by its identifier.",
      "work.title": "What it built",
      "work.sub": "The work was not toy prompts: audits of real repos, games that run in the browser, a reverse engineering report, and the preparation of two repos for publication.",
      "pace.title": "Pace",
      "pace.sub": "Tool calls per week. The peak does not match the number of sessions: the work concentrated into a few very long sessions.",
      "pace.note": "Ten active weeks inside a 63 day window. The short weeks are not lazy weeks: they are weeks with one or two very long sessions.",
      "projects.title": "Where the time went",
      "projects.sub": "Tool calls per project. The workspace is the repository or worktree the session opened in.",
      "projects.note": "Bars count tool calls, not sessions: one long session on a repo weighs more than several short ones on the same repo.",
      "errors.title": "The harness held",
      "errors.sub": "The 268 error states out of the 7,600 tool calls in work sessions, classified by their real cause.",
      "errors.note": "The first two rows are 61% of the total and none of them is a harness failure: they are commands that were allowed to fail. Zero timeouts inside a work session; the three in the whole window happened in subagents.",
      "friction.title": "The honest part",
      "friction.sub": "What the agent did well and what it did not. This section is why the report exists.",
      "friction.good": "What really worked",
      "friction.bad": "What hurt",
      "asks.title": "What I would ask the team",
      "asks.sub": "Seven concrete requests, each measurable against the data in this report.",
      "inventory.title": "Session inventory",
      "inventory.sub": "The 55 work sessions of the window. Transcripts are not published; each session is referenced by its identifier so the counts can be traced.",
      "inventory.th.date": "Date",
      "inventory.th.session": "Session",
      "inventory.th.status": "Status",
      "inventory.th.calls": "Tool calls",
      "inventory.th.failed": "Failed",
      "inventory.th.files": "Files",
      "inventory.th.workspace": "Workspace",
      "inventory.th.title": "Title",
      "repro.title": "How to reproduce it",
      "repro.sub": "The mining script opens the store read-only and never writes to it.",
      "repro.note": "The first failure classification, by substring, was wrong: the runtime includes the command timeout in the timing payload of every shell call, so it flagged as timeouts calls that actually exited with code 1. The final version reads the structured execution field.",
      "foot.left": "Report generated by MiniMax Code (mcode) on 2026-11-29 from local data.",
      "foot.right": "MIT · Cristobal / Grizaceo",
      "filter.placeholder": "Filter by title, workspace or session…",
      "count.one": "session",
      "count.many": "sessions"
    }
  };

  var lang = "es";

  function t(key) {
    var table = I18N[lang] || I18N.es;
    return table[key] !== undefined ? table[key] : (I18N.es[key] || "");
  }

  function pick(obj) {
    return obj[lang] !== undefined ? obj[lang] : obj.es;
  }

  function el(tag, cls, html) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (html !== undefined) n.innerHTML = html;
    return n;
  }

  function fmt(n) {
    return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ".");
  }

  /* ---------------- figures ---------------- */

  function renderFigures() {
    var box = document.getElementById("figures");
    box.innerHTML = "";
    DATA.figures.forEach(function (f) {
      var card = el("div", "figure" + (f.tone ? " " + f.tone : ""));
      card.appendChild(el("span", "value", fmt(f.value)));
      card.appendChild(el("span", "label", pick(f.label)));
      box.appendChild(card);
    });
  }

  /* ---------------- deliverable cards ---------------- */

  function renderCards() {
    var box = document.getElementById("cards");
    box.innerHTML = "";
    DATA.cards.forEach(function (c) {
      var card = el("div", "card");
      card.appendChild(el("span", "tag", c.tag));
      card.appendChild(el("h3", null, pick(c.title)));
      card.appendChild(el("p", null, pick(c.body)));
      box.appendChild(card);
    });
  }

  /* ---------------- svg helpers ---------------- */

  var NS = "http://www.w3.org/2000/svg";

  function svgEl(tag, attrs) {
    var n = document.createElementNS(NS, tag);
    Object.keys(attrs || {}).forEach(function (k) { n.setAttribute(k, attrs[k]); });
    return n;
  }

  function shortWeek(w) {
    var m = /W(\d+)/.exec(w);
    return m ? m[1] : w;
  }

  function renderWeekChart() {
    var host = document.getElementById("chart-week");
    host.innerHTML = "";
    var rows = DATA.weekly;
    var W = 980, H = 300, padL = 52, padR = 16, padT = 18, padB = 40;
    var max = Math.max.apply(null, rows.map(function (r) { return r.tool_calls; }));
    var innerW = W - padL - padR, innerH = H - padT - padB;
    var slot = innerW / rows.length;
    var bw = Math.min(54, slot * 0.62);

    var svg = svgEl("svg", { viewBox: "0 0 " + W + " " + H, width: "100%", role: "img" });

    [0, 0.25, 0.5, 0.75, 1].forEach(function (f) {
      var y = padT + innerH - innerH * f;
      svg.appendChild(svgEl("line", { x1: padL, x2: W - padR, y1: y, y2: y, class: "axis-line" }));
      var lbl = svgEl("text", { x: padL - 10, y: y + 4, "text-anchor": "end", class: "bar-value" });
      lbl.textContent = fmt(Math.round(max * f));
      svg.appendChild(lbl);
    });

    rows.forEach(function (r, i) {
      var h = (r.tool_calls / max) * innerH;
      var x = padL + slot * i + (slot - bw) / 2;
      var y = padT + innerH - h;
      var peak = r.tool_calls === max;
      svg.appendChild(svgEl("rect", {
        x: x, y: y, width: bw, height: Math.max(h, 1), rx: 4,
        fill: peak ? "#6ee7b7" : "#3d5573"
      }));
      var wl = svgEl("text", { x: x + bw / 2, y: H - 20, "text-anchor": "middle", class: "bar-value" });
      wl.textContent = "W" + shortWeek(r.week);
      svg.appendChild(wl);
      var vl = svgEl("text", { x: x + bw / 2, y: y - 7, "text-anchor": "middle", class: "bar-value" });
      vl.textContent = fmt(r.tool_calls);
      svg.appendChild(vl);
    });

    host.appendChild(svg);
  }

  function renderProjectChart() {
    var host = document.getElementById("chart-projects");
    host.innerHTML = "";
    var rows = DATA.projects;
    var W = 980, padL = 210, padR = 118, padT = 12, padB = 30;
    var rowH = 26;
    var H = padT + padB + rows.length * rowH;
    var max = Math.max.apply(null, rows.map(function (r) { return r.tool_calls; }));
    var innerW = W - padL - padR;

    var svg = svgEl("svg", { viewBox: "0 0 " + W + " " + H, width: "100%", role: "img" });

    rows.forEach(function (r, i) {
      var y = padT + i * rowH;
      var w = Math.max((r.tool_calls / max) * innerW, 2);
      svg.appendChild(svgEl("rect", { x: padL, y: y + 5, width: innerW, height: rowH - 13, rx: 3, class: "bar-track" }));
      svg.appendChild(svgEl("rect", { x: padL, y: y + 5, width: w, height: rowH - 13, rx: 3, fill: i === 0 ? "#6ee7b7" : "#4b6a94" }));
      var name = svgEl("text", { x: padL - 12, y: y + rowH - 8, "text-anchor": "end", class: "bar-label" });
      name.textContent = r.name;
      svg.appendChild(name);
      var val = svgEl("text", { x: padL + w + 10, y: y + rowH - 8, class: "bar-value" });
      val.textContent = fmt(r.tool_calls) + "  ·  " + r.sessions + " ses";
      svg.appendChild(val);
    });

    host.appendChild(svg);
  }

  function renderErrorChart() {
    var host = document.getElementById("chart-errors");
    host.innerHTML = "";
    var rows = DATA.errors;
    var W = 980, padL = 330, padR = 74, padT = 12, padB = 26;
    var rowH = 30;
    var H = padT + padB + rows.length * rowH;
    var max = Math.max.apply(null, rows.map(function (r) { return r.count; }));
    var innerW = W - padL - padR;

    var svg = svgEl("svg", { viewBox: "0 0 " + W + " " + H, width: "100%", role: "img" });

    rows.forEach(function (r, i) {
      var y = padT + i * rowH;
      var w = Math.max((r.count / max) * innerW, 2);
      var soft = r.soft ? "#c98b4b" : "#4b6a94";
      svg.appendChild(svgEl("rect", { x: padL, y: y + 6, width: innerW, height: rowH - 14, rx: 3, class: "bar-track" }));
      svg.appendChild(svgEl("rect", { x: padL, y: y + 6, width: w, height: rowH - 14, rx: 3, fill: soft }));
      var name = svgEl("text", { x: padL - 12, y: y + rowH - 7, "text-anchor": "end", class: "bar-label" });
      name.textContent = pick(r.label);
      svg.appendChild(name);
      var val = svgEl("text", { x: padL + w + 10, y: y + rowH - 7, class: "bar-value" });
      val.textContent = r.count + "  ·  " + r.share.toFixed(1) + "%";
      svg.appendChild(val);
    });

    host.appendChild(svg);
  }

  /* ---------------- lists ---------------- */

  function renderLists() {
    var good = document.getElementById("list-good");
    var bad = document.getElementById("list-bad");
    var asks = document.getElementById("list-asks");
    good.innerHTML = ""; bad.innerHTML = ""; asks.innerHTML = "";

    DATA.good.forEach(function (item) {
      good.appendChild(el("li", null, "<strong>" + pick(item.title) + "</strong> " + pick(item.body)));
    });
    DATA.bad.forEach(function (item) {
      bad.appendChild(el("li", null, "<strong>" + pick(item.title) + "</strong> " + pick(item.body)));
    });
    DATA.asks.forEach(function (item) {
      asks.appendChild(el("li", null, "<strong>" + pick(item.title) + "</strong> " + pick(item.body)));
    });
  }

  /* ---------------- table ---------------- */

  function renderTable() {
    var tbody = document.querySelector("#sessions tbody");
    tbody.innerHTML = "";
    DATA.sessions.forEach(function (s) {
      var tr = el("tr");
      tr.appendChild(el("td", null, s.created));
      tr.appendChild(el("td", "code", s.id));
      tr.appendChild(el("td", "status-" + s.status, s.status));
      tr.appendChild(el("td", "num", s.tool_calls));
      tr.appendChild(el("td", "num", s.failed));
      tr.appendChild(el("td", "num", s.files));
      tr.appendChild(el("td", "code", s.workspace));
      tr.appendChild(el("td", null, s.title));
      tr.setAttribute("data-search", (s.title + " " + s.workspace + " " + s.id).toLowerCase());
      tbody.appendChild(tr);
    });
  }

  function applyFilter(value) {
    var q = (value || "").trim().toLowerCase();
    var rows = document.querySelectorAll("#sessions tbody tr");
    var shown = 0;
    rows.forEach(function (tr) {
      var hit = !q || tr.getAttribute("data-search").indexOf(q) !== -1;
      tr.style.display = hit ? "" : "none";
      if (hit) shown++;
    });
    var countEl = document.getElementById("count");
    countEl.textContent = shown + " " + (shown === 1 ? t("count.one") : t("count.many"));
  }

  /* ---------------- language ---------------- */

  function applyLang() {
    document.documentElement.lang = lang;
    document.querySelectorAll("[data-i18n]").forEach(function (node) {
      node.textContent = t(node.getAttribute("data-i18n"));
    });
    var btn = document.getElementById("lang-toggle");
    btn.textContent = lang === "es" ? "EN" : "ES";
    document.getElementById("filter").placeholder = t("filter.placeholder");
    renderFigures();
    renderCards();
    renderLists();
    renderTable();
    applyFilter(document.getElementById("filter").value);
  }

  document.getElementById("lang-toggle").addEventListener("click", function () {
    lang = lang === "es" ? "en" : "es";
    applyLang();
  });

  document.getElementById("filter").addEventListener("input", function (ev) {
    applyFilter(ev.target.value);
  });

  applyLang();
  renderWeekChart();
  renderProjectChart();
  renderErrorChart();
})();
