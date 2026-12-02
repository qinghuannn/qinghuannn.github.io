(function () {
  "use strict";

  const DATA = window.SITE_DATA;
  if (!DATA) return;

  const INITIAL_SELECTED_COUNT = 6;

  const state = {
    pubMode: "selected", // "selected" | "all"
    topic: "all",
    selectedExpanded: false,
  };

  /* ------------------------------------------------------------------------
     Helpers
     ------------------------------------------------------------------------ */
  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  let toastTimer = null;
  function showToast(msg) {
    const el = document.getElementById("toast");
    if (!el) return;
    el.textContent = msg;
    el.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove("show"), 2000);
  }

  async function copyToClipboard(text, successMsg) {
    try {
      await navigator.clipboard.writeText(text);
      showToast(successMsg);
    } catch {
      const ta = document.createElement("textarea");
      ta.value = text;
      ta.style.position = "fixed";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.select();
      document.execCommand("copy");
      document.body.removeChild(ta);
      showToast(successMsg);
    }
  }

  function formatAuthor(authorStr) {
    const match = authorStr.match(/^([^†*]+)([†*]*)$/);
    const rawName = match ? match[1].trim() : authorStr;
    const markers = match ? match[2] : "";

    if (rawName.toLowerCase() === "ling-an zeng") {
      return `<span class="author-self">${escapeHtml(rawName)}${escapeHtml(markers)}</span>`;
    }

    const url = DATA.collaborators && DATA.collaborators[rawName];
    if (url) {
      return `<a href="${escapeHtml(url)}" target="_blank" rel="noopener">${escapeHtml(rawName)}</a>${escapeHtml(markers)}`;
    }
    return `${escapeHtml(rawName)}${escapeHtml(markers)}`;
  }

  function getSelfRoleLabel(authors) {
    for (let i = 0; i < authors.length; i++) {
      const a = authors[i];
      if (a.toLowerCase().startsWith("ling-an zeng")) {
        const isFirst = i === 0 || a.includes("†");
        const isCorr = a.includes("*");
        if (isFirst && isCorr) return "First & Corresponding";
        if (i === 0 && a.includes("†")) return "Co-First Author";
        if (i === 0) return "First Author";
        if (a.includes("†")) return "Co-First Author";
        if (isCorr) return "Corresponding Author";
        return "";
      }
    }
    return "";
  }

  /* ------------------------------------------------------------------------
     Render Hero, Bio, Timeline, Services, Awards
     ------------------------------------------------------------------------ */
  function renderProfile() {
    const p = DATA.profile;

    const linksEl = document.getElementById("profileLinks");
    linksEl.innerHTML = `
      <div class="email-pill-group">
        <a class="email-pill-main" href="mailto:${escapeHtml(p.email)}">
          <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/></svg>
          <span>${escapeHtml(p.email)}</span>
        </a>
        <button type="button" class="email-copy-btn" id="copyEmailBtn" aria-label="Copy email address" title="Copy email address">
          <svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="9" y="9" width="13" height="13" rx="2" ry="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>
        </button>
      </div>
      <a class="hero-link-btn" href="${escapeHtml(p.scholarUrl)}" target="_blank" rel="noopener">
        <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 10v6M2 10l10-5 10 5-10 5z"/><path d="M6 12v5c3 3 9 3 12 0v-5"/></svg>
        <span>Google Scholar</span>
      </a>
      <a class="hero-link-btn" href="${escapeHtml(p.cvUrl)}" target="_blank" rel="noopener">
        <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>
        <span>CV</span>
      </a>
    `;

    document.getElementById("copyEmailBtn").addEventListener("click", () => {
      copyToClipboard(p.email, "Email copied to clipboard");
    });

    const tagsEl = document.getElementById("researchTags");
    tagsEl.innerHTML = p.researchTags
      .map((tag, idx) => `<span class="research-tag ${idx < 2 ? "primary" : ""}">${escapeHtml(tag)}</span>`)
      .join("");

    const bioEl = document.getElementById("bioContent");
    const bioHtml = p.bio.map((para) => `<p>${para}</p>`).join("");
    const hiringHtml = p.hiringNotice ? `<div class="hiring-callout">${p.hiringNotice}</div>` : "";
    bioEl.innerHTML = bioHtml + hiringHtml;
  }

  function renderTimeline() {
    const el = document.getElementById("timelineList");
    el.innerHTML = DATA.timeline
      .map(
        (item) => `
        <li class="timeline-item">
          <div class="timeline-period">${escapeHtml(item.period)}</div>
          <div class="timeline-main">
            <div><span class="timeline-title">${escapeHtml(item.title)}</span>, <span class="timeline-org">${escapeHtml(item.org)}</span></div>
            ${item.detail ? `<div class="timeline-detail">${escapeHtml(item.detail)}</div>` : ""}
          </div>
        </li>
      `
      )
      .join("");
  }

  function renderServicesAndAwards() {
    document.getElementById("journalReviewers").innerHTML = DATA.services.journals
      .map((j) => `<li>${escapeHtml(j)}</li>`)
      .join("");

    document.getElementById("conferenceReviewers").innerHTML = DATA.services.conferences
      .map((c) => `<span class="venue-chip">${escapeHtml(c)}</span>`)
      .join("");

    document.getElementById("awardsList").innerHTML = DATA.awards
      .map(
        (a) => `
        <li class="award-item">
          <span class="award-year">${escapeHtml(a.year)}</span>
          <span>${escapeHtml(a.title)}</span>
        </li>
      `
      )
      .join("");
  }

  /* ------------------------------------------------------------------------
     Render News (Scrollable Box with Soft Bottom Fade)
     ------------------------------------------------------------------------ */
  function renderNews() {
    const listEl = document.getElementById("newsList");
    const shellEl = document.getElementById("newsScrollShell");

    listEl.innerHTML = DATA.news
      .map(
        (item) => `
        <li class="news-item">
          <span class="news-date">${escapeHtml(item.date)}</span>
          <span class="news-text">${item.text}</span>
        </li>
      `
      )
      .join("");

    const syncFade = () => {
      const atBottom = listEl.scrollTop + listEl.clientHeight >= listEl.scrollHeight - 4;
      shellEl.classList.toggle("at-bottom", atBottom);
    };
    listEl.addEventListener("scroll", syncFade, { passive: true });
    requestAnimationFrame(syncFade);
  }

  /* ------------------------------------------------------------------------
     Render Publications (Selected + Fold / All by Year / Topic Filter / BibTeX)
     ------------------------------------------------------------------------ */
  function renderTopicFilters() {
    const pool =
      state.pubMode === "selected"
        ? DATA.publications.filter((p) => p.selected)
        : DATA.publications;

    const el = document.getElementById("topicFilters");
    el.innerHTML = DATA.topics
      .map((t) => {
        const count =
          t.id === "all"
            ? pool.length
            : pool.filter((p) => p.topic === t.id).length;
        if (t.id !== "all" && count === 0) return "";
        return `
          <button type="button" class="topic-btn ${state.topic === t.id ? "active" : ""}" data-topic="${escapeHtml(t.id)}">
            ${escapeHtml(t.label)} (${count})
          </button>
        `;
      })
      .join("");

    el.querySelectorAll(".topic-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.topic = btn.getAttribute("data-topic");
        renderTopicFilters();
        renderPublications();
      });
    });
  }

  function renderActionButtons(pub) {
    const btns = [];
    if (pub.links.paper) {
      btns.push(`<a class="pub-link" href="${escapeHtml(pub.links.paper)}" target="_blank" rel="noopener">Paper ↗</a>`);
    }
    if (pub.links.project) {
      btns.push(`<a class="pub-link" href="${escapeHtml(pub.links.project)}" target="_blank" rel="noopener">Project ↗</a>`);
    }
    if (pub.links.code) {
      btns.push(`<a class="pub-link" href="${escapeHtml(pub.links.code)}" target="_blank" rel="noopener">Code ↗</a>`);
    }
    if (pub.bibtex) {
      btns.push(`<button type="button" class="pub-link" data-bibtex-id="${escapeHtml(pub.id)}">BibTeX</button>`);
    }
    return btns.join("");
  }

  function renderSelectedCard(pub) {
    const primaryUrl = pub.links.paper || pub.links.project || pub.links.code || "#";
    const roleLabel = getSelfRoleLabel(pub.authors);
    const authorsHtml = pub.authors.map(formatAuthor).join(", ");

    return `
      <article class="pub-card">
        <button type="button" class="pub-thumb-btn" data-lightbox-src="${escapeHtml(pub.image || "")}" data-lightbox-caption="${escapeHtml(pub.shortName + " — " + pub.title)}" aria-label="Zoom figure for ${escapeHtml(pub.shortName)}">
          <img src="${escapeHtml(pub.image)}" alt="${escapeHtml(pub.shortName)} overview figure" loading="lazy">
        </button>
        <div class="pub-body">
          <div class="pub-meta-row">
            <span class="venue-badge ${escapeHtml(pub.venueType)}">${escapeHtml(pub.venueShort)}</span>
            ${roleLabel ? `<span class="role-badge">${escapeHtml(roleLabel)}</span>` : ""}
          </div>
          <h3 class="pub-title">
            <a href="${escapeHtml(primaryUrl)}" target="_blank" rel="noopener">${escapeHtml(pub.title)}</a>
          </h3>
          <p class="pub-authors">${authorsHtml}</p>
          ${pub.tldr ? `<p class="pub-tldr">${escapeHtml(pub.tldr)}</p>` : ""}
          <div class="pub-actions">${renderActionButtons(pub)}</div>
        </div>
      </article>
    `;
  }

  function renderCompactItem(pub) {
    const primaryUrl = pub.links.paper || pub.links.project || pub.links.code || "#";
    const roleLabel = getSelfRoleLabel(pub.authors);
    const authorsHtml = pub.authors.map(formatAuthor).join(", ");

    return `
      <article class="pub-compact">
        <div class="pub-meta-row">
          <span class="venue-badge ${escapeHtml(pub.venueType)}">${escapeHtml(pub.venueShort)}</span>
          ${roleLabel ? `<span class="role-badge">${escapeHtml(roleLabel)}</span>` : ""}
        </div>
        <h3 class="pub-title">
          <a href="${escapeHtml(primaryUrl)}" target="_blank" rel="noopener">${escapeHtml(pub.title)}</a>
        </h3>
        <p class="pub-authors">${authorsHtml}</p>
        <div class="pub-actions">${renderActionButtons(pub)}</div>
      </article>
    `;
  }

  function renderPublications() {
    const listEl = document.getElementById("pubList");
    const expandWrap = document.getElementById("pubExpandWrap");

    const selectedAll = DATA.publications.filter((p) => p.selected);
    document.getElementById("selectedCount").textContent = String(selectedAll.length);
    document.getElementById("allCount").textContent = String(DATA.publications.length);

    if (state.pubMode === "selected" && state.topic === "all") {
      const visible = state.selectedExpanded
        ? selectedAll
        : selectedAll.slice(0, INITIAL_SELECTED_COUNT);

      listEl.innerHTML = visible.map(renderSelectedCard).join("");

      if (selectedAll.length > INITIAL_SELECTED_COUNT) {
        const remaining = selectedAll.length - INITIAL_SELECTED_COUNT;
        expandWrap.innerHTML = `
          <button type="button" class="btn-ghost" id="toggleSelectedBtn">
            ${
              state.selectedExpanded
                ? "Collapse selected papers ↑"
                : `Show all ${selectedAll.length} selected papers (+${remaining} more) ↓`
            }
          </button>
        `;
        document.getElementById("toggleSelectedBtn").addEventListener("click", () => {
          state.selectedExpanded = !state.selectedExpanded;
          renderPublications();
        });
      } else {
        expandWrap.innerHTML = "";
      }
    } else if (state.pubMode === "selected" && state.topic !== "all") {
      const filtered = selectedAll.filter((p) => p.topic === state.topic);
      listEl.innerHTML = filtered.map(renderSelectedCard).join("");
      expandWrap.innerHTML = "";
    } else {
      // All publications mode -> grouped by year for fast scanning
      const filtered =
        state.topic === "all"
          ? DATA.publications
          : DATA.publications.filter((p) => p.topic === state.topic);

      const byYear = new Map();
      filtered.forEach((p) => {
        if (!byYear.has(p.year)) byYear.set(p.year, []);
        byYear.get(p.year).push(p);
      });

      const years = Array.from(byYear.keys()).sort((a, b) => b - a);
      listEl.innerHTML = years
        .map(
          (year) => `
          <div class="year-group">
            <h3 class="year-heading">${year}</h3>
            ${byYear.get(year).map(renderCompactItem).join("")}
          </div>
        `
        )
        .join("");
      expandWrap.innerHTML = "";
    }

    bindPublicationInteractions();
  }

  function bindPublicationInteractions() {
    document.querySelectorAll("[data-bibtex-id]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const id = btn.getAttribute("data-bibtex-id");
        const pub = DATA.publications.find((p) => p.id === id);
        if (pub) openBibtexModal(pub);
      });
    });

    document.querySelectorAll("[data-lightbox-src]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const src = btn.getAttribute("data-lightbox-src");
        const caption = btn.getAttribute("data-lightbox-caption");
        if (src) openLightbox(src, caption);
      });
    });
  }

  function syncModeButtons() {
    const selBtn = document.getElementById("modeSelectedBtn");
    const allBtn = document.getElementById("modeAllBtn");
    const isSel = state.pubMode === "selected";
    selBtn.classList.toggle("active", isSel);
    selBtn.setAttribute("aria-selected", String(isSel));
    allBtn.classList.toggle("active", !isSel);
    allBtn.setAttribute("aria-selected", String(!isSel));
  }

  /* ------------------------------------------------------------------------
     Modals: BibTeX & Image Lightbox
     ------------------------------------------------------------------------ */
  let currentBibtex = "";

  function openBibtexModal(pub) {
    const modal = document.getElementById("bibtexModal");
    document.getElementById("bibtexModalTitle").textContent = `BibTeX — ${pub.shortName}`;
    currentBibtex = pub.bibtex;
    document.getElementById("bibtexCode").textContent = currentBibtex;
    modal.hidden = false;
  }

  function closeBibtexModal() {
    document.getElementById("bibtexModal").hidden = true;
  }

  function openLightbox(src, caption) {
    const modal = document.getElementById("lightboxModal");
    document.getElementById("lightboxImg").src = src;
    document.getElementById("lightboxImg").alt = caption;
    document.getElementById("lightboxCaption").textContent = caption;
    modal.hidden = false;
  }

  function closeLightbox() {
    document.getElementById("lightboxModal").hidden = true;
  }

  /* ------------------------------------------------------------------------
     Theme, Navigation & Init
     ------------------------------------------------------------------------ */
  function initTheme() {
    const btn = document.getElementById("themeToggle");
    btn.addEventListener("click", () => {
      const isDark = document.documentElement.getAttribute("data-theme") === "dark";
      const next = isDark ? "light" : "dark";
      if (next === "dark") {
        document.documentElement.setAttribute("data-theme", "dark");
      } else {
        document.documentElement.removeAttribute("data-theme");
      }
      try {
        localStorage.setItem("theme", next);
      } catch (e) {}
    });
  }

  function initNav() {
    const menuBtn = document.getElementById("mobileMenuBtn");
    const nav = document.getElementById("siteNav");

    menuBtn.addEventListener("click", () => {
      const open = nav.classList.toggle("open");
      menuBtn.setAttribute("aria-expanded", String(open));
    });

    nav.querySelectorAll("a").forEach((link) => {
      link.addEventListener("click", () => {
        nav.classList.remove("open");
        menuBtn.setAttribute("aria-expanded", "false");
      });
    });

    // Touch tap toggle for avatar hover easter egg on mobile
    const avatarWrap = document.getElementById("avatarWrap");
    avatarWrap.addEventListener("click", () => {
      avatarWrap.classList.toggle("is-flipped");
    });
  }

  function initControls() {
    document.getElementById("modeSelectedBtn").addEventListener("click", () => {
      state.pubMode = "selected";
      state.topic = "all";
      syncModeButtons();
      renderTopicFilters();
      renderPublications();
    });

    document.getElementById("modeAllBtn").addEventListener("click", () => {
      state.pubMode = "all";
      syncModeButtons();
      renderTopicFilters();
      renderPublications();
    });

    document.getElementById("bibtexCloseBtn").addEventListener("click", closeBibtexModal);
    document.getElementById("bibtexModal").addEventListener("click", (e) => {
      if (e.target.id === "bibtexModal") closeBibtexModal();
    });
    document.getElementById("copyBibtexBtn").addEventListener("click", () => {
      copyToClipboard(currentBibtex, "BibTeX copied to clipboard");
    });

    document.getElementById("lightboxCloseBtn").addEventListener("click", closeLightbox);
    document.getElementById("lightboxModal").addEventListener("click", (e) => {
      if (e.target.id === "lightboxModal") closeLightbox();
    });

    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        closeBibtexModal();
        closeLightbox();
      }
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    renderProfile();
    renderNews();
    renderTopicFilters();
    renderPublications();
    renderTimeline();
    renderServicesAndAwards();
    initTheme();
    initNav();
    initControls();
  });
})();
