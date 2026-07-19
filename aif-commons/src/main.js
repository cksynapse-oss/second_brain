// AIF Commons — Main Entry Point
// Bootstraps the app: loads ontology, books, wires modules and events.

import { state, loadState, emit, on } from './state.js';
import { fetchOntology } from './fetcher/ontology.js';
import { initGraph, navigateToConcept, filterByChapterConcepts } from './modules/graph/renderer.js';
import { initBookClub } from './modules/bookclub/index.js';
import { initRetrieval, renderQueue } from './modules/retrieval/index.js';
import namjoshiData from './data/books/namjoshi-2026/chapters.json';
import ppfData from './data/books/parr-pezzulo-friston-2022/chapters.json';

// ── Wait for DOM before doing anything ────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  loadState();
  boot().catch(err => {
    console.error('[AIF Commons] Boot failed:', err);
    const s = document.getElementById('graph-status');
    if (s) s.textContent = 'Failed to load. Check console.';
  });
});

// ── Load all book data (static JSON imports, handled by Vite) ────────────────
async function loadBooks() {
  const books = [
    ...(Array.isArray(namjoshiData) ? namjoshiData : [namjoshiData]),
    ...(Array.isArray(ppfData) ? ppfData : [ppfData]),
  ];
  window.__aifBooksData = books;
  return books;
}

// ── Main bootstrap ────────────────────────────────────────────────────────────
async function boot() {
  const [ontology] = await Promise.all([
    fetchOntology(),
    loadBooks(),
  ]);

  state.nodes = ontology.nodes;
  state.links = ontology.links;
  state.ontologyLoaded = true;

  const graphCanvas = document.getElementById('graph-canvas');
  if (graphCanvas) initGraph(graphCanvas);

  initBookClub();
  initRetrieval();

  setupModuleTabs();
  setupOmniSearch();
  setupCreditsModal();
  setupGlobalKeyboard();
  setupCrossModuleEvents();

  const status = document.getElementById('graph-status');
  if (status) status.textContent = `${state.nodes.length} concepts · ${state.links.length} connections`;
}

// ── Module tab switching ──────────────────────────────────────────────────────
function setupModuleTabs() {
  document.querySelectorAll('.module-tab').forEach(tab => {
    tab.addEventListener('click', () => switchModule(tab.dataset.module));
  });
}

function switchModule(mod) {
  state.activeModule = mod;

  document.querySelectorAll('.module-tab').forEach(t => {
    t.classList.toggle('active', t.dataset.module === mod);
    t.setAttribute('aria-selected', String(t.dataset.module === mod));
  });

  document.querySelectorAll('.module-view').forEach(view => {
    view.classList.toggle('active', view.dataset.module === mod);
  });

  if (mod === 'retrieval') renderQueue();
}

// ── Omni-search ───────────────────────────────────────────────────────────────
function setupOmniSearch() {
  const overlay = document.getElementById('omni-overlay');
  const input = document.getElementById('omni-input');
  const results = document.getElementById('omni-results');

  document.getElementById('omni-btn')?.addEventListener('click', openOmni);
  overlay?.addEventListener('click', e => { if (e.target === overlay) closeOmni(); });

  input?.addEventListener('input', () => renderOmniResults(input.value));
  input?.addEventListener('keydown', e => {
    if (e.key === 'Escape') { closeOmni(); return; }
    if (e.key === 'Enter') {
      results?.querySelector('.omni-result.focused')?.click();
      return;
    }
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      navigateOmni(e.key === 'ArrowDown' ? 1 : -1);
      e.preventDefault();
    }
  });
}

function openOmni() {
  state.omniSearchOpen = true;
  document.getElementById('omni-overlay')?.classList.add('active');
  const input = document.getElementById('omni-input');
  if (input) { input.value = ''; input.focus(); }
  renderOmniResults('');
}

function closeOmni() {
  state.omniSearchOpen = false;
  document.getElementById('omni-overlay')?.classList.remove('active');
}

