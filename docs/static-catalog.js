"use strict";

// GitHub Pages serves a reviewed catalog of static files for the shared gallery UI.
(() => {
  let loading;

  function loadCatalog() {
    if (!loading) {
      loading = fetch("./catalog.json").then(async (response) => {
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const { revision, repository, figures } = await response.json();
        const byKey = new Map(figures.map((figure) => [figure.key, figure]));
        const byPaper = new Map();
        const categories = {};
        for (const figure of figures) {
          if (!byPaper.has(figure.paper_id)) byPaper.set(figure.paper_id, []);
          byPaper.get(figure.paper_id).push(figure);
          categories[figure.category] = (categories[figure.category] ?? 0) + 1;
        }
        const metadata = {
          ready: true, full: true, revision, repository, categories,
          papers: byPaper.size, figures: figures.length,
          years: [...new Set(figures.map((figure) => figure.year))].sort((a, b) => b - a),
          venues: [...new Set(figures.map((figure) => figure.venue))].sort(),
        };
        return { byKey, byPaper, metadata };
      }).catch((error) => {
        loading = undefined;
        throw error;
      });
    }
    return loading;
  }

  function pagePapers(byPaper, params) {
    const facets = ["category", "venue", "year"].map((key) => [key, params.get(key)]).filter(([, value]) => value);
    const keywords = (params.get("q") || "").toLowerCase().split(/\s+/).filter(Boolean);
    const number = params.get("number");
    const annotationsOnly = params.get("layout") === "annotated";
    const matches = (figure) => {
      if (facets.some(([key, value]) => String(figure[key]) !== value)) return false;
      if (annotationsOnly && !figure.layout_pattern) return false;
      if (number === "later" && figure.number <= 2) return false;
      if (number === "main" && figure.number > 2) return false;
      if ((number === "1" || number === "2") && String(figure.number) !== number) return false;
      const text = [figure.title, figure.caption, figure.summary, figure.layout_pattern, figure.credit].join(" ").toLowerCase();
      return keywords.every((word) => text.includes(word));
    };
    const candidates = [...byPaper.entries()].map(([paper_id, group]) => ({
      paper_id, figures: group.map((figure) => ({ ...figure, matches: matches(figure) })),
    })).filter(({ figures }) => figures.some((figure) => figure.matches));
    const sort = params.get("sort");
    if (sort === "paper") candidates.sort((a, b) => a.figures[0].title.localeCompare(b.figures[0].title));
    if (sort === "new" || sort === "old") {
      const direction = sort === "new" ? -1 : 1;
      candidates.sort((a, b) => direction * (a.figures[0].year - b.figures[0].year));
    }
    const offset = Number(params.get("offset")) || 0;
    const limit = Number(params.get("limit")) || 12;
    return { total: candidates.length, items: candidates.slice(offset, offset + limit) };
  }

  window.galleryStaticCatalog = async (path, params) => {
    const { byKey, byPaper, metadata } = await loadCatalog();
    if (path === "meta") return metadata;
    if (path === "papers") return pagePapers(byPaper, params);
    if (path === "figures") {
      const items = params.getAll("key").map((key) => byKey.get(key)).filter(Boolean);
      return { items, total: items.length };
    }
    if (path === "detail") {
      const figure = byKey.get(params.get("key"));
      if (figure) return { figure, siblings: byPaper.get(figure.paper_id).slice() };
    }
    throw new Error("Unknown gallery request");
  };
})();
