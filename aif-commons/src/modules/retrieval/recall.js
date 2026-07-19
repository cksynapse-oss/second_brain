// AIF Commons — Recall Mode
// Graph-based active recall interface. Hides labels, prompts concept-by-concept.

import { state, emit } from '../../state.js';
import { markReviewDone, getNextReviewType } from './scheduler.js';

let sessionCards = [];
let sessionIndex = 0;
let sessionQueueItem = null;
let sessionReviewType = null;

export function startRecallSession(queueItem) {
  const book = (window.__aifBooksData || []).find(b => b.book === queueItem.book);
  const chapter = (book?.chapters || []).find(ch => ch.index === queueItem.chapter);
  if (!chapter) return;

  sessionQueueItem = queueItem;
  sessionReviewType = getNextReviewType(queueItem.reviews);
  sessionCards = (chapter.concepts || []).map(id => {
    return state.nodes.find(n => n.id === id) || { id, category: 'fep', definition: '' };
  });
  sessionIndex = 0;

  const overlay = document.getElementById('recall-overlay');
  const title = document.getElementById('recall-title');
  if (!overlay) return;

  title.textContent = `${book.title} · Ch. ${chapter.index}: ${chapter.title} · ${sessionReviewType}`;
  overlay.classList.add('active');

  // Highlight the chapter's concepts on the recall graph
  emit('recall-started', { conceptIds: chapter.concepts });

  showCard(sessionIndex);
}

function showCard(index) {
  const card = sessionCards[index];
  const progress = document.getElementById('recall-progress');
  const recallCard = document.getElementById('recall-card');
  if (!card || !recallCard) return;

  if (progress) progress.textContent = `${index + 1} / ${sessionCards.length}`;

  recallCard.innerHTML = `
    <div style="font-family:var(--font-mono);font-size:0.65rem;color:var(--text-muted);text-transform:uppercase;letter-spacing:0.06em">
      Recall — ${sessionReviewType}
    </div>
    <div style="font-family:var(--font-display);font-size:1.1rem;color:var(--text-formal);margin:4px 0 12px">
      What is this concept?
    </div>

    <div class="recall-prompt">
      <div style="margin-bottom:6px;color:var(--text-muted);font-size:0.75rem">Hints:</div>
      <div class="recall-hints">
        ${getHints(card).map(h => `<div class="recall-hint">→ ${escHtml(h)}</div>`).join('')}
      </div>
    </div>

    <button class="recall-reveal-btn" id="reveal-btn">Reveal Definition</button>

    <div id="revealed-section" class="hidden recall-revealed"></div>
  `;

  document.getElementById('reveal-btn')?.addEventListener('click', () => revealCard(card));
  emit('recall-card-shown', { conceptId: card.id });
}

function revealCard(card) {
  const revealBtn = document.getElementById('reveal-btn');
  const revealedSection = document.getElementById('revealed-section');
  if (!revealedSection) return;

  if (revealBtn) revealBtn.classList.add('hidden');
  revealedSection.classList.remove('hidden');

  revealedSection.innerHTML = `
    <div style="font-family:var(--font-display);font-size:1.1rem;font-weight:600;color:var(--amber);margin-bottom:8px">
      ${escHtml(card.id)}
    </div>
    <div style="font-size:0.82rem;color:var(--text-formal);line-height:1.55;margin-bottom:12px">
      ${escHtml(card.definition || '(Definition not available in offline data — check the live graph)')}
    </div>
    ${card.math ? `<div class="math-block" style="margin-bottom:12px">${escHtml(card.math)}</div>` : ''}
    <div style="font-family:var(--font-mono);font-size:0.68rem;color:var(--text-muted);margin-bottom:8px;text-transform:uppercase;letter-spacing:0.06em">
      How well did you know this?
    </div>
    <div class="confidence-buttons">
      <button class="conf-btn" data-score="1">❌ Didn't know</button>
      <button class="conf-btn" data-score="2">🤔 Partial</button>
      <button class="conf-btn" data-score="3">✓ Mostly right</button>
      <button class="conf-btn" data-score="4">✅ Nailed it</button>
    </div>
  `;

  revealedSection.querySelectorAll('.conf-btn').forEach(btn => {
    btn.addEventListener('click', () => scoreCard(parseInt(btn.dataset.score)));
  });

  emit('recall-concept-revealed', { conceptId: card.id });
}

function scoreCard(score) {
  emit('recall-concept-scored', { conceptId: sessionCards[sessionIndex].id, score });
  sessionIndex++;

  if (sessionIndex >= sessionCards.length) {
    finishSession(score);
  } else {
    showCard(sessionIndex);
  }
}

function finishSession(lastScore) {
  // Mark review done in queue item
  if (sessionQueueItem && sessionReviewType) {
    markReviewDone(sessionQueueItem, sessionReviewType, lastScore / 4);
    emit('retrieval-queue-updated', null);
  }

  const recallCard = document.getElementById('recall-card');
  if (recallCard) {
    recallCard.innerHTML = `
      <div style="font-family:var(--font-display);font-size:1.2rem;color:var(--recall-revealed);margin-bottom:12px">
        ✓ Session complete
      </div>
      <div style="font-size:0.82rem;color:var(--text-secondary);line-height:1.5;margin-bottom:16px">
        ${sessionCards.length} concepts reviewed.
        Next review will be scheduled based on your performance.
      </div>
      <button class="btn-primary" id="finish-recall-btn">Return to Library</button>
    `;
    document.getElementById('finish-recall-btn')?.addEventListener('click', endRecallSession);
  }
}

function getHints(node) {
  const hints = [];
  const neighbors = state.links
    .filter(l => (l.source.id || l.source) === node.id || (l.target.id || l.target) === node.id)
    .slice(0, 2)
    .map(l => {
      const s = l.source.id || l.source;
      const t = l.target.id || l.target;
      const other = s === node.id ? t : s;
      return `${l.relation || 'related to'}: ${other}`;
    });

  if (node.category) hints.push(`Category: ${node.category.toUpperCase()}`);
  hints.push(...neighbors);
  if (node.symbol && node.symbol.length < 20) hints.push(`Symbol: ${node.symbol}`);
  return hints.slice(0, 3);
}

export function endRecallSession() {
  document.getElementById('recall-overlay')?.classList.remove('active');
  emit('recall-ended', null);
  sessionCards = [];
  sessionIndex = 0;
}

function escHtml(s) {
  return String(s || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}