function renderOmniResults(query) {
  const results = document.getElementById('omni-results');
  if (!results) return;

  const q = query.toLowerCase().trim();
  const matches = state.nodes
    .filter(n => !q || n.id.toLowerCase().includes(q))
    .sort((a, b) => {
      if (!q) return 0;
      const ai = a.id.toLowerCase().indexOf(q);
      const bi = b.id.toLowerCase().indexOf(q);
      if (ai !== bi) return ai - bi;
      return a.id.localeCompare(b.id);
    })
    .slice(0, 10);

  if (matches.length === 0) {
    results.innerHTML = '<div id="omni-empty">No concepts found</div>';
    return;
  }

  const catLabels = { fep: 'Core/FEP', mdp: 'MDP', dem: 'DEM', bio: 'Bio' };
  const catColors = { fep: '#D97706', mdp: '#B45309', dem: '#4B5563', bio: '#059669' };

  results.innerHTML = matches.map((n, i) => `
    <div class="omni-result ${i === 0 ? 'focused' : ''}" data-id="${escHtml(n.id)}" role="option" tabindex="-1">
      <span class="omni-result-name">${highlightMatch(n.id, q)}</span>
      <span class="omni-result-cat" style="color:${catColors[n.category]};border-color:${catColors[n.category]}">
        ${catLabels[n.category] || n.category}
      </span>
    </div>
  `).join('');

  results.querySelectorAll('.omni-result').forEach(el => {
    el.addEventListener('click', () => {
      closeOmni();
      switchModule('graph');
      navigateToConcept(el.dataset.id);
    });
  });
}

function navigateOmni(dir) {
  const results = document.getElementById('omni-results');
  const items = results ? [...results.querySelectorAll('.omni-result')] : [];
  if (!items.length) return;
  const idx = items.findIndex(el => el.classList.contains('focused'));
  items[Math.max(0, idx)]?.classList.remove('focused');
  const next = Math.max(0, Math.min(items.length - 1, idx + dir));
  items[next].classList.add('focused');
  items[next].scrollIntoView({ block: 'nearest' });
}

function highlightMatch(text, query) {
  if (!query) return escHtml(text);
  const i = text.toLowerCase().indexOf(query.toLowerCase());
  if (i === -1) return escHtml(text);
  return (
    escHtml(text.slice(0, i)) +
    `<mark style="background:var(--amber);color:var(--canvas);border-radius:1px">${escHtml(text.slice(i, i + query.length))}</mark>` +
    escHtml(text.slice(i + query.length))
  );
}

// ── Credits modal ─────────────────────────────────────────────────────────────
function setupCreditsModal() {
  const modal = document.getElementById('credits-modal');
  document.getElementById('credits-btn')?.addEventListener('click', () => modal?.classList.add('active'));
  document.getElementById('credits-close-btn')?.addEventListener('click', () => modal?.classList.remove('active'));
  modal?.addEventListener('click', e => { if (e.target === modal) modal.classList.remove('active'); });
}

// ── Global keyboard shortcuts ─────────────────────────────────────────────────
function setupGlobalKeyboard() {
  document.addEventListener('keydown', e => {
    if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
      e.preventDefault();
      state.omniSearchOpen ? closeOmni() : openOmni();
    }
    if (e.key === 'Escape') {
      closeOmni();
      document.getElementById('credits-modal')?.classList.remove('active');
    }
    if (!e.metaKey && !e.ctrlKey && !e.altKey && document.activeElement?.tagName !== 'INPUT') {
      if (e.key === '1') switchModule('graph');
      if (e.key === '2') switchModule('bookclub');
      if (e.key === '3') switchModule('retrieval');
    }
  });
}

// ── Cross-module events ───────────────────────────────────────────────────────
function setupCrossModuleEvents() {
  on('navigate-concept', id => {
    switchModule('graph');
    navigateToConcept(id);
  });

  on('request-chapter-filter', () => {
    const allBooks = window.__aifBooksData || [];
    for (const book of allBooks) {
      const completed = state.completedChapters[book.book] || [];
      if (completed.length) {
        const lastChapter = Math.max(...completed);
        const ch = (book.chapters || []).find(c => c.index === lastChapter);
        if (ch) { filterByChapterConcepts(ch.concepts || []); break; }
      }
    }
  });

  on('recall-started', ({ conceptIds }) => {
    const rg = document.getElementById('recall-graph');
    if (rg) {
      rg.innerHTML = `
        <div style="height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;color:var(--text-muted);font-family:var(--font-mono);font-size:0.78rem;padding:24px;text-align:center">
          <div style="font-size:2.5rem;color:var(--amber)">◈</div>
          <div style="color:var(--text-secondary);font-family:var(--font-display);font-size:1rem">${conceptIds.length} concepts in session</div>
          <div style="font-size:0.7rem;opacity:0.5">Work through each card in the panel →</div>
        </div>
      `;
    }
  });
}

// ── Utility ───────────────────────────────────────────────────────────────────
function escHtml(s) {
  return String(s || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}
