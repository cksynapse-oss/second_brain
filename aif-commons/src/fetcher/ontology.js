// AIF Commons — Live Ontology Fetcher
// Fetches CSVs from ActiveInferenceInstitute/Knowledge-Engineering GitHub.
// Caches result in localStorage with 24h TTL.
// Falls back to committed /ontology_fallback.json if GitHub unreachable.

import { parseOntologyCSV } from './parse.js';

const TERMS_URL =
  'https://raw.githubusercontent.com/ActiveInferenceInstitute/' +
  'Knowledge-Engineering/main/Ontology%20snapshot/Ontology_TermsOnly.csv';

const DEFS_URL =
  'https://raw.githubusercontent.com/ActiveInferenceInstitute/' +
  'Knowledge-Engineering/main/Ontology%20snapshot/' +
  'Ontology%20_%20Definitions%2C%20Examples%2C%20Connections%20view.csv';

const CACHE_KEY = 'aifcommons_ontology_v1';
const CACHE_TTL_MS = 24 * 60 * 60 * 1000; // 24 hours

export async function fetchOntology() {
  // 1. Try cache first
  try {
    const cached = localStorage.getItem(CACHE_KEY);
    if (cached) {
      const { data, timestamp } = JSON.parse(cached);
      if (Date.now() - timestamp < CACHE_TTL_MS) {
        console.log('[ontology] Loaded from cache');
        // Background refresh if >12h old
        if (Date.now() - timestamp > CACHE_TTL_MS / 2) {
          refreshInBackground();
        }
        return data;
      }
    }
  } catch (_) { /* corrupted cache, will re-fetch */ }

  // 2. Try live GitHub fetch
  try {
    const data = await fetchFromGitHub();
    cacheData(data);
    console.log('[ontology] Loaded live from GitHub');
    return data;
  } catch (err) {
    console.warn('[ontology] GitHub fetch failed, using fallback:', err.message);
  }

  // 3. Use committed fallback
  try {
    const res = await fetch('/ontology_fallback.json');
    const data = await res.json();
    console.log('[ontology] Loaded from bundled fallback');
    return data;
  } catch (err) {
    console.error('[ontology] Fallback also failed:', err);
    return { nodes: [], links: [] };
  }
}

async function fetchFromGitHub() {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 8000);

  try {
    // Fetch both CSVs in parallel
    const [termsRes, defsRes] = await Promise.all([
      fetch(TERMS_URL, { signal: controller.signal }),
      fetch(DEFS_URL, { signal: controller.signal }),
    ]);
    clearTimeout(timeout);

    if (!termsRes.ok || !defsRes.ok) {
      throw new Error(`GitHub returned ${termsRes.status} / ${defsRes.status}`);
    }

    const [termsText, defsText] = await Promise.all([
      termsRes.text(),
      defsRes.text(),
    ]);

    // Parse CSVs → graph JSON. Fall back to fallback structure if parse yields empty.
    const parsed = parseOntologyCSV(termsText, defsText);
    if (parsed.nodes.length === 0) {
      throw new Error('Parsed CSV returned 0 nodes');
    }
    return parsed;
  } finally {
    clearTimeout(timeout);
  }
}

function cacheData(data) {
  try {
    localStorage.setItem(CACHE_KEY, JSON.stringify({ data, timestamp: Date.now() }));
  } catch (_) { /* storage quota exceeded, skip */ }
}

function refreshInBackground() {
  fetchFromGitHub()
    .then(data => { cacheData(data); console.log('[ontology] Background refresh complete'); })
    .catch(() => {}); // silent
}
