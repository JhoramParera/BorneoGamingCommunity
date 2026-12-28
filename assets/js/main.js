const DATA_PATH = "./data";

async function loadJson(file, fallback) {
  try {
    const response = await fetch(`${DATA_PATH}/${file}`, { cache: "no-store" });
    if (!response.ok) throw new Error(`Tidak dapat membaca ${file}`);
    return await response.json();
  } catch (error) {
    console.warn(error);
    return fallback;
  }
}

function renderGames(games) {
  const container = document.querySelector("#gameGrid");
  if (!container) return;
  if (!games.length) {
    container.innerHTML = '<div class="loading-card">Daftar game akan diumumkan.</div>';
    return;
  }
  container.innerHTML = games.map((game) => `
    <article class="game-card">
      <span class="game-code">${escapeHtml(game.code || "BGC GAME")}</span>
      <div><h3>${escapeHtml(game.name)}</h3><small>${escapeHtml(game.category || "COMMUNITY GAME")}</small></div>
    </article>
  `).join("");
}

function renderNews(items) {
  const container = document.querySelector("#newsList");
  if (!container) return;
  if (!items.length) {
    container.innerHTML = '<div class="empty-news"><span>✳</span><div><strong>Belum ada kabar terbaru.</strong><p>Update komunitas akan muncul di sini.</p></div></div>';
    return;
  }
  container.innerHTML = items
    .filter((item) => item.published !== false)
    .sort((a, b) => String(b.date || "").localeCompare(String(a.date || "")))
    .map((item) => `
      <article class="news-item">
        <time class="news-date">${escapeHtml(formatDate(item.date))}</time>
        <div><h3>${escapeHtml(item.title || "Update BGC")}</h3><p>${escapeHtml(item.summary || "")}</p></div>
      </article>
    `).join("");
}

function formatDate(value) {
  if (!value) return "INFO BGC";
  const date = new Date(`${value}T00:00:00`);
  if (Number.isNaN(date.getTime())) return value;
  return new Intl.DateTimeFormat("id-ID", { day: "numeric", month: "short", year: "numeric" }).format(date);
}

function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, (char) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[char]);
}

async function applySiteSettings() {
  const site = await loadJson("site.json", {});
  if (site.tagline) {
    const description = document.querySelector('meta[name="description"]');
    if (description) description.content = site.description || site.tagline;
  }
  const joinButton = document.querySelector("#joinButton");
  const contactHint = document.querySelector("#contactHint");
  const communityUrl = site.communityUrl || "";
  if (communityUrl && joinButton) {
    joinButton.href = communityUrl;
    joinButton.target = "_blank";
    joinButton.rel = "noopener noreferrer";
    if (contactHint) contactHint.textContent = "Terhubung melalui kanal komunitas resmi BGC.";
  }
}

function setupNavigation() {
  const toggle = document.querySelector("#menuToggle");
  const nav = document.querySelector("#mainNav");
  if (toggle && nav) {
    toggle.addEventListener("click", () => {
      const isOpen = nav.classList.toggle("open");
      toggle.setAttribute("aria-expanded", String(isOpen));
    });
    nav.querySelectorAll("a").forEach((link) => link.addEventListener("click", () => {
      nav.classList.remove("open");
      toggle.setAttribute("aria-expanded", "false");
    }));
  }

  const links = [...document.querySelectorAll(".nav-link")];
  const sections = links.map((link) => document.querySelector(link.getAttribute("href"))).filter(Boolean);
  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          links.forEach((link) => link.classList.toggle("active", link.getAttribute("href") === `#${entry.target.id}`));
        }
      });
    }, { rootMargin: "-35% 0px -55% 0px" });
    sections.forEach((section) => observer.observe(section));
  }
}

async function initBGC() {
  const [games, news] = await Promise.all([
    loadJson("games.json", []),
    loadJson("news.json", [])
  ]);
  renderGames(games);
  renderNews(news);
  applySiteSettings();
  setupNavigation();
  const year = document.querySelector("#year");
  if (year) year.textContent = new Date().getFullYear();
}

document.addEventListener("DOMContentLoaded", initBGC);