---
title: Mental Health Diagnosis
theme: [default, wide]
sidebar: false
toc: false
footer: ""
---

<style>
#mh-app { color: var(--theme-foreground); }
#mh-app * { box-sizing: border-box; }
#mh-app [hidden] { display: none !important; }
#mh-app .row { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
#mh-app .between { justify-content: space-between; }
#mh-app h1 { margin: 0; }
#mh-app .muted { color: var(--theme-foreground-muted); }
#mh-app button, #mh-app select, #mh-app input, #mh-app textarea { font: inherit; color: inherit; }
#mh-app button, #mh-app select, #mh-app input[type="search"], #mh-app textarea { background: var(--theme-background); border: 1px solid var(--theme-foreground-faint); border-radius: 6px; padding: 8px; }
#mh-app button, #mh-app summary { cursor: pointer; }
#mh-app button:disabled { opacity: .5; cursor: not-allowed; }
#mh-app textarea { display: block; width: 100%; max-width: none; min-height: 84px; resize: vertical; }
#mh-app #mh-run { font-weight: 600; }
#mh-app #mh-free, #mh-app #mh-manual, #mh-app #mh-actions { margin-top: 12px; }
#mh-app #mh-examples { margin-top: 8px; }
#mh-app #mh-example-text { max-width: 100%; margin: 8px 0; }
#mh-app #mh-picker { position: relative; max-width: 540px; }
#mh-app #mh-menu { width: 100%; padding: 10px; border: 1px solid var(--theme-foreground-faint); border-radius: 6px; }
#mh-app #mh-search { width: 100%; }
#mh-app #mh-choices { max-height: 230px; overflow: auto; margin-top: 8px; }
#mh-app .choice { display: flex; align-items: center; gap: 8px; padding: 4px 0; }
#mh-app #mh-workspace { margin-top: 20px; }
#mh-app .visualization { display: flex; gap: 16px; margin-top: 8px; }
#mh-app #mh-graph { flex: 1; min-width: 0; height: max(360px, calc(100vh - 300px)); border: 1px solid var(--theme-foreground-faint); border-radius: 6px; overflow: hidden; }
#mh-app #mh-graph svg { display: block; width: 100%; height: 100%; touch-action: none; cursor: grab; }
#mh-app .node { cursor: pointer; }
#mh-app .dim { opacity: .12 !important; }
#mh-app #mh-panel { width: 300px; max-width: 42%; flex-shrink: 0; padding-left: 12px; border-left: 1px solid var(--theme-foreground-faint); overflow-wrap: anywhere; }
#mh-app #mh-details { line-height: 1.6; white-space: pre-wrap; }
#mh-app mark { background: #e7c56e; color: #222; }
</style>

<div id="mh-app">
<div class="row between"><h1>Mental Health Diagnosis</h1><span id="mh-status" class="muted">Ollama: Loading</span></div>
<div class="row" style="margin-top:12px">
<label><input type="radio" name="mh-mode" value="free_text" checked> Free Text</label>
<label><input type="radio" name="mh-mode" value="dropdown"> Symptom Selection</label>
</div>
<div id="mh-free">
<textarea id="mh-text" aria-label="Reported symptoms" placeholder="Describe reported symptoms…" rows="3"></textarea>
<details id="mh-examples">
<summary>Examples</summary>
<div class="row" style="margin-top:8px">
<select id="mh-example" aria-label="Example diagnosis"></select>
<button type="button" id="mh-copy">Copy example</button>
<button type="button" id="mh-use">Use example</button>
</div>
<p id="mh-example-text"></p>
</details>
</div>
<div id="mh-manual" hidden>
<details id="mh-picker">
<summary id="mh-summary">Select symptoms (0 selected)</summary>
<div id="mh-menu">
<input id="mh-search" type="search" aria-label="Search symptoms and synonyms" placeholder="Search symptoms and synonyms…">
<div id="mh-choices"></div>
</div>
</details>
</div>
<div id="mh-actions" class="row">
<button type="button" id="mh-run" disabled>Run Inference</button>
<span id="mh-message" class="muted" role="status" aria-live="polite"></span>
</div>
<section id="mh-workspace">
<div class="row between">
<strong>Classification trace</strong>
<div class="row">
<button type="button" id="mh-replay" disabled>Replay animation</button>
<button type="button" id="mh-reset" disabled>Reset view</button>
</div>
</div>
<div class="visualization">
<div id="mh-graph"></div>
<aside id="mh-panel" hidden>
<div class="row between"><strong>Details</strong><button type="button" id="mh-close" aria-label="Close details">×</button></div>
<div id="mh-details"></div>
</aside>
</div>
</section>
</div>

