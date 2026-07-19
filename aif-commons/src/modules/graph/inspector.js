// AIF Commons — Inspector Panel
// Populates the right pane when a node is clicked.
// Shows formal definition, math, neighbors, book appearances, foraging score.

import { state, emit } from '../../state.js';
import { nodeColor } from './physics.js';
import { computeForagingScore } from '../retrieval/foraging.js';

const CATEGORY_LABELS = { fep: 'Core / FEP', mdp: 'Discrete / MDP', dem: 'Continuous / DEM', bio: 'Bio / Self-Org' };

export function renderInspector(nodeId) {
  const node = state.nodes.find(n => n.id === nodeId);
  if (!node) return;

  const inspector = document.getElementById('inspector');
  const placeholder = document.getElementById('inspector-placeholder');
  const content = document.getElementById('inspector-content');

  if (placeholder) placeholder.classList.add('hidden');
  if (content) content.classList.remove('hidden');

  // Find neighbors from links
  const neighbors = state.links
    .filter(l => (l.source.id || l.source) === nodeId || (l.target.id || l.target) === nodeId)
    .map(l => {
      const otherId = (l.source.id || l.source) === nodeId
        ? (l.target.id || l.target)
        : (l.source.id || l.source);
      return { id: otherId, relation: l.relation || 'related-to' };
    });

  // Find which books / chapters contain this concept
  const bookAppearances = getBookAppearances(nodeId);

  // Compute foraging score (if no chapter history)
  const totalChaptersRead = bookAppearances.reduce((sum, b) => sum + b.chapters.length, 0);
  const foragingScore = totalChaptersRead === 0 ? computeForagingScore(nodeId) : null;

  const catColor = nodeColor(node);
  const catLabel = CATEGORY_LABELS[node.category] || node.category;

  content.innerHTML = `
    <div>
      <div class="inspector-badge badge-${node.category}">${catLabel}</div>
      <div class="inspector-term-name">${escapeHtml(node.id)}</div>
      ${node.symbol ? `<div class="inspector-symbol">${escapeHtml(node.symbol)}</div>` : ''}
    </div>

    <div class="inspector-divider"></div>

    ${node.definition ? `
      <div class="inspector-section">
        <div class="inspector-section-label">Definition</div>
        <div class="def-formal">${escapeHtml(node.definition)}</div>
        ${node.alt_definition ? `<div class="def-alt">${escapeHtml(node.alt_definition)}</div>` : ''}
      </div>` : ''}

    ${node.math ? `
      <div class="inspector-section">
        <div class="inspector-section-label">Mathematical Formulation</div>
        <div class="math-block">${escapeHtml(node.math)}</div>
      </div>` : ''}

    ${neighbors.length ? `
      <div class="inspector-section">
        <div class="inspector-section-label">Connected Terms (${neighbors.length})</div>
        <div class="neighbor-chips">
          ${neighbors.map(n => `
            <span class="neighbor-chip" data-concept="${escapeHtml(n.id)}"
              title="${escapeHtml(n.relation)}">${escapeHtml(n.id)}</span>
          `).join('')}
        </div>
      </div>` : ''}

    ${bookAppearances.length ? `
      <div class="inspector-section">
        <div class="inspector-section-label">Appears In</div>
        <div class="book-appearance">
          ${bookAppearances.map(b => `
            <div class="book-appearance-row">
              <div class="book-dot" style="background:${b.color}"></div>
              <div>
                <div style="font-size:0.8rem;color:var(--text-secondary)">${escapeHtml(b.title)}</div>
                <div class="chapter-pills">
                  ${b.chapters.map(ch => `
                    <span class="chapter-pill" data-book="${b.slug}" data-chapter="${ch.index}">Ch.${ch.index}</span>
                  `).join('')}
                </div>
              </div>
            </div>
          `).join('')}
        </div>
      </div>` : ''}

    ${foragingScore !== null ? `
      <div class="inspector-section">
        <div class="inspector-section-label">⬡ Epistemic Blindspot</div>
        <div class="blindspot-box">
          <div class="foraging-label">Foraging Score</div>
          <div class="foraging-score">${foragingScore.toFixed(2)}</div>
          <div style="font-size:0.78rem;color:var(--text-secondary);line-height:1.5;margin-top:8px">
            This concept sits in sparsely explored territory. Explore neighbors first.
          </div>
          ${getTeleportationLinks(neighbors)}
        </div>
      </div>` : ''}

    <div style="height:8px"></div>
  `;

  // Neighbor chip click → navigate to that concept
  content.querySelectorAll('.neighbor-chip').forEach(chip => {
    chip.addEventListener('click', () => {
      emit('navigate-concept', chip.dataset.concept);
    });
  });

  // Chapter pill click → switch to book club at that chapter
  content.querySelectorAll('.chapter-pill').forEach(pill => {
    pill.addEventListener('click', () => {
      emit('open-chapter', { slug: pill.dataset.book, chapter: parseInt(pill.dataset.chapter) });
    });
  });
  // Teleportation link click
  content.querySelectorAll('.teleport-link').forEach(link => {
    link.addEventListener('click', () => {
      emit('navigate-concept', link.dataset.concept);
    });
  });
}

