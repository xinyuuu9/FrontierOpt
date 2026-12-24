(() => {
  "use strict";
  const {areas, researchTasks, problems} = window.FRONTIEROPT_CLASSIFICATION;
  const tasks = window.FRONTIEROPT.tasks.map(problem => {
    const {areas, work} = problems[problem.id];
    const taskTypes = Object.keys(work).filter(type => work[type].status !== "optional");
    const optionalTypes = Object.keys(work).filter(type => work[type].status === "optional");
    return {...problem, areas, work, taskTypes, optionalTypes};
  });
  const get = id => document.getElementById(id);
  const byId = new Map(tasks.map(task => [task.id, task]));
  const previousIds = new Map(tasks.map(task => [task.legacyId, task.id]));
  const primaryAreas = new Set(tasks.map(t => t.areas[0]));
  const areaAliases = new Map([["composite", "nonsmooth"], ["smooth-unconstrained", "smooth"], ["riemannian", "manifold"]]);
  const groups = [
    {key: "area", options: areas, values: t => filter.areaScope === "all" ? t.areas : [t.areas[0]], all: "All areas"},
    {key: "task", options: researchTasks, values: t => filter.taskScope === "optional" ? t.optionalTypes : t.taskTypes, all: "All types"}
  ];
  const statusLabels = {
    required: "Required", optional: "Optional extension", alternative: "Required on an alternative route",
    nonconvergence: "Required on the nonconvergence route · optional on the convergence route"
  };
  const collator = new Intl.Collator("en", {sensitivity: "base", numeric: true});
  const searchCache = new Map();
  const storageKey = "frontieropt.index.q63";
  let filter = readFilters(new URLSearchParams());
  let currentView = "";
  let currentTask = "";
  let scrollOnReturn = 0;
  let rankedModels = [];

  function make(tag, text, cls) {
    const el = document.createElement(tag);
    if (text !== undefined) el.textContent = text;
    if (cls) el.className = cls;
    return el;
  }

  function tableCell(row, tag, text, cls) {
    const cell = make(tag, text, cls);
    if (tag === "th") cell.scope = "row";
    row.append(cell);
    return cell;
  }

  function showIndividualScores() {
    const model = rankedModels.find(m => m.model === get("result-model").value);
    if (!model) return;
    const rows = document.createDocumentFragment();
    for (const task of tasks) {
      const value = model.scores[task.id];
      const row = make("tr");
      const link = make("a", task.id + " · " + task.title);
      link.href = taskURL(task.id);
      tableCell(row, "th").append(link);
      const score = value === null ? "—" : value.toLocaleString("en", {maximumFractionDigits:2});
      tableCell(row, "td", score, "num");
      const decision = value === null ? "Unresolved" : model.non_submissions.includes(task.id) ? "No submission" : "Graded";
      tableCell(row, "td", decision);
      if (value === null) row.dataset.state = "pending";
      rows.append(row);
    }
    get("individual-caption").textContent = model.model + " · individual problem results";
    get("individual-rows").replaceChildren(rows);
  }

  function showRankings() {
    const rows = document.createDocumentFragment();
    let lastMean, rank;
    rankedModels.forEach((model, index) => {
      const row = make("tr");
      const displayedMean = model.mean?.toFixed(2);
      if (displayedMean !== lastMean) rank = index + 1;
      lastMean = displayedMean;
      tableCell(row, "td", displayedMean === undefined ? "—" : rank);
      const label = tableCell(row, "th", model.model, "model-name");
      label.append(make("span", model.agent + " · " + model.effort, "config"));
      tableCell(row, "td", displayedMean ?? "—", "num mean");
      tableCell(row, "td", model.count + "/" + tasks.length, "num");
      tableCell(row, "td", model.positive, "num");
      rows.append(row);
    });
    get("ranking-rows").replaceChildren(rows);
    showIndividualScores();
  }

  async function loadResults() {
    try {
      const response = await fetch(get("download-results").href);
      if (!response.ok) throw new Error("Results unavailable");
      const release = await response.json();
      if (release.task_id_scheme !== window.FRONTIEROPT.task_id_scheme ||
          release.maximum_score !== 100 || release.problems_per_model !== tasks.length) throw new Error("Results and catalog differ");
      rankedModels = release.models.map(model => {
        const values = tasks.map(t => model.scores[t.id]);
        if (!values.every(v => v === null || (Number.isFinite(v) && v >= 0 && v <= release.maximum_score))) throw new Error("Invalid problem score");
        const known = values.filter(v => v !== null);
        return {...model, count:known.length, positive:known.filter(v => v > 0).length,
          mean:known.length ? known.reduce((sum, score) => sum + score, 0) / known.length : null};
      }).sort((a, b) => (b.mean ?? -1) - (a.mean ?? -1));
      const recorded = rankedModels.reduce((sum, m) => sum + m.count, 0);
      const planned = tasks.length * rankedModels.length;
      const nonSubmissions = rankedModels.reduce((sum, m) => sum + m.non_submissions.length, 0);
      const date = new Intl.DateTimeFormat("en-GB", {timeZone:"Asia/Shanghai", dateStyle:"medium", timeStyle:"short"}).format(new Date(release.as_of));
      const note = recorded + " of " + planned + " scores recorded · " + (planned - recorded) + " unresolved · " + date + " UTC+8";
      get("snapshot-note").textContent = note;
      get("overview-cutoff").textContent = note;
      get("score-breakdown").textContent = "The scored column includes " + (recorded - nonSubmissions) +
        " graded submissions and " + nonSubmissions + " zeros for non-submission. ";
      const [first, second, third] = rankedModels;
      if (third?.mean != null) {
        get("overview-results").textContent = "In the 9 December 2026 results, " + first.model + " averaged " + first.mean.toFixed(2) +
          "/100 and " + second.model + " averaged " + second.mean.toFixed(2) + "/100. The next-highest mean was " +
          third.mean.toFixed(2) + "/100 for " + third.model + ". ";
      }
      const bars = document.createDocumentFragment();
      for (const model of rankedModels) {
        const item = make("li");
        const track = make("span", undefined, "plot-track");
        track.setAttribute("aria-hidden", "true");
        const fill = make("span", undefined, "plot-fill");
        fill.style.width = (model.mean ?? 0) + "%";
        track.append(fill);
        item.append(make("span", model.model, "model-name"), track, make("span", model.mean?.toFixed(2) ?? "—", "plot-value"));
        bars.append(item);
        get("result-model").add(new Option(model.model, model.model));
      }
      get("score-plot").replaceChildren(bars);
      showRankings();
    } catch {
      const message = "The scores could not be loaded. Reload this page or use the JSON download.";
      get("snapshot-note").textContent = message;
      get("overview-cutoff").textContent = "The scores could not be loaded.";
    }
  }

  function parameters(values) {
    const params = new URLSearchParams();
    if (values.q) params.set("q", values.q);
    for (const group of groups) {
      for (const key of Object.keys(group.options)) if (values[group.key].has(key)) params.append(group.key, key);
    }
    if (values.area.size || values.areaScope === "all") params.set("areaScope", values.areaScope);
    if (values.taskScope === "optional") params.set("taskScope", "optional");
    for (const tag of values.legacy) params.append("tag", tag);
    if (values.order === "az") params.set("order", "az");
    return params.toString();
  }

  function readFilters(params) {
    const values = {q: params.get("q") || "", order: params.get("order") === "az" ? "az" : "id",
      taskScope: params.get("taskScope") === "optional" ? "optional" : "required",
      legacy: new Set(params.getAll("tag").filter(t => window.FRONTIEROPT.topics.includes(t)))};
    for (const group of groups) {
      let keys = params.getAll(group.key);
      if (group.key === "area") keys = keys.map(k => areaAliases.get(k) || k);
      values[group.key] = new Set(keys.filter(k => Object.hasOwn(group.options, k)));
    }
    // Earlier shared area links searched both primary and secondary assignments.
    values.areaScope = params.get("areaScope") === "all" || (values.area.size && !params.has("areaScope")) ? "all" : "primary";
    return values;
  }

  function indexURL() {
    const query = parameters(filter);
    return "#/problems" + (query ? "?" + query : "");
  }

  function taskURL(id, section) {
    return "#/problems/" + id + (section ? "?s=" + encodeURIComponent(section) : "");
  }

  function indexedText(task) {
    if (!searchCache.has(task.id)) {
      const template = document.createElement("template");
      template.innerHTML = task.sections.map(section => section.html).join(" ");
      const compact = [task.id, task.title, task.zhTitle, task.keywords, ...task.topics,
        ...task.areas.map(id => areas[id].label), ...Object.keys(task.work).map(id => researchTasks[id].label),
        ...task.sections.map(s => s.label), template.content.textContent]
        .join(" ").toLocaleLowerCase().replace(/\s+/g, " ");
      searchCache.set(task.id, compact);
    }
    return searchCache.get(task.id);
  }

  function searchedTasks() {
    const query = filter.q.toLocaleLowerCase().trim();
    const numbered = query.match(/^(?:q\s*)?(\d{1,2})$/);
    const id = numbered && "Q" + numbered[1].padStart(2, "0");
    const words = query.split(/\s+/).filter(Boolean);
    return tasks.filter(task => {
      // Old shared links retain their original problem selection until a new category is chosen.
      if (filter.legacy.size && !task.topics.some(tag => filter.legacy.has(tag))) return false;
      if (id) return task.id === id;
      return words.every(word => indexedText(task).includes(word));
    });
  }

  function matchesGroup(problem, group) {
    const selected = filter[group.key];
    const keys = group.values(problem);
    return keys.length > 0 && (!selected.size || keys.some(key => selected.has(key)));
  }

  function matchingTasks(pool = searchedTasks()) {
    const result = pool.filter(t => groups.every(group => matchesGroup(t, group)));
    if (filter.order === "az") result.sort((a, b) => collator.compare(a.title, b.title) || a.id.localeCompare(b.id));
    return result;
  }

  function setupClassification() {
    for (const group of groups) {
      const container = get(group.key + "-filters");
      get(group.key + "-scope").addEventListener("change", event => {
        filter[group.key + "Scope"] = event.target.value;
        filter.legacy.clear();
        updateList();
      });
      get(group.key + "-group").open = window.matchMedia("(min-width: 721px)").matches;
      for (const key of ["", ...Object.keys(group.options)]) {
        const option = group.options[key];
        const button = make("button", option ? option.label : group.all, "topic-filter");
        button.type = "button";
        button.dataset.group = group.key;
        button.dataset.value = key;
        button.append(make("span", "", "topic-count"));
        if (option) {
          button.title = option.description;
          get(group.key + "-definitions").append(make("dt", option.label), make("dd", option.description));
        }
        container.append(button);
      }
    }
  }

  function paintRows() {
    const pool = searchedTasks();
    const matching = matchingTasks(pool);
    get("task-search").value = filter.q;
    get("task-order").value = filter.order;
    get("area-scope").value = filter.areaScope;
    get("task-scope").value = filter.taskScope;
    const optional = filter.taskScope === "optional";
    const workLabel = optional ? "Optional research task" : "Required research task";
    get("work-column").textContent = workLabel;
    for (const group of groups) {
      const other = groups.find(g => g !== group);
      const candidates = pool.filter(t => matchesGroup(t, other) && group.values(t).length);
      const selected = filter[group.key];
      const scopeLabel = group.key === "area" && filter.areaScope === "all" ? "Including secondary" :
        group.key === "task" && optional ? "Optional" : "";
      get(group.key + "-selection").textContent = [scopeLabel, ...[...selected].map(k => group.options[k].label)].filter(Boolean).join(" · ");
      for (const button of get(group.key + "-filters").children) {
        const key = button.dataset.value;
        button.hidden = group.key === "area" && filter.areaScope === "primary" && !!key && !primaryAreas.has(key) && !selected.has(key);
        button.setAttribute("aria-pressed", String(key ? selected.has(key) : !selected.size));
        const count = key ? candidates.filter(t => group.values(t).includes(key)).length : candidates.length;
        button.lastElementChild.textContent = " " + count;
      }
    }
    const rows = document.createDocumentFragment();
    for (const task of matching) {
      const row = make("a", undefined, "problem-row");
      row.href = taskURL(task.id);
      const areaCell = make("span", areas[task.areas[0]].label, "q-area");
      if (task.areas.length > 1) areaCell.append(make("small", "Secondary · " + task.areas.slice(1).map(k => areas[k].label).join(" · ")));
      const workCell = make("span", (optional ? task.optionalTypes : task.taskTypes).map(k => researchTasks[k].label).join(" · "), "q-work");
      workCell.dataset.label = workLabel;
      row.append(make("span", task.id, "q-id"), make("span", task.title, "q-title"),
        areaCell, workCell);
      rows.append(row);
    }
    get("task-rows").replaceChildren(rows);
    get("no-matches").hidden = matching.length !== 0;
    get("list-count").textContent = "Showing " + matching.length + " of " + tasks.length + " problems";
    get("legacy-selection").hidden = !filter.legacy.size;
    get("legacy-selection").textContent = filter.legacy.size
      ? "Saved topic selection · " + [...filter.legacy].join(" · ") + ". Choose a research area or task to start a new selection." : "";
    get("clear-filters").disabled = !parameters(filter);
    try { sessionStorage.setItem(storageKey, parameters(filter)); } catch { /* Storage is optional. */ }
  }

  function updateList() {
    paintRows();
    const url = indexURL();
    if (location.hash !== url) {
      try { history.replaceState(null, "", url); }
      catch { location.replace(url); }
    }
  }

  function clearFilters() {
    filter = readFilters(new URLSearchParams());
    updateList();
    get("task-search").focus();
  }

  function sectionLinks(task) {
    const nav = get("reader-toc");
    nav.replaceChildren();
    for (const section of task.sections) {
      const link = make("a", section.label);
      link.href = taskURL(task.id, section.id);
      link.dataset.section = section.id;
      nav.append(link);
    }
  }

  function fillReader(task) {
    currentTask = task.id;
    get("reader-id").textContent = task.id;
    get("reader-title").textContent = task.title;
    const areaLinks = task.areas.map((key, index) => {
      const link = make("a", areas[key].label);
      link.href = "#/problems?area=" + encodeURIComponent(key) + "&areaScope=" + (index ? "all" : "primary");
      return link;
    });
    get("reader-primary-area").replaceChildren(areaLinks[0]);
    const secondary = areaLinks.slice(1);
    get("reader-secondary-label").textContent = secondary.length > 1 ? "Secondary areas" : "Secondary area";
    get("reader-secondary-label").hidden = get("reader-secondary-areas").hidden = !secondary.length;
    get("reader-secondary-areas").replaceChildren(...secondary);
    const requirements = Object.entries(task.work).map(([key, rule]) => {
      const item = make("div", undefined, "requirement");
      const link = make("a", researchTasks[key].label);
      link.href = taskURL(task.id, rule.section);
      item.append(link, make("span", statusLabels[rule.status], "requirement-status"));
      return item;
    });
    get("reader-work").replaceChildren(...requirements);
    get("back-to-index").href = indexURL();
    get("copy-note").replaceChildren();
    sectionLinks(task);
    const parts = document.createDocumentFragment();
    for (const section of task.sections) {
      const wrapper = make("section", undefined, "paper-section");
      wrapper.id = task.id + "-" + section.id;
      wrapper.tabIndex = -1;
      const prose = make("div", undefined, "prose");
      // These fragments come only from the verified, pre-rendered public catalog.
      prose.innerHTML = section.html;
      for (const node of prose.querySelectorAll('math[display="block"], table')) {
        const table = node.localName === "table";
        const scroller = make(table ? "div" : "span", undefined, table ? "table-scroll" : "math-scroll");
        node.replaceWith(scroller);
        scroller.append(node);
      }
      wrapper.append(make("h2", section.label), prose);
      parts.append(wrapper);
    }
    get("reader-body").replaceChildren(parts);
    const scoring = task.sections.find(s => s.kind === "scoring");
    get("problem-md").href = "benchmark/" + task.id + "/problem.md";
    get("jump-scoring").href = taskURL(task.id, scoring.id);
    const visible = matchingTasks();
    const ordered = visible.some(t => t.id === task.id) ? visible : tasks;
    const i = ordered.findIndex(t => t.id === task.id);
    for (const [name, dest, label] of [["prev-task", ordered[i-1], "Previous"], ["next-task", ordered[i+1], "Next"]]) {
      const link = get(name);
      link.hidden = !dest;
      if (dest) { link.href = taskURL(dest.id); link.textContent = label + " · " + dest.id; }
    }
    const related = get("related-tasks");
    if (related) {
      const candidates = tasks.filter(t => t.id !== task.id);
      const sameArea = candidates.filter(t => t.areas.some(key => task.areas.includes(key)));
      const sameWork = candidates.filter(t => !sameArea.includes(t) && t.taskTypes.some(key => task.taskTypes.includes(key)));
      const siblings = [...sameArea, ...sameWork].slice(0, 3);
      related.replaceChildren();
      related.hidden = !siblings.length;
      if (siblings.length) {
        related.append(make("h2", "Related problems"));
        for (const sibling of siblings) {
          const link = make("a", sibling.id + " · " + sibling.title);
          link.href = taskURL(sibling.id);
          related.append(link);
        }
      }
    }
  }

  function missingView() {
    let box = get("missing-view");
    if (!box) {
      box = make("section");
      box.dataset.view = "missing"; box.id = "missing-view";
      const link = make("a", "Browse registered problems");
      link.href = "#/problems";
      box.append(make("h1", "Page not found"), make("p", "The catalog lists the registered problem IDs."), link);
      get("main").append(box);
    }
  }

  // Older links use /tasks. Keep those IDs distinct from the paper's /problems IDs.
  function currentPath(path, params) {
    if (path === "tasks") {
      const query = (params.get("q") || "").trim().match(/^(?:q\s*)?(\d{1,2})$/i);
      const id = query && previousIds.get("Q" + query[1].padStart(2, "0"));
      if (id) params.set("q", id);
      return "problems";
    }
    const old = path.match(/^tasks\/(Q\d{2})$/i);
    const id = old && previousIds.get(old[1].toUpperCase());
    return id ? "problems/" + id : path;
  }

  function route(initial = false) {
    const hash = (location.hash.slice(1) || "/").split("?");
    const requested = hash[0].replace(/^\/+|\/+$/g, "");
    const params = new URLSearchParams(hash.slice(1).join("?"));
    const path = currentPath(requested, params);
    if (path !== requested) {
      const query = params.toString();
      history.replaceState(null, "", "#/" + path + (query ? "?" + query : ""));
    }
    const parts = path.split("/");
    const reader = parts[0] === "problems" && parts.length === 2;
    const task = reader && byId.get(parts[1].toUpperCase());
    const target = !path || path === "overview" ? "overview" : path === "problems" ? "catalog" : task ? "reader" :
      path === "leaderboard" ? "leaderboard" :
      path === "protocol" ? "protocol" : "missing";
    const previous = currentView;
    if (previous === "catalog" && target !== "catalog") scrollOnReturn = window.scrollY;
    if (target === "missing") missingView();
    for (const panel of document.querySelectorAll("[data-view]")) panel.hidden = panel.dataset.view !== target;
    const activeNav = {overview:"overview", catalog:"tasks", reader:"tasks", leaderboard:"leaderboard", protocol:"protocol"}[target];
    for (const link of document.querySelectorAll("[data-nav]")) {
      const active = link.dataset.nav === activeNav;
      if (active) link.setAttribute("aria-current", "page"); else link.removeAttribute("aria-current");
      link.classList.toggle("active", active);
    }
    currentView = target;
    if (target === "catalog") { filter = readFilters(params); paintRows(); }
    if (target === "reader" && (!previous || previous !== "reader" || currentTask !== task.id)) fillReader(task);
    const section = target === "reader" && task.sections.find(s => s.id === params.get("s"));
    if (target === "reader") {
      for (const link of get("reader-toc").querySelectorAll("a")) {
        if (section && link.dataset.section === section.id) link.setAttribute("aria-current", "location");
        else link.removeAttribute("aria-current");
      }
    }
    const titles = {overview:"Project overview", catalog:"Problems", leaderboard:"Leaderboard", protocol:"Protocol", missing:"Page not found"};
    document.title = (target === "reader" ? task.id + " · " + task.title : titles[target]) + " — FrontierOpt";
    const figure = target === "overview" && params.get("figure");
    const anchor = section ? get(task.id + "-" + section.id) : figure ? get("figure-" + figure) : null;
    if (!initial && !anchor) get("main").focus({preventScroll:true});
    requestAnimationFrame(() => {
      if (anchor) {
        anchor.focus({preventScroll:true});
        anchor.scrollIntoView({block:"start"});
      }
      else window.scrollTo(0, target === "catalog" && previous === "reader" ? scrollOnReturn : 0);
    });
  }

  document.querySelector(".skip").addEventListener("click", event => {
    event.preventDefault();
    get("main").focus();
    get("main").scrollIntoView({block:"start"});
  });
  get("task-search").addEventListener("input", event => { filter.q = event.target.value; updateList(); });
  get("task-order").addEventListener("change", event => { filter.order = event.target.value; updateList(); });
  get("class-filters").addEventListener("click", event => {
    const button = event.target.closest("button[data-group]");
    if (!button) return;
    filter.legacy.clear();
    const selected = filter[button.dataset.group];
    const value = button.dataset.value;
    if (!value) selected.clear();
    else if (selected.has(value)) selected.delete(value);
    else selected.add(value);
    updateList();
  });
  get("clear-filters").addEventListener("click", clearFilters);
  for (const button of document.querySelectorAll("[data-clear]")) button.addEventListener("click", clearFilters);
  get("copy-task").addEventListener("click", async () => {
    const link = location.href;
    const note = get("copy-note");
    try {
      await navigator.clipboard.writeText(link);
      note.textContent = "Link copied.";
    } catch {
      const field = make("input");
      field.readOnly = true; field.value = link; field.setAttribute("aria-label", "Problem permalink");
      note.replaceChildren(field); field.select();
    }
  });
  const totals = {tasks: tasks.length, areas: primaryAreas.size, types: Object.keys(researchTasks).length};
  for (const number of document.querySelectorAll("[data-count]")) number.textContent = totals[number.dataset.count];
  setupClassification();
  try { filter = readFilters(new URLSearchParams(sessionStorage.getItem(storageKey) || "")); } catch { /* Use defaults. */ }
  if ("scrollRestoration" in history) history.scrollRestoration = "manual";
  window.addEventListener("hashchange", () => route());
  get("result-model").addEventListener("change", showIndividualScores);
  route(true);
  loadResults();
})();
