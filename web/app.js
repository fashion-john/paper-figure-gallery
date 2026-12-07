"use strict";

const $ = (selector) => document.querySelector(selector);
const staticCatalog = window.galleryStaticCatalog;
const categoryViews = [
  { category: "", label: staticCatalog ? "全部案例" : "全部论文", kind: "all", description: "按论文浏览背景示意图和流程图" },
  { category: "研究背景", label: "研究背景", kind: "context", description: "研究动机与问题场景" },
  { category: "方法框架", label: "方法流程", kind: "method", description: "模型架构与研究流程" },
];
const figureKinds = { "研究背景": "context", "方法框架": "method" };
const filterIds = ["venue", "year", "number", "layout"];
const pageSize = 12;
const formatter = new Intl.NumberFormat("zh-CN");
const storagePrefix = staticCatalog ? `paper-figure-gallery${new URL("./", location.href).pathname}` : "paper-figure-gallery/";
const favoritesKey = `${storagePrefix}favorites/v1`;
const observationsKey = `${storagePrefix}observations/v1`;
const grid = $("#grid");
const detail = $("#detail");
const state = { meta: null, mode: "browse", category: "", page: 0, term: "", request: 0, detailRequest: 0 };

function savedKeys() {
  try {
    const keys = JSON.parse(localStorage.getItem(favoritesKey) || "[]");
    return new Set(Array.isArray(keys) ? keys.filter((key) => typeof key === "string") : []);
  } catch {
    return new Set();
  }
}

const saved = savedKeys();
let availableSaved = new Set();

function readObservations() {
  try {
    const entries = JSON.parse(localStorage.getItem(observationsKey) || "[]");
    return new Map(Array.isArray(entries) ? entries : []);
  } catch {
    return new Map();
  }
}

const observations = readObservations();

function fixture(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text) node.textContent = text;
  return node;
}

function action(label, className, handler) {
  const node = fixture("button", className, label);
  node.type = "button";
  node.addEventListener("click", handler);
  return node;
}

function endpoint(path, options) {
  return `/api/${path}?${new URLSearchParams(options)}`;
}

function figureAsset(kind, figure, options) {
  const path = kind === "image" ? figure.image_path : figure.note_path;
  if (staticCatalog) return path;
  const version = kind === "note" || path?.includes("/audit/") ? [path, state.meta?.revision].filter(Boolean).join("@") : path;
  return endpoint(kind, { key: figure.key, ...(version && { v: version }), ...options });
}

async function loadJSON(url) {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  return response.json();
}

function galleryRequest(path, options = {}) {
  return staticCatalog ? staticCatalog(path, new URLSearchParams(options)) : loadJSON(endpoint(path, options));
}

function link(text, address, { download, className } = {}) {
  const node = fixture("a", className, text);
  node.href = address;
  if (download) {
    node.download = download;
  } else {
    node.target = "_blank";
    node.rel = "noopener noreferrer";
  }
  return node;
}

function paperLink(address, page = 0) {
  try {
    const url = new URL(address);
    if (url.protocol !== "https:" && url.protocol !== "http:") return null;
    if (page) url.hash = `page=${page}`;
    return url.href;
  } catch {
    return null;
  }
}

function isAppendix(figure) {
  return figure.key.startsWith(`${figure.paper_id}:${figure.number}@`);
}

function figureOrder(left, right) {
  return Number(isAppendix(left)) - Number(isAppendix(right)) || left.number - right.number;
}

function figureLabel(figure) {
  if (isAppendix(figure)) return `${figure.number}（附录）`;
  const citation = /^\s*(?:figure|fig\.?)\s*(\d+)((?:\.\d+)+)\s*[:：]/i.exec(figure.caption || "");
  return citation && Number(citation[1]) === figure.number ? citation[1] + citation[2] : String(figure.number);
}

