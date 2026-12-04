(() => {
  "use strict";
  const {tasks, topics} = window.FRONTIEROPT;
  const get = id => document.getElementById(id);
  const byId = new Map(tasks.map(task => [task.id, task]));
  const topicSizes = new Map(topics.map(tag => [tag, tasks.filter(t => t.topics.includes(tag)).length]));
  const collator = new Intl.Collator("en", {sensitivity: "base", numeric: true});
  const searchCache = new Map();
  const storageKey = "frontieropt.index";
  let filter = {q: "", tags: new Set(), order: "id"};
  let currentView = "";
  let currentTask = "";
  let scrollOnReturn = 0;

  function make(tag, text, cls) {
    const el = document.createElement(tag);
    if (text !== undefined) el.textContent = text;
    if (cls) el.className = cls;
    return el;
  }

  function parameters(values) {
    const params = new URLSearchParams();
    if (values.q) params.set("q", values.q);
    for (const tag of topics) if (values.tags.has(tag)) params.append("tag", tag);
    if (values.order === "az") params.set("order", "az");
    return params.toString();
  }

  function readFilters(params) {
    return {q: params.get("q") || "", tags: new Set(params.getAll("tag").filter(t => topicSizes.has(t))),
      order: params.get("order") === "az" ? "az" : "id"};
  }

  function indexURL() {
    const query = parameters(filter);
    return "#/tasks" + (query ? "?" + query : "");
  }

  function taskURL(id, section) {
    return "#/tasks/" + id + (section ? "?s=" + encodeURIComponent(section) : "");
  }

  function indexedText(task) {
    if (!searchCache.has(task.id)) {
      const template = document.createElement("template");
      template.innerHTML = task.sections.map(section => section.html).join(" ");
      const compact = [task.id, task.title, task.zhTitle, task.keywords, ...task.topics,
        ...task.sections.map(s => s.label), template.content.textContent]
        .join(" ").toLocaleLowerCase().replace(/\s+/g, " ");
      searchCache.set(task.id, compact);
    }
    return searchCache.get(task.id);
  }

  function matchingTasks() {
    const query = filter.q.toLocaleLowerCase().trim();
    const numbered = query.match(/^(?:q\s*)?(\d{1,2})$/);
    const id = numbered && "Q" + numbered[1].padStart(2, "0");
    const words = query.split(/\s+/).filter(Boolean);
    const result = tasks.filter(task => {
      if (filter.tags.size && !task.topics.some(tag => filter.tags.has(tag))) return false;
      if (id) return task.id === id;
      return words.every(word => indexedText(task).includes(word));
    });
    if (filter.order === "az") result.sort((a, b) => collator.compare(a.title, b.title) || a.id.localeCompare(b.id));
    return result;
  }

  function setupTopics() {
    const nav = get("topic-filters");
    for (const name of ["", ...topics]) {
      const button = make("button", name || "All topics", "topic-filter");
      button.type = "button";
      button.dataset.topic = name;
      const count = make("span", " " + (name ? topicSizes.get(name) : tasks.length), "topic-count");
      button.append(count);
      nav.append(button);
    }
  }

  function paintRows() {
    const matching = matchingTasks();
    get("task-search").value = filter.q;
    get("task-order").value = filter.order;
    for (const button of get("topic-filters").querySelectorAll("button")) {
      const selected = button.dataset.topic ? filter.tags.has(button.dataset.topic) : !filter.tags.size;
      button.setAttribute("aria-pressed", String(selected));
      button.classList.toggle("active", selected);
    }
    const rows = document.createDocumentFragment();
    for (const task of matching) {
      const row = make("a", undefined, "problem-row");
      row.href = taskURL(task.id);
      row.setAttribute("aria-label", task.id + " · " + task.title);
      row.append(make("span", task.id, "q-id"), make("span", task.title, "q-title"),
        make("span", task.topics.join(" · "), "q-tags"));
      rows.append(row);
    }
    get("task-rows").replaceChildren(rows);
    get("no-matches").hidden = matching.length !== 0;
    get("list-count").textContent = "Showing " + matching.length + " of " + tasks.length + " problems";
    get("clear-filters").disabled = !filter.q && !filter.tags.size && filter.order === "id";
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
    get("reader-tags").replaceChildren(...task.topics.map(tag => make("span", tag)));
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
      const siblings = tasks.filter(t => t.id !== task.id && t.topics.some(tag => task.topics.includes(tag))).slice(0, 3);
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
      link.href = "#/tasks";
      box.append(make("h1", "Page not found"), make("p", "The catalog lists the registered problem IDs."), link);
      get("main").append(box);
    }
  }

  function route(initial = false) {
    const hash = (location.hash.slice(1) || "/tasks").split("?");
    const path = hash[0].replace(/^\/+|\/+$/g, "");
    const params = new URLSearchParams(hash.slice(1).join("?"));
    const parts = path.split("/");
    const reader = parts[0] === "tasks" && parts.length === 2;
    const task = reader && byId.get(parts[1].toUpperCase());
    const target = !path || path === "tasks" ? "catalog" : task ? "reader" :
      path === "leaderboard" ? "leaderboard" :
      path === "protocol" ? "protocol" : "missing";
    const previous = currentView;
    if (previous === "catalog" && target !== "catalog") scrollOnReturn = window.scrollY;
    if (target === "missing") missingView();
    for (const panel of document.querySelectorAll("[data-view]")) panel.hidden = panel.dataset.view !== target;
    const activeNav = {catalog:"tasks", reader:"tasks", leaderboard:"leaderboard", protocol:"protocol"}[target];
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
    const titles = {catalog:"Problems", leaderboard:"Leaderboard", protocol:"Protocol", missing:"Page not found"};
    document.title = (target === "reader" ? task.id + " · " + task.title : titles[target]) + " — FrontierOpt";
    if (!initial && !section) get("main").focus({preventScroll:true});
    requestAnimationFrame(() => {
      if (section) {
        const targetSection = get(task.id + "-" + section.id);
        targetSection.focus({preventScroll:true});
        targetSection.scrollIntoView({block:"start"});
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
  get("topic-filters").addEventListener("click", event => {
    const button = event.target.closest("button[data-topic]");
    if (!button) return;
    const tag = button.dataset.topic;
    if (!tag) filter.tags.clear();
    else if (filter.tags.has(tag)) filter.tags.delete(tag);
    else filter.tags.add(tag);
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
  for (const number of document.querySelectorAll("[data-count]")) {
    number.textContent = number.dataset.count === "tasks" ? tasks.length : topics.length;
  }
  setupTopics();
  try { filter = readFilters(new URLSearchParams(sessionStorage.getItem(storageKey) || "")); } catch { /* Use defaults. */ }
  if ("scrollRestoration" in history) history.scrollRestoration = "manual";
  window.addEventListener("hashchange", () => route());
  route(true);
})();