export function clearInspector() {
  const placeholder = document.getElementById('inspector-placeholder');
  const content = document.getElementById('inspector-content');
  if (content) { content.classList.add('hidden'); content.innerHTML = ''; }
  if (placeholder) {
    placeholder.classList.remove('hidden');
    placeholder.innerHTML = `
      <div style="text-align:left;max-width:100%">
        <div class="inspector-section-label" style="font-size:1.1rem;color:var(--text-formal);margin-bottom:12px">
          AIF Commons · System OS
        </div>
        <div style="font-size:0.85rem;color:var(--text-secondary);line-height:1.6;margin-bottom:24px">
          Welcome to the Active Inference operating system. Select a node to inspect it, or search using <b>⌘K</b>.
        </div>
        
        <div class="inspector-section-label" style="color:var(--amber);margin-bottom:8px">SM-2 Spaced Retrieval</div>
        <div style="font-size:0.8rem;color:var(--text-meta);line-height:1.5;margin-bottom:24px;background:var(--surface);padding:12px;border-radius:4px">
          Completing chapters in the <b>Book Club</b> adds them to your retrieval queue. The system uses an adaptive Ebbinghaus curve:<br><br>
          <span style="color:var(--text-formal)">R1</span> → Next Day (solo consolidation)<br>
          <span style="color:var(--text-formal)">R2</span> → 7 Days (cohort priming)<br>
          <span style="color:var(--text-formal)">R3</span> → 21 Days (mid-arc review)<br>
          <span style="color:var(--text-formal)">R4</span> → 45 Days (long-term lock)
        </div>

        <div class="inspector-section-label">Quick Start Nodes</div>
        <div class="neighbor-chips">
          <span class="neighbor-chip teleport-link" data-concept="Free Energy Principle">Free Energy Principle</span>
          <span class="neighbor-chip teleport-link" data-concept="Markov Blanket">Markov Blanket</span>
          <span class="neighbor-chip teleport-link" data-concept="Expected Free Energy">Expected Free Energy</span>
        </div>
      </div>
    `;
    
    // Quick start links
    placeholder.querySelectorAll('.teleport-link').forEach(link => {
      link.addEventListener('click', () => emit('navigate-concept', link.dataset.concept));
    });
  }
}

// ── Helpers ──────────────────────────────────────────────────────────────────

function getTeleportationLinks(neighbors) {
  if (!neighbors || neighbors.length === 0) return '';
  
  // Find highest density neighbors based on chapterCount (computed in renderer)
  const topNeighbors = neighbors
    .map(n => {
      const node = state.nodes.find(x => x.id === n.id);
      return { id: n.id, count: node?.chapterCount || 0 };
    })
    .sort((a, b) => b.count - a.count)
    .slice(0, 3);
    
  return `
    <div style="margin-top:16px;border-top:1px solid var(--border);padding-top:12px">
      <div style="font-family:var(--font-mono);font-size:0.68rem;color:var(--text-muted);text-transform:uppercase;margin-bottom:8px">
        Actionable Paths (Highest Density)
      </div>
      <div class="neighbor-chips">
        ${topNeighbors.map(n => `
          <span class="neighbor-chip teleport-link" data-concept="${escapeHtml(n.id)}">
            ${escapeHtml(n.id)} ↗
          </span>
        `).join('')}
      </div>
    </div>
  `;
}

function getBookAppearances(conceptId) {
  // Read from the globally loaded book data
  const appearances = [];
  const allBooks = window.__aifBooksData || [];
  for (const book of allBooks) {
    const chapters = (book.chapters || []).filter(ch =>
      (ch.concepts || []).includes(conceptId)
    );
    if (chapters.length) {
      appearances.push({
        slug: book.book,
        title: book.title,
        color: book.coverColor || '#D97706',
        chapters,
      });
    }
  }
  return appearances;
}

function escapeHtml(str) {
  if (!str) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}