```js
import * as d3 from "npm:d3";

const app = document.getElementById("mh-app");
const el = (name) => app.querySelector(`#mh-${name}`);
const mode = () => app.querySelector('input[name="mh-mode"]:checked').value;
const vocabulary = new Map();
const selected = new Set();
const groupNames = {depression: "Depression", anxiety: "Anxiety", mania: "Mania"};

let modelStatus = "loading";
let vocabularyReady = false;
let running = false;
let statusTimer;


async function request(path, body) {
  const response = await fetch(path, body === undefined ? undefined : {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(body)
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail ?? `Request failed (${response.status})`);
  }

  return data;
}


const examples = {
  "Major Depression": "I've been feeling sad and hopeless almost every day. I no longer enjoy the activities I used to love. I've been having trouble sleeping at night, I'm constantly exhausted, and I've lost weight without trying.",

  "Anxiety": "I feel extremely anxious most of the time, even when nothing is wrong. I can't stop worrying about things, and my mind keeps imagining the worst possibilities. My muscles are always tense, and I constantly feel on edge and restless.",

  "Mania": "Lately, I've been feeling unusually euphoric, almost like I'm on top of the world. I have an incredible amount of energy and feel like I can accomplish anything. I've become much more talkative than usual, and my thoughts keep racing from one idea to another.",

  "Bipolar": "I've been feeling deeply sad, losing interest in my hobbies, and struggling to concentrate. At other times, I feel unusually energetic and euphoric, and my thoughts race from one idea to another."
};

for (const name of Object.keys(examples)) {
  el("example").add(new Option(name, name));
}

const exampleText = () => examples[el("example").value];

function showExample() {
  el("example-text").textContent = exampleText();
}

el("example").onchange = showExample;

el("use").onclick = () => {
  el("text").value = exampleText();
  el("text").focus();
};

el("copy").onclick = async () => {
  try {
    await navigator.clipboard.writeText(exampleText());
  } catch (error) {
    el("message").textContent = error.message;
  }
};

showExample();


function updateControls() {
  const free = mode() === "free_text";

  el("free").hidden = !free;
  el("manual").hidden = free;

  el("run").disabled =
    running || (free ? modelStatus !== "ready" : !vocabularyReady);
}

for (const radio of app.querySelectorAll('input[name="mh-mode"]')) {
  radio.onchange = updateControls;
}


async function loadSymptoms() {
  try {
    const items = await request("/symptoms");

    for (const item of items) {
      vocabulary.set(item.id, item);

      const label = document.createElement("label");
      label.className = "choice";

      label.dataset.terms = [
        item.id, item.display, ...item.variants
      ].join(" ").toLowerCase();

      const checkbox = document.createElement("input");
      checkbox.type = "checkbox";
      checkbox.value = item.id;

      label.append(
        checkbox,
        document.createTextNode(item.display)
      );

      el("choices").append(label);

      checkbox.onchange = () => {
        if (checkbox.checked) {
          selected.add(item.id);
        } else {
          selected.delete(item.id);
        }

        el("summary").textContent =
          `Select symptoms (${selected.size} selected)`;
      };
    }

    vocabularyReady = true;

  } catch (error) {
    el("message").textContent =
      `Unable to load symptoms: ${error.message}`;
  }

  updateControls();
}


el("search").oninput = () => {
  const query = el("search").value.trim().toLowerCase();

  for (const choice of el("choices").children) {
    choice.hidden = !choice.dataset.terms.includes(query);
  }
};


async function checkModel() {
  try {
    const state = await request("/model/status");

    modelStatus = state.status;

    const labels = {
      loading: "Loading",
      ready: "Ready",
      error: "Unavailable"
    };

    el("status").textContent =
      `Ollama: ${labels[modelStatus] ?? modelStatus}`;

    el("status").title = state.error ?? "";

    if (modelStatus === "loading") {
      statusTimer = setTimeout(checkModel, 3000);
    }

  } catch (error) {
    modelStatus = "error";
    el("status").textContent = "Ollama: Unavailable";
    el("status").title = error.message;
  }

  updateControls();
}

invalidation.then(() => clearTimeout(statusTimer));


el("run").onclick = async () => {
  const free = mode() === "free_text";
  const text = el("text").value;

  if (free && !text.trim()) {
    el("message").textContent = "Enter symptom text.";
    return;
  }

  running = true;
  el("picker").open = false;

  updateControls();

  el("message").textContent =
    free ? "Extracting symptoms…" : "Running inference…";

  try {
    const result = await request(
      free ? "/analyze/text" : "/analyze/symptoms",
      free ? {text} : {symptoms: [...selected]}
    );

    renderGraph(result);
    el("message").textContent = "";

  } catch (error) {
    el("message").textContent = error.message;

  } finally {
    running = false;
    updateControls();
  }
};


el("close").onclick = () => {
  el("panel").hidden = true;
};


