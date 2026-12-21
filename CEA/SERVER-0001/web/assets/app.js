"use strict";

(() => {
  const API = {
    index: "/api/v1/library",
    document: "/api/v1/library/document"
  };

  const VIEW_INFO = {
    all: {
      label: "All documents",
      title: "Engineering Library",
      description: "Knowledge, procedures, tools and evidence — connected through one workspace."
    },
    knowledge: {
      label: "Knowledge",
      title: "Knowledge",
      description: "Concepts, architecture and reusable engineering knowledge found in indexed sources."
    },
    procedures: {
      label: "Procedures",
      title: "Procedures",
      description: "Runbooks, workflows and operational instructions identified in the source corpus."
    },
    tools: {
      label: "Tools & macros",
      title: "Tools & macros",
      description: "Scripts, utilities and automation mechanisms identified in the source corpus."
    },
    protocols: {
      label: "Protocols",
      title: "Protocols",
      description: "Device, interface, data and operational protocols identified in the source corpus."
    },
    evidence: {
      label: "Evidence & state",
      title: "Evidence & state",
      description: "Engineering records and implementation evidence, with source provenance preserved."
    }
  };

  const state = {
    documents: [],
    selectedId: null,
    activeView: "all",
    activeSource: null,
    query: "",
    loading: false,
    toastTimer: null
  };

  const el = {};
  const byId = id => document.getElementById(id);

  function initElements() {
    [
      "views", "sources", "source-count", "all-count", "breadcrumb-current",
      "page-title", "page-description", "index-status", "document-total",
      "source-total", "list-title", "result-count", "search-input",
      "filter-caption", "clear-filter", "document-list", "list-footer-text",
      "reader", "toast"
    ].forEach(id => { el[id] = byId(id); });
  }

  function safeText(value) {
    return value === null || value === undefined ? "" : String(value);
  }

  function setText(node, value) {
    if (node) node.textContent = safeText(value);
  }

  async function getJson(url) {
    const response = await fetch(url, {
      method: "GET",
      headers: { "Accept": "application/json" },
      cache: "no-store"
    });
    if (!response.ok) {
      throw new Error(`HTTP ${response.status} for ${url}`);
    }
    return response.json();
  }

  function showToast(message) {
    setText(el.toast, message);
    el.toast.classList.add("visible");
    window.clearTimeout(state.toastTimer);
    state.toastTimer = window.setTimeout(() => {
      el.toast.classList.remove("visible");
    }, 2800);
  }

  function sourceCounts() {
    const counts = new Map();
    for (const doc of state.documents) {
      counts.set(doc.source, (counts.get(doc.source) || 0) + 1);
    }
    return counts;
  }

  function sourceLabel(source) {
    const labels = {
      obsidian: "Obsidian vault",
      "knowledge-system": "Knowledge System",
      "server-evidence": "Server evidence"
    };
    return labels[source] || source;
  }

  function docHaystack(doc) {
    return [
      doc.title, doc.path, doc.source, doc.role, doc.doc_type, doc.status,
      ...(Array.isArray(doc.tags) ? doc.tags : []),
      ...(Array.isArray(doc.headings) ? doc.headings : []),
      ...(Array.isArray(doc.wiki_links) ? doc.wiki_links : [])
    ].map(safeText).join(" ").toLowerCase();
  }

  function matchesView(doc, view) {
    const type = safeText(doc.doc_type).toLowerCase();
    const path = safeText(doc.path).toLowerCase();
    const title = safeText(doc.title).toLowerCase();
    const role = safeText(doc.role).toLowerCase();
    const combined = `${type} ${path} ${title} ${role}`;

    // These are discovery filters, not canonical semantic classification.
    switch (view) {
      case "knowledge":
        return role === "knowledge" ||
          /\b(knowledge|concept|architecture|schema|design|mechanism)\b/.test(combined);
      case "procedures":
        return /\b(procedure|runbook|workflow|checklist|howto|how-to|operations?|playbook)\b/.test(combined);
      case "tools":
        return /\b(tool|script|macro|automation|utility|audit|scanner|verifier)\b/.test(combined);
      case "protocols":
        return /\b(protocol|interface|telemetry|device-contract|data-contract)\b/.test(combined);
      case "evidence":
        return role === "engineering-evidence" ||
          doc.source === "server-evidence" ||
          /\b(evidence|finding|audit-record|verification|test-report)\b/.test(combined);
      default:
        return true;
    }
  }

  function getFilteredDocuments() {
    const query = state.query.trim().toLowerCase();
    return state.documents.filter(doc => {
      if (state.activeSource && doc.source !== state.activeSource) return false;
      if (!matchesView(doc, state.activeView)) return false;
      if (query && !docHaystack(doc).includes(query)) return false;
      return true;
    }).sort((a, b) =>
      safeText(a.title).localeCompare(safeText(b.title), undefined, { sensitivity: "base" })
    );
  }

  function make(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  }

  function renderSources() {
    el.sources.replaceChildren();
    const counts = sourceCounts();
    const sources = [...counts.keys()].sort((a, b) => a.localeCompare(b));
    setText(el["source-count"], sources.length);
    setText(el["source-total"], `${sources.length} sources`);

    if (!sources.length) {
      el.sources.append(make("div", "sidebar-loading", "No sources indexed"));
      return;
    }

    for (const source of sources) {
      const button = make("button", `source-item${state.activeSource === source ? " active" : ""}`);
      button.type = "button";
      button.setAttribute("aria-pressed", String(state.activeSource === source));

      button.append(make("span", "source-mark"));
      button.append(make("span", "", sourceLabel(source)));

      const count = make("span", "source-count", counts.get(source));
      button.append(count);
      button.title = source;
      button.addEventListener("click", () => {
        state.activeSource = state.activeSource === source ? null : source;
        renderSources();
        renderDocuments();
      });
      el.sources.append(button);
    }
  }

  function renderNavigation() {
    for (const button of el.views.querySelectorAll("[data-view]")) {
      const active = button.dataset.view === state.activeView;
      button.classList.toggle("active", active);
      button.setAttribute("aria-pressed", String(active));
    }

    const view = VIEW_INFO[state.activeView] || VIEW_INFO.all;
    setText(el["breadcrumb-current"], view.label);
    setText(el["page-title"], view.title);
    setText(el["page-description"], view.description);
    setText(el["list-title"], view.label);
    setText(el["all-count"], state.documents.length);

    // Make the title accent independent from API data.
    el["page-title"].replaceChildren(document.createTextNode(view.title));
    el["page-title"].append(make("span", "title-period", "."));
  }

  function renderDocuments() {
    const docs = getFilteredDocuments();
    el["document-list"].replaceChildren();
    setText(el["result-count"], docs.length);
    setText(el["filter-caption"], state.activeSource
      ? `SOURCE · ${sourceLabel(state.activeSource).toUpperCase()}`
      : "INDEXED DOCUMENTS");
    el["clear-filter"].hidden = !(state.activeSource || state.query);

    if (!docs.length) {
      const empty = make("div", "empty-list");
      const heading = make("strong", "", "No documents in this view");
      const message = make("p", "", state.query
        ? "No indexed document matches this query. Try fewer or different terms."
        : "This section uses provisional discovery filters. The knowledge corpus has not yet been canonically classified into the target library model.");
      empty.append(heading, message);
      el["document-list"].append(empty);
      setText(el["list-footer-text"], "No matching records");
      return;
    }

    const fragment = document.createDocumentFragment();
    const selectedStillVisible = docs.some(doc => doc.id === state.selectedId);

    docs.forEach(doc => {
      const row = make("button", `doc-row${doc.id === state.selectedId ? " active" : ""}`);
      row.type = "button";
      row.setAttribute("aria-pressed", String(doc.id === state.selectedId));
      row.append(make("span", "doc-row-title", doc.title || doc.path));
      row.append(make("span", "doc-row-path", doc.path));

      const meta = make("span", "doc-row-meta");
      meta.append(make("span", "pill", sourceLabel(doc.source)));
      if (doc.doc_type) meta.append(make("span", "pill kind", doc.doc_type));
      if (doc.status) meta.append(make("span", "pill", doc.status));
      row.append(meta);

      row.addEventListener("click", () => openDocument(doc));
      fragment.append(row);
    });

    el["document-list"].append(fragment);
    setText(el["list-footer-text"], `Showing ${docs.length} indexed record${docs.length === 1 ? "" : "s"}`);

    if (state.selectedId && !selectedStillVisible) {
      state.selectedId = null;
      showReaderEmpty();
    }
  }

  function showReaderEmpty() {
    el.reader.replaceChildren();
    const box = make("div", "reader-empty");
    const mark = make("div", "empty-mark");
    mark.append(document.createTextNode("S"), make("span", "", "1"));
    box.append(mark);
    box.append(make("div", "eyebrow", "DOCUMENT READER"));
    box.append(make("h2", "", "Knowledge should be navigable."));
    box.append(make("p", "", "Select a source document to read it here. Original files remain in their source locations."));
    box.append(make("div", "empty-rule"));
    const note = make("div", "reader-empty-note");
    note.append(make("span", "status-dot"));
    note.append(make("span", "", "Read-only · Local API · Source provenance retained"));
    box.append(note);
    el.reader.append(box);
  }

  function stripFrontmatter(markdown) {
    return markdown.replace(/^---\r?\n[\s\S]*?\r?\n---\s*(?:\r?\n|$)/, "");
  }

  function findLinkedDocument(target) {
    const needle = target.trim().toLowerCase();
    if (!needle) return null;
    return state.documents.find(doc => {
      const title = safeText(doc.title).toLowerCase();
      const path = safeText(doc.path).toLowerCase().replace(/\.md$/, "");
      const basename = path.split("/").pop();
      return title === needle || basename === needle || path === needle;
    }) || null;
  }

  function appendInline(parent, value) {
    const pattern = /(\[\[[^\]]+\]\]|`[^`]+`|\*\*.+?\*\*|\*.+?\*|\[[^\]]+\]\([^)]+\))/g;
    let last = 0;
    let match;

    while ((match = pattern.exec(value)) !== null) {
      if (match.index > last) {
        parent.append(document.createTextNode(value.slice(last, match.index)));
      }

      const token = match[0];

      if (token.startsWith("[[")) {
        const raw = token.slice(2, -2);
        const target = (raw.split("|")[0] || "").split("#")[0].trim();
        const label = raw.includes("|") ? raw.split("|").slice(1).join("|").trim() : target;
        const linked = findLinkedDocument(target);
        const button = make("button", `wiki-link${linked ? "" : " unresolved"}`, label || target);
        button.type = "button";
        if (linked) {
          button.title = `Open ${linked.title}`;
          button.addEventListener("click", () => openDocument(linked));
        } else {
          button.title = "Target is not present in the current index";
        }
        parent.append(button);
      } else if (token.startsWith("`")) {
        parent.append(make("code", "", token.slice(1, -1)));
      } else if (token.startsWith("**")) {
        parent.append(make("strong", "", token.slice(2, -2)));
      } else if (token.startsWith("*")) {
        parent.append(make("em", "", token.slice(1, -1)));
      } else {
        const parsed = token.match(/^\[([^\]]+)\]\(([^)]+)\)$/);
        if (!parsed) {
          parent.append(document.createTextNode(token));
        } else {
          const link = make("a", "", parsed[1]);
          const destination = parsed[2].trim();
          if (/^(https?:\/\/|mailto:)/i.test(destination)) {
            link.href = destination;
            link.target = "_blank";
            link.rel = "noopener noreferrer";
          } else {
            link.textContent = `${parsed[1]} (${destination})`;
            link.title = "Only external HTTP(S) and mail links are opened";
          }
          parent.append(link);
        }
      }
      last = pattern.lastIndex;
    }

    if (last < value.length) parent.append(document.createTextNode(value.slice(last)));
  }

  function appendParagraph(parent, lines) {
    const text = lines.join("\n").trim();
    if (!text) return;
    const paragraph = make("p");
    text.split("\n").forEach((line, index) => {
      if (index) paragraph.append(document.createElement("br"));
      appendInline(paragraph, line);
    });
    parent.append(paragraph);
  }

  function renderMarkdown(parent, markdown) {
    parent.replaceChildren();
    const lines = stripFrontmatter(markdown).replace(/\r\n/g, "\n").split("\n");
    let paragraph = [];
    let list = null;
    let codeLines = null;
    let codeLanguage = "";

    const flushParagraph = () => {
      appendParagraph(parent, paragraph);
      paragraph = [];
    };
    const flushList = () => {
      if (list) parent.append(list);
      list = null;
    };

    for (const line of lines) {
      const fence = line.match(/^\s*```([\w+-]*)\s*$/);
      if (fence) {
        flushParagraph();
        flushList();
        if (codeLines === null) {
          codeLines = [];
          codeLanguage = fence[1];
        } else {
          const pre = make("pre");
          const code = make("code");
          if (codeLanguage) code.className = `language-${codeLanguage}`;
          code.textContent = codeLines.join("\n");
          pre.append(code);
          parent.append(pre);
          codeLines = null;
          codeLanguage = "";
        }
        continue;
      }

      if (codeLines !== null) {
        codeLines.push(line);
        continue;
      }

      const heading = line.match(/^(#{1,6})\s+(.+)$/);
      if (heading) {
        flushParagraph();
        flushList();
        const level = heading[1].length;
        const title = heading[2].replace(/\s+#+\s*$/, "");
        const h = make(`h${level}`, "", title);
        h.id = `heading-${slugify(title)}`;
        parent.append(h);
        continue;
      }

      if (/^\s*(---+|\*\*\*+|___+)\s*$/.test(line)) {
        flushParagraph();
        flushList();
        parent.append(make("hr"));
        continue;
      }

      const listMatch = line.match(/^\s*(?:[-*+]|\d+[.)])\s+(.+)$/);
      if (listMatch) {
        flushParagraph();
        const ordered = /^\s*\d/.test(line);
        const tag = ordered ? "ol" : "ul";
        if (!list || list.tagName.toLowerCase() !== tag) {
          flushList();
          list = document.createElement(tag);
        }
        const item = make("li");
        appendInline(item, listMatch[1]);
        list.append(item);
        continue;
      }

      const quote = line.match(/^\s*>\s?(.*)$/);
      if (quote) {
        flushParagraph();
        flushList();
        const block = make("blockquote");
        appendInline(block, quote[1]);
        parent.append(block);
        continue;
      }

      if (!line.trim()) {
        flushParagraph();
        flushList();
        continue;
      }

      flushList();
      paragraph.push(line);
    }

    flushParagraph();
    flushList();

    if (codeLines !== null) {
      const pre = make("pre");
      const code = make("code");
      code.textContent = codeLines.join("\n");
      pre.append(code);
      parent.append(pre);
    }
  }

  function slugify(value) {
    return safeText(value).toLowerCase()
      .normalize("NFKD")
      .replace(/[\u0300-\u036f]/g, "")
      .replace(/[^a-z0-9]+/g, "-")
      .replace(/^-+|-+$/g, "") || "section";
  }

  async function openDocument(doc) {
    state.selectedId = doc.id;
    renderDocuments();
    el.reader.replaceChildren();

    const loading = make("div", "loading-state");
    loading.append(make("span", "spinner"));
    loading.append(document.createTextNode("Reading source document…"));
    el.reader.append(loading);

    const params = new URLSearchParams({ source: doc.source, path: doc.path });

    try {
      const data = await getJson(`${API.document}?${params.toString()}`);
      if (data.status !== "ok") throw new Error(data.error || "Document could not be read");

      el.reader.replaceChildren();
      const article = make("div", "reader-content");

      const top = make("div", "reader-topline");
      top.append(make("div", "reader-label", `${sourceLabel(doc.source).toUpperCase()} / SOURCE DOCUMENT`));
      top.append(make("span", "readonly-label", "READ ONLY"));
      article.append(top);
      article.append(make("h1", "", doc.title || doc.path));
      article.append(make("div", "reader-description", doc.path));

      const meta = make("div", "reader-meta");
      meta.append(make("span", "pill", `SOURCE · ${doc.source}`));
      if (doc.role) meta.append(make("span", "pill", `ROLE · ${doc.role}`));
      if (doc.doc_type) meta.append(make("span", "pill kind", `TYPE · ${doc.doc_type}`));
      if (doc.status) meta.append(make("span", "pill", `STATUS · ${doc.status}`));
      (doc.tags || []).slice(0, 10).filter(Boolean).forEach(tag => {
        meta.append(make("span", "pill", `#${tag}`));
      });
      article.append(meta);

      const actions = make("div", "reader-actions");
      const copyButton = make("button", "action-button", "Copy source path");
      copyButton.type = "button";
      copyButton.addEventListener("click", async () => {
        try {
          await navigator.clipboard.writeText(`${doc.source}/${doc.path}`);
          showToast("Source path copied");
        } catch {
          showToast("Clipboard access is unavailable in this browser context");
        }
      });
      actions.append(copyButton);
      article.append(actions);

      const body = make("div", "markdown-body");
      renderMarkdown(body, safeText(data.content));
      article.append(body);

      const tail = make("div", "reader-tail");
      tail.append(make("span", "", "SOURCE CONTENT · NOT MODIFIED"));
      tail.append(make("span", "", `${safeText(doc.size_bytes)} BYTES`));
      article.append(tail);

      el.reader.append(article);
      setText(el["breadcrumb-current"], doc.title || doc.path);
      if (window.innerWidth <= 760) {
        el.reader.scrollIntoView({ behavior: "smooth", block: "start" });
      }
    } catch (error) {
      el.reader.replaceChildren();
      const panel = make("div", "reader-error");
      panel.append(make("h2", "", "Document could not be opened"));
      panel.append(make("p", "", safeText(error.message)));
      panel.append(make("p", "", "The indexed entry remains visible. Verify the source path and Library API."));
      el.reader.append(panel);
      showToast("Document read failed");
    }
  }

  function bindEvents() {
    el.views.addEventListener("click", event => {
      const button = event.target.closest("[data-view]");
      if (!button) return;
      state.activeView = button.dataset.view;
      state.activeSource = null;
      renderNavigation();
      renderSources();
      renderDocuments();
    });

    el["search-input"].addEventListener("input", event => {
      state.query = event.target.value || "";
      renderDocuments();
    });

    el["clear-filter"].addEventListener("click", () => {
      state.activeSource = null;
      state.query = "";
      el["search-input"].value = "";
      renderSources();
      renderDocuments();
    });

    document.addEventListener("keydown", event => {
      const target = event.target;
      const typing = target instanceof HTMLInputElement ||
        target instanceof HTMLTextAreaElement ||
        target.isContentEditable;

      if (event.key === "/" && !typing && !event.ctrlKey && !event.metaKey && !event.altKey) {
        event.preventDefault();
        el["search-input"].focus();
      }
      if (event.key === "Escape" && target === el["search-input"]) {
        el["search-input"].value = "";
        state.query = "";
        renderDocuments();
        el["search-input"].blur();
      }
    });
  }

  async function start() {
    initElements();
    bindEvents();
    renderNavigation();

    try {
      const data = await getJson(API.index);
      if (!Array.isArray(data.documents)) {
        throw new Error("Library API did not return a documents array");
      }

      state.documents = data.documents;
      setText(el["index-status"], "INDEX AVAILABLE");
      setText(el["document-total"], `${state.documents.length} documents`);
      renderNavigation();
      renderSources();
      renderDocuments();
      showReaderEmpty();
    } catch (error) {
      setText(el["index-status"], "INDEX UNAVAILABLE");
      setText(el["document-total"], "0 documents");
      el["document-list"].replaceChildren();
      const panel = make("div", "empty-list");
      panel.append(make("strong", "", "Cannot connect to the Library API"));
      panel.append(make("p", "", `${error.message}. Check the local server and its /api/v1/library endpoint.`));
      el["document-list"].append(panel);
      setText(el["list-footer-text"], "Connection failed");
      showToast("Library index unavailable");
    }
  }

  document.addEventListener("DOMContentLoaded", start);
})();