function saveStatus() {
  $("#saved-count").textContent = formatter.format(availableSaved.size);
  $("#export").disabled = !availableSaved.size;
  document.querySelectorAll(".save-button[data-key]").forEach((button) => {
    const active = availableSaved.has(button.dataset.key);
    button.setAttribute("aria-pressed", String(active));
    button.querySelector(".save-symbol").textContent = active ? "★" : "☆";
    button.querySelector(".save-text").textContent = active ? "已收藏" : "收藏";
  });
}

function bindSave(button, figure) {
  button.dataset.key = figure.key;
  button.setAttribute("aria-label", `收藏或取消收藏图 ${figureLabel(figure)}`);
  button.addEventListener("click", () => {
    if (saved.has(figure.key)) {
      saved.delete(figure.key);
      availableSaved.delete(figure.key);
    } else {
      saved.add(figure.key);
      availableSaved.add(figure.key);
    }
    try { localStorage.setItem(favoritesKey, JSON.stringify([...saved])); } catch { /* Session-only fallback. */ }
    saveStatus();
    if (state.mode === "saved") refresh();
  });
}

function figurePreview(figure) {
  const node = $("#figure-template").content.firstElementChild.cloneNode(true);
  node.dataset.kind = figureKinds[figure.category] || "other";
  if (state.mode === "browse" && state.category && figure.matches) node.dataset.match = "true";
  const image = node.querySelector("img");
  image.src = figureAsset("image", figure, { size: "small" });
  image.alt = `${figure.title} · 图 ${figureLabel(figure)}`;
  node.querySelector(".figure-number").textContent = `图 ${figureLabel(figure)}`;
  node.querySelector(".category").textContent = figure.category;
  node.querySelector(".card-summary").textContent = figure.summary;
  node.querySelector(".card-art").addEventListener("click", () => showDetail(figure.key));
  bindSave(node.querySelector(".save-button"), figure);
  return node;
}

function isFrameworkOverview(figure) {
  if (figure.category !== "方法框架" || !figure.caption) return false;
  const caption = figure.caption.replace(/^\s*(?:figure|fig\.?)\s*\d+(?:\.\d+)*\s*[:：.\s—–-]*/i, "");
  const systemOverview = /\b(?:overall|end[- ]to[- ]end|high[- ]level)\s+(?:\w+\s+){0,2}(?:architecture|framework|workflow|pipeline)\b/i;
  const overviewCaption = /^\s*(?:an? )?(?:overview|outline) of (?:(?:our|the proposed)\b|(?:[\w-]+\s+){0,4}(?:architecture|framework|workflow|pipeline)\b)/i;
  return systemOverview.test(caption) || overviewCaption.test(caption);
}

function choosePreviews(figures) {
  const ordered = figures.slice().sort((left, right) =>
    Number(Boolean(right.matches)) - Number(Boolean(left.matches)) ||
    Number(isAppendix(left)) - Number(isAppendix(right)) ||
    Number(isFrameworkOverview(right)) - Number(isFrameworkOverview(left)) ||
    Number(Boolean(right.layout_pattern)) - Number(Boolean(left.layout_pattern)) ||
    left.number - right.number
  );
  const roles = [
    ordered.find((figure) => figure.category === "研究背景"),
    ordered.find((figure) => figure.category === "方法框架"),
  ].filter(Boolean);
  const matchedPreview = roles.some((figure) => figure.matches)
    ? [] : ordered.slice(0, 1).filter((figure) => figure.matches);
  return [...new Set([...matchedPreview, ...roles, ...ordered])]
    .slice(0, 2)
    .sort(figureOrder);
}

function figureNumbers(figures) {
  return figures.map((figure) => `图 ${figureLabel(figure)}`).join(" 和");
}