function showDetails(node, result) {
  const panel = el("details");
  panel.replaceChildren();

  const heading = document.createElement("h3");

  heading.textContent = node.label;

  panel.append(heading);

  const line = (value) => {
    const div = document.createElement("div");
    div.textContent = value;
    panel.append(div);
  };

  if (node.kind === "source") {
    const quote = result.extractions[node.index].source;
    const original = result.input.text ?? "";
    const start = original.indexOf(quote);
    const paragraph = document.createElement("p");

    if (quote && start >= 0) {
      const mark = document.createElement("mark");
      mark.textContent = quote;

      paragraph.append(
        original.slice(0, start),
        mark,
        original.slice(start + quote.length)
      );

    } else {
      paragraph.textContent = original;
      line("Source quote not found verbatim.");
    }

    panel.append(paragraph);

  } else if (node.kind === "phrase") {
    const entry = result.extractions[node.index];

    line(`Standardized symptom: ${entry.symptom_id}`);
    line(`Source: ${entry.source}`);

  } else if (node.kind === "symptom") {
    line(`ID: ${node.value}`);

    const memberships = Object.entries(result.groups)
      .filter(([, values]) => values.includes(node.value))
      .map(([group]) => groupNames[group]);

    line(`Groups: ${memberships.join(", ")}`);

  } else if (node.kind === "group") {
    const items = result.groups[node.value];

    line(`${items.length} matched symptoms`);

    items.forEach((id) =>
      line(vocabulary.get(id)?.display ?? id)
    );

  } else if (node.kind === "rule") {
    for (const [group, criteria] of Object.entries(
      result.criteria[node.value]
    )) {
      line(groupNames[group]);
      line(`Matched symptoms: ${result.groups[group].length}`);
      line(`Minimum required: ${criteria.minimum}`);
      line(`Core symptom required: ${criteria.core_any.join(" or ")}`);
      line(`Observed: ${result.groups[group].join(", ") || "None"}`);

      panel.append(document.createElement("hr"));
    }

    line(
      result.disorders.includes(node.value)
        ? "Rule satisfied"
        : "Rule not satisfied"
    );
  }

  el("panel").hidden = false;
}


