const DATA_PATH = "./data";
const POINTS = {
  offline: { 1: 10, 2: 5, 3: 3, 4: 2, 5: 1, 6: 1, 7: 1, 8: 1 },
  fast: { 1: 5, 2: 3, 3: 2, 4: 1 }
};

async function loadJson(file, fallback) {
  try {
    const response = await fetch(`${DATA_PATH}/${file}`, { cache: "no-store" });
    if (!response.ok) throw new Error(`Tidak dapat membaca ${file}`);
    return await response.json();
  } catch (error) { console.warn(error); return fallback; }
}
function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, char => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[char]);
}
function renderGames(games) {
  const container = document.querySelector("#gameGrid");
  if (!container) return;
  container.innerHTML = games.length ? games.map(game => `
    <article class="game-card"><span class="game-code">${escapeHtml(game.code)}</span>
      <div><h3>${escapeHtml(game.name)}</h3><small>${escapeHtml(game.category || "COMMUNITY GAME")}</small></div>
    </article>`).join("") : '<div class="loading-card">Daftar game akan diumumkan.</div>';
}
function formatDate(value) {
  if (!value) return "INFO BGC";
  const date = new Date(`${value}T00:00:00`);
  if (Number.isNaN(date.getTime())) return value;
  return new Intl.DateTimeFormat("id-ID", {day:"numeric",month:"short",year:"numeric"}).format(date);
}
function renderNews(items) {
  const container = document.querySelector("#newsList");
  if (!container) return;
  const published = items.filter(item => item.published !== false)
    .sort((a,b) => String(b.date || "").localeCompare(String(a.date || "")));
  container.innerHTML = published.length ? published.map(item => `
    <article class="news-item"><time class="news-date">${escapeHtml(formatDate(item.date))}</time>
      <div><h3>${escapeHtml(item.title || "Update BGC")}</h3><p>${escapeHtml(item.summary || "")}</p></div>
    </article>`).join("") : '<div class="empty-news"><span>✳</span><div><strong>Belum ada kabar terbaru.</strong><p>Update komunitas akan muncul di sini.</p></div></div>';
}
function calculateRankings(results, gameCode, pointRules = POINTS) {
  const teams = new Map(), players = new Map();
  results.filter(result => result.verified === true && result.gameCode === gameCode).forEach(result => {
    const placement = Number(result.placement);
    const points = Number((pointRules[result.eventType] || {})[placement] || 0);
    if (!points) return;
    const team = String(result.team || "").trim();
    if (team) teams.set(team, (teams.get(team) || 0) + points);
    (Array.isArray(result.players) ? result.players : []).forEach(name => {
      const player = String(name || "").trim();
      if (player) players.set(player, (players.get(player) || 0) + points);
    });
  });
  const sort = map => [...map.entries()].map(([name,points]) => ({name,points}))
    .sort((a,b) => b.points-a.points || a.name.localeCompare(b.name,"id"));
  return {teams:sort(teams),players:sort(players)};
}
function rankingRows(items, emptyText) {
  if (!items.length) return `<tr><td colspan="3" class="ranking-empty">${emptyText}</td></tr>`;
  return items.map((item,index) => `<tr><td><span class="rank-number ${index<3?"top-rank":""}">${String(index+1).padStart(2,"0")}</span></td><td class="rank-name">${escapeHtml(item.name)}</td><td class="rank-points">${item.points}<small> PTS</small></td></tr>`).join("");
}
function renderPointRule(containerId, rules) {
  const container = document.querySelector(containerId);
  if (!container) return;
  const entries = Object.entries(rules || {})
    .map(([place, points]) => ({ place:Number(place), points:Number(points) }))
    .filter(item => Number.isFinite(item.place) && item.points > 0)
    .sort((a,b) => a.place-b.place);
  const groups = [];
  entries.forEach(item => {
    const last = groups[groups.length - 1];
    if (last && item.points === last.points && item.place === last.end + 1) last.end = item.place;
    else groups.push({ start:item.place, end:item.place, points:item.points });
  });
  container.innerHTML = groups.length ? groups.map(group => {
    const label = group.start === group.end ? `#${group.start}` : `#${group.start}–${group.end}`;
    return `<span><b>${label}</b> ${group.points}</span>`;
  }).join("") : '<span>Belum ditentukan</span>';
}
function setupRankings(resultData) {
  const results = Array.isArray(resultData) ? resultData : (Array.isArray(resultData?.results) ? resultData.results : []);
  const pointRules = resultData?.pointRules || POINTS;
  renderPointRule("#offlineRulePoints", pointRules.offline);
  renderPointRule("#fastRulePoints", pointRules.fast);
  const tabs = [...document.querySelectorAll("[data-ranking-game]")];
  const current = document.querySelector("#rankingCurrent");
  const render = gameCode => {
    const ranking = calculateRankings(results, gameCode, pointRules);
    const teamTable = document.querySelector("#teamRanking");
    const playerTable = document.querySelector("#playerRanking");
    if (teamTable) teamTable.innerHTML = rankingRows(ranking.teams,"Belum ada hasil tim terverifikasi untuk game ini.");
    if (playerTable) playerTable.innerHTML = rankingRows(ranking.players,"Belum ada hasil pemain terverifikasi untuk game ini.");
    tabs.forEach(tab => {
      const active = tab.dataset.rankingGame === gameCode;
      tab.classList.toggle("active",active);
      tab.setAttribute("aria-pressed",String(active));
    });
    if (current) current.textContent = `Menampilkan rating ${gameCode === "MLBB" ? "Mobile Legends" : "Magic Chess"} · ${ranking.teams.length} tim · ${ranking.players.length} pemain`;
  };
  tabs.forEach(tab => tab.addEventListener("click",() => render(tab.dataset.rankingGame)));
  render("MLBB");
}
async function applySiteSettings() {
  const site = await loadJson("site.json",{});
  if (site.tagline) {
    const description = document.querySelector('meta[name="description"]');
    if (description) description.content = site.description || site.tagline;
  }
  const joinButton = document.querySelector("#joinButton");
  const contactHint = document.querySelector("#contactHint");
  if (site.communityUrl && joinButton) {
    joinButton.href = site.communityUrl; joinButton.target = "_blank";
    joinButton.rel = "noopener noreferrer";
    if (contactHint) contactHint.textContent = "Terhubung melalui kanal komunitas resmi BGC.";
  }
}
function setupNavigation() {
  const toggle = document.querySelector("#menuToggle"), nav = document.querySelector("#mainNav");
  if (toggle && nav) {
    toggle.addEventListener("click",() => {
      const open = nav.classList.toggle("open");
      toggle.setAttribute("aria-expanded",String(open));
    });
    nav.querySelectorAll("a").forEach(link => link.addEventListener("click",() => {
      nav.classList.remove("open"); toggle.setAttribute("aria-expanded","false");
    }));
  }
  document.querySelectorAll('a[href^="#"]').forEach(link => {
    link.addEventListener("click",event => {
      const target = document.querySelector(link.getAttribute("href"));
      if (!target) return;
      event.preventDefault();
      target.scrollIntoView({behavior:"smooth",block:"start"});
      history.replaceState(null,"",link.getAttribute("href"));
    });
  });
  const links = [...document.querySelectorAll(".nav-link")];
  const sections = links.map(link => document.querySelector(link.getAttribute("href"))).filter(Boolean);
  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver(entries => entries.forEach(entry => {
      if (entry.isIntersecting) links.forEach(link =>
        link.classList.toggle("active",link.getAttribute("href") === `#${entry.target.id}`));
    }),{rootMargin:"-35% 0px -55% 0px"});
    sections.forEach(section => observer.observe(section));
  }
}
async function initBGC() {
  const [games,news,resultData] = await Promise.all([
    loadJson("games.json",[]),loadJson("news.json",[]),loadJson("results.json",{})
  ]);
  renderGames(Array.isArray(games)?games:[]);
  renderNews(Array.isArray(news)?news:[]);
  setupRankings(Array.isArray(resultData)?resultData:(resultData.results || []));
  applySiteSettings(); setupNavigation();
  const year = document.querySelector("#year");
  if (year) year.textContent = new Date().getFullYear();
}
document.addEventListener("DOMContentLoaded",initBGC);