function paperCard({ figures }) {
  const node = $("#paper-template").content.firstElementChild.cloneNode(true);
  const lead = figures[0];
  const previews = choosePreviews(figures);
  const pair = previews.length === 2;
  const openPaper = () => showDetail(previews[0].key, previews.map((figure) => figure.key));
  const title = node.querySelector(".paper-title");
  title.textContent = lead.title;
  title.addEventListener("click", openPaper);
  node.querySelector(".paper-source").textContent = `${lead.venue} ${lead.year}`;
  const pictures = node.querySelector(".paper-figures");
  pictures.classList.toggle("single", previews.length === 1);
  pictures.replaceChildren(...previews.map(figurePreview));

  const open = node.querySelector(".read-button");
  if (pair) open.textContent = `并排看${figureNumbers(previews)}`;
  open.addEventListener("click", openPaper);

  const remaining = figures.filter((figure) => !previews.includes(figure));
  const more = node.querySelector(".more-button");
  if (remaining.length) {
    const filtered = state.mode === "browse" && (state.term || state.category || $("#number").value || $("#layout").value);
    const match = filtered ? remaining.find((figure) => figure.matches) : null;
    if (match) more.textContent = `查看匹配的图 ${figureLabel(match)}`;
    else if (remaining.length === 1) more.textContent = `查看图 ${figureLabel(remaining[0])}`;
    else more.textContent = `其他 ${remaining.length} 张图`;
    more.addEventListener("click", () => showDetail((match || remaining[0]).key));
    more.hidden = false;
  }
  return node;
}

function selectOptions(element, label, values) {
  const current = element.value;
  element.replaceChildren(new Option(label, ""), ...values.map((value) => new Option(value, value)));
  if (values.map(String).includes(current)) element.value = current;
}

function setMeta(meta) {
  state.meta = meta;
  if (!meta.ready) return;
  $("#stat-figures").textContent = formatter.format(meta.figures);
  $("#stat-papers").textContent = formatter.format(meta.papers);
  $("#local-label").textContent = staticCatalog ? "公开样例" : meta.full ? "本地图集" : "本地样本预览";
  $("#footer-status").textContent = staticCatalog ? "每张论文图均标注出处和许可。收藏和笔记保存在当前浏览器。"
    : meta.full ? "图片、备注和索引已保存在这台电脑" : "当前展示样本，全库校验通过后自动接入";
  if (staticCatalog && paperLink(meta.repository)) {
    $("#repository-link").href = meta.repository;
    $("#repository-link").hidden = false;
  }
  const years = meta.years;
  const yearRange = years.length > 1 ? `${years.at(-1)}–${years[0]}` : years[0];
  $("#venue-line").textContent = [yearRange, ...meta.venues].filter(Boolean).join(" · ");
  selectOptions($("#venue"), "全部会议", meta.venues);
  selectOptions($("#year"), "全部年份", meta.years);
  for (const button of $("#categories").children) {
    const category = button.dataset.category;
    const count = category ? meta.categories?.[category] ?? 0 : meta.papers;
    button.querySelector(".category-count").textContent = `${formatter.format(count)} ${category ? "张" : staticCatalog ? "组" : "篇"}`;
  }
}

function categoryControls() {
  $("#categories").replaceChildren(...categoryViews.map(({ category, label, kind, description }) => {
    const button = action("", "category-control", () => selectCategory(category));
    button.dataset.category = category;
    button.dataset.kind = kind;
    button.append(
      fixture("span", "category-label", label),
      fixture("span", "category-count"),
      fixture("span", "category-description", description),
    );
    return button;
  }));
  updateCategorySelection();
}

function updateCategorySelection() {
  for (const button of $("#categories").children) {
    button.setAttribute("aria-pressed", String(button.dataset.category === state.category));
  }
}

function selectCategory(category) {
  state.category = category;
  state.page = 0;
  updateCategorySelection();
  refresh();
}