function renderGraph(result) {
  const nodes = [];
  const links = [];
  const matched = new Set(result.disorders);

  const add = (kind, value, label, index) => {
    nodes.push({
      id: `${kind}:${value}`,
      kind,
      value,
      label,
      index
    });
  };

  const connect = (source, target) => {
    links.push({source, target});
  };


  // Build graph from API results

  result.extractions.forEach((entry, i) => {
    add("source", i, entry.source, i);
    add("phrase", i, entry.phrase, i);

    connect(`source:${i}`, `phrase:${i}`);
    connect(`phrase:${i}`, `symptom:${entry.symptom_id}`);
  });

  for (const id of result.symptoms) {
    add("symptom", id, vocabulary.get(id)?.display ?? id);
  }

  for (const [group, values] of Object.entries(result.groups)) {
    add("group", group, `${groupNames[group]} (${values.length})`);

    values.forEach((id) =>
      connect(`symptom:${id}`, `group:${group}`)
    );
  }

  for (const [disorder, requirements] of Object.entries(
    result.criteria
  )) {
    add("rule", disorder, disorder);

    Object.keys(requirements).forEach((group) =>
      connect(`group:${group}`, `rule:${disorder}`)
    );
  }


  // Graph layout

  const stages = result.input.method === "free_text"
    ? ["source", "phrase", "symptom", "group", "rule"]
    : ["symptom", "group", "rule"];

  const headers = {
    source: "Source",
    phrase: "Extraction",
    symptom: "Symptoms",
    group: "Groups",
    rule: "Rules"
  };

  const colors = {
    source: "#8796aa",
    phrase: "#7896bd",
    symptom: "#5e9d9a",
    group: "#b59a72",
    rule: "#9383b4"
  };

  const columns = stages.map((stage) =>
    nodes.filter((node) => node.kind === stage)
  );

  const maxRows = Math.max(
    1,
    ...columns.map((col) => col.length)
  );

  const nodeWidth = 210;
  const nodeHeight = 42;
  const step = 250;

  const w = stages.length * step;
  const h = Math.max(340, maxRows * 64 + 92);

  columns.forEach((column, i) => {
    column.forEach((node, j) => {
      node.x = 20 + i * step;
      node.y = 56 + (maxRows - column.length) * 32 + j * 64;
    });
  });

  const lookup = new Map(
    nodes.map((node) => [node.id, node])
  );

  const edges = links.map((link) => ({
    source: lookup.get(link.source),
    target: lookup.get(link.target)
  }));

  const svg = d3.create("svg")
    .attr("viewBox", `0 0 ${w} ${h}`);

  const layer = svg.append("g");

  const zoom = d3.zoom()
    .scaleExtent([0.5, 5])
    .on("zoom", (event) =>
      layer.attr("transform", event.transform)
    );

  svg.call(zoom);

  el("graph").replaceChildren(svg.node());
  el("panel").hidden = true;

  stages.forEach((stage, i) => {
    layer.append("text")
      .attr("x", 20 + i * step)
      .attr("y", 28)
      .attr("fill", "currentColor")
      .attr("font-size", 14)
      .attr("font-weight", 600)
      .text(headers[stage]);
  });


  // Relationships

  const isResult = (node) => node.kind === "rule";

  const color = (node) =>
    isResult(node) && matched.has(node.value)
      ? "#46966d"
      : colors[node.kind];

  const paths = layer.append("g")
    .selectAll("path")
    .data(edges)
    .join("path")
    .attr("fill", "none")
    .attr("stroke", (d) => color(d.target))
    .attr("stroke-width", 1.7)
    .attr("opacity", (d) =>
      isResult(d.target) && !matched.has(d.target.value)
        ? .3
        : .65
    )
    .attr("d", (d) => {
      const x1 = d.source.x + nodeWidth;
      const x2 = d.target.x;
      const y1 = d.source.y + nodeHeight / 2;
      const y2 = d.target.y + nodeHeight / 2;
      const mid = (x1 + x2) / 2;

      return `M${x1},${y1} C${mid},${y1} ${mid},${y2} ${x2},${y2}`;
    })
    .each(function(d) {
      d.length = this.getTotalLength();
    });


  // Nodes

  const boxes = layer.append("g")
    .selectAll("g")
    .data(nodes)
    .join("g")
    .attr("class", "node")
    .attr("transform", (d) =>
      `translate(${d.x},${d.y})`
    )
    .attr("tabindex", 0)
    .attr("role", "button")
    .attr("aria-label", (d) => d.label);

  boxes.append("rect")
    .attr("width", nodeWidth)
    .attr("height", nodeHeight)
    .attr("rx", 6)
    .attr("fill", (d) => color(d))
    .attr("fill-opacity", .17)
    .attr("stroke", (d) => color(d))
    .attr("stroke-dasharray", (d) =>
      isResult(d) && !matched.has(d.value)
        ? "4 3"
        : null
    );

  boxes.append("text")
    .attr("x", 10)
    .attr("y", nodeHeight / 2)
    .attr("dominant-baseline", "middle")
    .attr("font-size", 12)
    .attr("fill", "currentColor")
    .attr("pointer-events", "none")
    .text((d) => d.label)
    .each(function(d) {
      let label = d.label;

      while (
        label.length > 1 &&
        this.getComputedTextLength() > nodeWidth - 20
      ) {
        label = label.slice(0, -1);
        this.textContent = label + "…";
      }
    });

  boxes.append("title")
    .text((d) => d.label);


  // Highlight connected paths

  function highlight(node) {
    if (!node) {
      boxes.classed("dim", false);
      paths.classed("dim", false);
      return;
    }

    const connected = new Set([node.id]);
    const connectedEdges = new Set();

    for (const direction of ["forward", "backward"]) {
      const queue = [node.id];
      const visited = new Set(queue);

      while (queue.length) {
        const current = queue.shift();

        for (const edge of edges) {
          const from = direction === "forward"
            ? edge.source
            : edge.target;

          const to = direction === "forward"
            ? edge.target
            : edge.source;

          if (from.id !== current) continue;

          connectedEdges.add(edge);
          connected.add(to.id);

          if (!visited.has(to.id)) {
            visited.add(to.id);
            queue.push(to.id);
          }
        }
      }
    }

    boxes.classed(
      "dim",
      (d) => !connected.has(d.id)
    );

    paths.classed(
      "dim",
      (d) => !connectedEdges.has(d)
    );
  }

  boxes
    .on("mouseenter focus", (_, d) => highlight(d))
    .on("mouseleave blur", () => highlight(null))
    .on("click", (_, d) => showDetails(d, result))
    .on("keydown", (event, d) => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        showDetails(d, result);
      }
    });


  // Animation

  function replay() {
    highlight(null);

    paths.interrupt()
      .attr("stroke-dasharray", (d) =>
        `${d.length} ${d.length}`
      )
      .attr("stroke-dashoffset", (d) => d.length)
      .transition()
      .duration(580)
      .delay((d) => stages.indexOf(d.target.kind) * 190)
      .attr("stroke-dashoffset", 0);

    boxes.interrupt()
      .style("opacity", 0)
      .transition()
      .duration(370)
      .delay((d) => stages.indexOf(d.kind) * 190)
      .style("opacity", 1);
  }

  el("replay").onclick = replay;

  el("reset").onclick = () =>
    svg.call(zoom.transform, d3.zoomIdentity);

  el("replay").disabled = false;
  el("reset").disabled = false;

  replay();
}


updateControls();
await Promise.all([loadSymptoms(), checkModel()]);
```
