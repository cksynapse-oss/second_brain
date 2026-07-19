// AIF Commons — Shared State
// Single source of truth for all three modules.

export const state = {
  // Ontology data
  nodes: [],
  links: [],
  ontologyLoaded: false,
  lastFetched: null,

  // Graph interaction
  activeConceptId: null,
  pinnedNodes: new Set(),
  filterMode: 'browse',       // 'browse' | 'chapter' | 'recall'
  highlightedIds: new Set(),  // concept IDs to keep bright; rest dimmed

  // Book Club
  activeBookSlug: null,
  completedChapters: {},      // { 'namjoshi-2026': [1, 3, 5] }

  // Retrieval
  queue: [],                  // loaded from localStorage on init
  activeSession: null,        // { bookSlug, chapter, cards, currentIndex, scores }

  // UI
  activeModule: 'graph',      // 'graph' | 'bookclub' | 'retrieval'
  omniSearchOpen: false,
};

// Persist retrieval queue + completed chapters to localStorage
export function saveState() {
  try {
    localStorage.setItem('aifcommons_queue', JSON.stringify(state.queue));
    localStorage.setItem('aifcommons_chapters', JSON.stringify(state.completedChapters));
  } catch (e) {
    console.warn('[state] localStorage unavailable:', e);
  }
}

export function loadState() {
  try {
    const q = localStorage.getItem('aifcommons_queue');
    const c = localStorage.getItem('aifcommons_chapters');
    if (q) state.queue = JSON.parse(q);
    if (c) state.completedChapters = JSON.parse(c);
  } catch (e) {
    console.warn('[state] Failed to load persisted state:', e);
  }
}

// Subscriber pattern for cross-module updates
const listeners = {};
export function on(event, fn) {
  if (!listeners[event]) listeners[event] = [];
  listeners[event].push(fn);
}
export function emit(event, data) {
  (listeners[event] || []).forEach(fn => fn(data));
}