function paginator(total) {
  const pages = Math.ceil(total / pageSize);
  $("#pagination").hidden = pages <= 1;
  $("#prev").disabled = state.page === 0;
  $("#next").disabled = state.page + 1 >= pages;
  $("#page-count").textContent = `第 ${formatter.format(state.page + 1)} / ${formatter.format(pages)} 页`;
}

async function listSaved(keys) {
  const items = [];
  for (let offset = 0; offset < keys.length; offset += 100) {
    const batch = keys.slice(offset, offset + 100);
    const parameters = new URLSearchParams({ limit: batch.length });
    batch.forEach((key) => parameters.append("key", key));
    const result = await galleryRequest("figures", parameters);
    const byKey = new Map(result.items.map((item) => [item.key, item]));
    items.push(...batch.map((key) => byKey.get(key)).filter(Boolean));
  }
  return items;
}

async function savedPapers() {
  const groups = new Map();
  for (const key of [...saved].reverse()) {
    if (!availableSaved.has(key)) continue;
    const paperId = key.slice(0, key.lastIndexOf(":"));
    if (!groups.has(paperId)) groups.set(paperId, []);
    groups.get(paperId).push(key);
  }
  const page = [...groups.entries()].slice(state.page * pageSize, (state.page + 1) * pageSize);
  const items = new Map(page.map(([paperId]) => [paperId, []]));
  const figures = await listSaved(page.flatMap(([, keys]) => keys));
  for (const figure of figures) items.get(figure.paper_id).push(figure);
  return { total: groups.size, items: [...items.values()].filter((group) => group.length)
    .map((group) => ({ figures: group.sort((a, b) => a.number - b.number) })) };
}

async function refresh() {
  const sequence = ++state.request;
  const hasFilters = state.term || state.category || filterIds.some((id) => $(`#${id}`).value);
  $("#clear-filters").hidden = state.mode === "saved" || !hasFilters;
  if (!state.meta?.ready) {
    $("#results").textContent = "正在准备本地图集…";
    return;
  }

  const venue = $("#venue").value;
  const year = $("#year").value;
  const sourceCoverage = state.meta.proceedings?.[venue];
  const status = $("#proceedings-status");
  status.hidden = state.mode !== "browse" || !sourceCoverage;
  if (!status.hidden) {
    const count = (values) => year ? (values[year] ?? 0) : Object.values(values).reduce((sum, n) => sum + n, 0);
    status.textContent = `${venue}${year ? ` ${year}` : ""} 图集收录 ${formatter.format(count(sourceCoverage.with_figures))} 篇 · 出版目录 ${formatter.format(count(sourceCoverage.listed))} 篇`;
  }
  grid.setAttribute("aria-busy", "true");
  try {
    let result;
    if (state.mode === "saved") {
      result = await savedPapers();
    } else {
      result = await galleryRequest("papers", {
        q: state.term, category: state.category, venue, year, number: $("#number").value,
        layout: $("#layout").value, sort: $("#sort").value, offset: state.page * pageSize, limit: pageSize,
      });
    }
    if (sequence !== state.request) return;
    if (state.page > 0 && state.page * pageSize >= result.total) {
      state.page = Math.max(0, Math.ceil(result.total / pageSize) - 1);
      refresh();
      return;
    }
    const contexts = state.mode === "saved" ? [`${formatter.format(availableSaved.size)} 张收藏图`] : [state.category, state.term];
    const unit = staticCatalog ? "组案例" : "篇论文";
    $("#results").textContent = [`${formatter.format(result.total)} ${unit}`, ...contexts.filter(Boolean)].join(" · ");
    const emptyText = state.mode === "saved" ? "收藏一张图后，就可以在这里找到它。" : "没有找到符合条件的图。试试更短的关键词，或清除筛选。";
    grid.replaceChildren(...(result.items.length ? result.items.map(paperCard) : [fixture("p", "empty", emptyText)]));
    paginator(result.total);
    saveStatus();
  } catch {
    if (sequence !== state.request) return;
    $("#results").textContent = "图集读取失败";
    grid.replaceChildren(action("重新加载图集", "empty", refresh));
  } finally {
    if (sequence === state.request) grid.removeAttribute("aria-busy");
  }
}

function notePanel(figure) {
  const panel = fixture("section", "detail-info");
  const noteTitle = figure.summary_kind === "caption_translation" ? "中文图注（自动翻译）" : "中文解读";
  panel.append(fixture("h3", "", noteTitle), fixture("p", "note", figure.summary));
  if (figure.width && figure.height) {
    const ratio = (figure.width / figure.height).toLocaleString("zh-CN", { maximumFractionDigits: 2 });
    const metrics = [`宽高比 ${ratio}:1`];
    if (figure.page_width_share) metrics.push(`占 PDF 页宽 ${Math.round(figure.page_width_share * 100)}%`);
    const reference = fixture("section", "layout-reference");
    reference.append(fixture("h3", "", "构图参考"), fixture("p", "layout-metrics", metrics.join(" · ")));
    if (figure.layout_pattern) {
      reference.append(fixture("h4", "", figure.layout_pattern));
      if (figure.layout_observation && figure.layout_observation !== figure.summary) reference.append(fixture("p", "", figure.layout_observation));
      if (figure.layout_tip) reference.append(fixture("p", "layout-tip", figure.layout_tip));
    }
    panel.append(reference);
  }
  panel.append(fixture("h3", "", "原始图注"), fixture("p", "caption", figure.caption));
  if (figure.credit) {
    panel.append(fixture("h3", "", "图源与许可"), fixture("p", "caption", figure.credit));
    const license = paperLink(figure.license_url);
    if (license) panel.append(link(figure.license_name, license));
  }
  const observationsBox = fixture("details", "observations");
  const label = fixture("summary", "", "我的构图笔记");
  const input = fixture("textarea");
  input.setAttribute("aria-label", `图 ${figureLabel(figure)} 的构图笔记`);
  input.placeholder = "记下值得借鉴的版式、阅读顺序或标注方式";
  input.rows = 3;
  input.maxLength = 1800;
  input.value = observations.get(figure.key) || "";
  input.addEventListener("input", () => {
    if (input.value.trim()) observations.set(figure.key, input.value);
    else observations.delete(figure.key);
    try { localStorage.setItem(observationsKey, JSON.stringify([...observations])); } catch { /* Session-only fallback. */ }
  });
  observationsBox.append(label, input);
  panel.append(observationsBox);
  return panel;
}

function fullFigure(figure, withNote) {
  const section = fixture("figure", "detail-figure");
  const originalURL = figureAsset("image", figure);
  const label = figureLabel(figure);
  const frame = link("", originalURL, { className: "full-image" });
  frame.setAttribute("aria-label", `在新标签中打开图 ${label} 原始尺寸`);
  const picture = fixture("img");
  picture.src = originalURL;
  picture.alt = `${figure.title} · 图 ${label}`;
  frame.append(picture);
  const links = fixture("figcaption", "figure-links");
  const format = staticCatalog ? figure.image_path.split(".").pop() : "png";
  links.append(link(staticCatalog ? "打开大图" : "打开原始尺寸", originalURL), link("保存图片", originalURL, { download: `figure-${label}.${format}` }),
    link("保存备注", figureAsset("note", figure), { download: `figure-${label}.md` }));
  const pdf = paperLink(figure.pdf_url, figure.page);
  if (pdf) links.append(link(`原文版面 · 第 ${figure.page} 页`, pdf));
  section.append(fixture("h3", "", `图 ${label} · ${figure.category}`), frame, links);
  if (withNote) {
    const save = $("#figure-template").content.querySelector(".save-button").cloneNode(true);
    bindSave(save, figure);
    links.append(save);
    section.append(notePanel(figure));
  }
  return section;
}

async function showDetail(key, previewKeys = []) {
  const request = ++state.detailRequest;
  $("#detail-source").textContent = "";
  $("#detail-title").textContent = "正在读取图与备注…";
  $("#detail-body").replaceChildren();
  if (!detail.open) detail.showModal();
  try {
    const { figure, siblings } = await galleryRequest("detail", { key });
    if (request !== state.detailRequest || !detail.open) return;
    siblings.sort(figureOrder);
    const requested = previewKeys.map((previewKey) => siblings.find((item) => item.key === previewKey)).filter(Boolean);
    let paired = requested.length === 2;
    const pair = paired ? requested : choosePreviews(siblings);
    const pairLabel = figureNumbers(pair);
    let current = figure;
    $("#detail-title").textContent = figure.title;

    const render = () => {
      const version = figure.source_version === "repository" ? " · 取自已核对的公开副本" : "";
      $("#detail-source").textContent = `${figure.venue} ${figure.year}${version} · ${paired ? pairLabel : `图 ${figureLabel(current)}`}`;
      const controls = fixture("div", "detail-controls");
      const source = paperLink(figure.paper_url);
      if (source) controls.append(link("论文主页", source, { className: "outline-button" }));
      if (siblings.length > 1) {
        const select = fixture("select");
        select.setAttribute("aria-label", "切换本篇图片");
        if (pair.length === 2) select.add(new Option(`并排看${pairLabel}`, "pair"));
        siblings.forEach((item) => select.add(new Option(`图 ${figureLabel(item)} · ${item.category}`, item.key)));
        select.value = paired ? "pair" : current.key;
        select.onchange = () => {
          paired = select.value === "pair";
          if (!paired) current = siblings.find((item) => item.key === select.value);
          render();
          $("#detail-body select").focus();
        };
        controls.append(select);
      }
      if (!paired) {
        const save = $("#figure-template").content.querySelector(".save-button").cloneNode(true);
        bindSave(save, current);
        controls.append(save);
      }
      const layout = fixture("div", paired ? "detail-layout paired" : "detail-layout");
      if (paired) layout.append(...pair.map((item) => fullFigure(item, true)));
      else layout.append(fullFigure(current, false), notePanel(current));
      $("#detail-body").replaceChildren(controls, layout);
      saveStatus();
    };
    render();
  } catch {
    if (request === state.detailRequest) $("#detail-title").textContent = "这张图暂时无法读取";
  }
}

function switchMode(mode) {
  state.mode = mode;
  state.page = 0;
  const collecting = mode === "saved";
  $("#library-title").textContent = collecting ? "我的收藏" : "按论文浏览";
  $("#library-title").classList.toggle("sr-only", !collecting);
  $("#filters").hidden = collecting;
  $("#sort-label").hidden = collecting;
  $("#export").hidden = !collecting;
  [$("#browse-tab"), $("#saved-tab")].forEach((tab, index) => {
    const active = Boolean(index) === collecting;
    tab.classList.toggle("current", active);
    if (active) tab.setAttribute("aria-current", "page");
    else tab.removeAttribute("aria-current");
  });
  refresh();
  document.querySelector("#library").scrollIntoView({ block: "start" });
}

function cleanLine(text) {
  return text.replace(/[\r\n]+/g, " ").trim();
}

function skillDraft(items) {
  const examples = items.map((item) => {
    const observation = observations.get(item.key);
    return [
      `### ${cleanLine(item.title)}`,
      `${item.venue} ${item.year} · 图 ${figureLabel(item)} · ${item.category}`,
      item.summary,
      item.layout_pattern ? [`构图参考 · ${item.layout_pattern}`, item.layout_observation !== item.summary && item.layout_observation, item.layout_tip].filter(Boolean).join("\n\n") : "",
      observation ? `作者的构图笔记\n\n${observation.trim()}` : "",
      item.paper_url ? `论文来源 ${paperLink(item.paper_url) || paperLink(item.pdf_url)}` : "原创演示",
    ].filter(Boolean).join("\n\n");
  }).join("\n\n");
  return `---
name: research-figure-design
description: 根据研究背景、方法和已收藏的论文案例，制定科研图的构图、阅读顺序与标注方案。
---

# 科研图设计

## 输入

- 论文要传达的中心结论、待解释的方法或研究缺口
- 读者、图的用途和预计发表宽度
- 可核实的模块、数据、示例及结果

## 工作步骤

1. 用一句话写出读者看完图需要理解的内容。
2. 检查收藏的案例，记录适用于本任务的阅读顺序、结构分组和注释方式，并说明选择依据。
3. 画背景图时用具体例子建立现有问题。画方法图时连接输入、核心变换和输出，并给关键模块命名。
4. 给出一版布局草图、图中文字清单和图注。按目标发表宽度复查可读性。
5. 检查箭头方向、同类颜色、名称一致性、出处及结论是否有证据。

## 收藏案例

${examples}
`;
}

async function exportSkill() {
  const button = $("#export");
  button.disabled = true;
  try {
    const examples = await listSaved([...saved].reverse().filter((key) => availableSaved.has(key)));
    if (!examples.length) return;
    const blob = new Blob([skillDraft(examples)], { type: "text/markdown;charset=utf-8" });
    const address = URL.createObjectURL(blob);
    const download = link("", address, { download: "SKILL.md" });
    download.click();
    setTimeout(() => URL.revokeObjectURL(address), 1000);
    $("#results").textContent = `已导出 ${formatter.format(examples.length)} 个收藏案例的 Skill 草稿`;
  } catch {
    $("#results").textContent = "导出失败，请再试一次。";
  } finally {
    button.disabled = !availableSaved.size;
  }
}

function newPage(change) {
  state.page += change;
  refresh();
  $("#library").scrollIntoView({ block: "start" });
}

async function checkArchive() {
  try {
    const meta = await galleryRequest("meta");
    if (state.meta?.ready !== meta.ready || state.meta?.full !== meta.full ||
        state.meta?.figures !== meta.figures || state.meta?.revision !== meta.revision) {
      const keys = [...saved];
      const present = new Set(meta.ready ? (await listSaved(keys)).map((figure) => figure.key) : []);
      for (const key of keys) {
        if (present.has(key) && saved.has(key)) availableSaved.add(key);
        else availableSaved.delete(key);
      }
      setMeta(meta);
      saveStatus();
      refresh();
    }
    if (!meta.full) setTimeout(checkArchive, 15000);
  } catch {
    $("#results").textContent = "画廊暂时不可用，正在重试…";
    setTimeout(checkArchive, 15000);
  }
}

$("#browse-tab").onclick = () => switchMode("browse");
$("#saved-tab").onclick = () => switchMode("saved");
$("#prev").onclick = () => newPage(-1);
$("#next").onclick = () => newPage(1);
$("#export").onclick = exportSkill;
$("#clear-filters").onclick = () => {
  state.term = "";
  $("#search-input").value = "";
  for (const id of filterIds) $(`#${id}`).value = "";
  selectCategory("");
  $("#search-input").focus();
};
$("#close-detail").onclick = () => detail.close();
detail.addEventListener("click", (event) => { if (event.target === detail) detail.close(); });
$("#search").addEventListener("submit", (event) => {
  event.preventDefault();
  state.term = $("#search-input").value.trim();
  state.page = 0;
  refresh();
});
$("#search-input").addEventListener("input", () => {
  if (!$("#search-input").value && state.term) $("#search").requestSubmit();
});
for (const id of [...filterIds, "sort"]) {
  $(`#${id}`).onchange = () => { state.page = 0; refresh(); };
}

categoryControls();
saveStatus();
checkArchive();
window.addEventListener("focus", () => { if (!staticCatalog && state.meta?.full) checkArchive(); });
