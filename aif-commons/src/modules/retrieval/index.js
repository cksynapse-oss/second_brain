// AIF Commons — Retrieval Module
// Queue management, due items display, session launcher.

import { state, saveState, emit, on } from '../../state.js';
import { isDue, formatDueDate, getNextReviewType } from './scheduler.js';
import { startRecallSession, endRecallSession } from './recall.js';
import { getTopBlinspots } from './foraging.js';

export function initRetrieval() {
  renderQueue();
  on('retrieval-queue-updated', () => { saveState(); renderQueue(); });
  on('recall-ended', () => renderQueue());

  document.getElementById('recall-close')?.addEventListener('click', () => {
    endRecallSession();
  });
}

export function renderQueue() {
  const canvas = document.getElementById('retrieval-canvas');
  if (!canvas) return;

  const allBooks = window.__aifBooksData || [];
  const dueItems = state.queue.filter(isDue);
  const upcomingItems = state.queue.filter(q => !isDue(q) && getNextReviewType(q.reviews));
  const completedItems = state.queue.filter(q => !getNextReviewType(q.reviews));
  const blindspots = getTopBlinspots(5);

  canvas.innerHTML = `
    <div class="section-heading">Retrieval Queue</div>

    ${dueItems.length === 0 && state.queue.length === 0 ? `
      <div class="section-sub">
        No reviews scheduled yet. Complete a chapter in the <b>Book Club</b> tab to start building your retrieval queue.
      </div>
    ` : ''}

    ${dueItems.length > 0 ? `
      <div class="inspector-section-label" style="margin-bottom:8px">Due Now (${dueItems.length})</div>
      ${dueItems.map(item => renderQueueItem(item, allBooks, true)).join('')}
    ` : ''}

    ${upcomingItems.length > 0 ? `
      <div class="inspector-section-label" style="margin:16px 0 8px">Upcoming</div>
      ${upcomingItems.map(item => renderQueueItem(item, allBooks, false)).join('')}
    ` : ''}

    ${completedItems.length > 0 ? `
      <div class="inspector-section-label" style="margin:16px 0 8px">Completed (${completedItems.length})</div>
      ${completedItems.map(item => `
        <div class="queue-item" style="opacity:0.5">
          <div class="queue-review-type">✓ All reviews done</div>
          <div class="queue-book-title">${escHtml(getBookTitle(item.book, allBooks))} · Ch. ${item.chapter}</div>
        </div>
      `).join('')}
    ` : ''}

    ${blindspots.length > 0 ? `
      <div class="inspector-section-label" style="margin:24px 0 8px">⬡ Top Epistemic Blindspots</div>
      <div class="section-sub" style="margin-bottom:12px">
        These concepts sit next to well-studied territory. High-value next targets.
      </div>
      ${blindspots.map(({ node, score }) => `
        <div class="queue-item" style="cursor:pointer" data-concept="${escHtml(node.id)}">
          <div class="queue-review-type">Foraging Score: ${score.toFixed(2)}</div>
          <div class="queue-book-title">${escHtml(node.id)}</div>
          <div class="queue-due" style="color:var(--amber)">Click to explore in graph →</div>
        </div>
      `).join('')}
    ` : ''}
  `;

  // Attach handlers for due items
  canvas.querySelectorAll('.queue-item[data-queue-id]').forEach(el => {
    el.addEventListener('click', () => {
      const item = state.queue.find(q => q.id === el.dataset.queueId);
      if (item && isDue(item)) startRecallSession(item);
    });
  });

  // Blindspot click → navigate graph
  canvas.querySelectorAll('.queue-item[data-concept]').forEach(el => {
    el.addEventListener('click', () => {
      emit('navigate-concept', el.dataset.concept);
      // Switch to graph module
      document.querySelector('.module-tab[data-module="graph"]')?.click();
    });
  });
}

function renderQueueItem(item, allBooks, due) {
  const nextType = getNextReviewType(item.reviews);
  const nextReview = item.reviews.find(r => r.type === nextType && !r.done);
  const dueText = nextReview ? formatDueDate(nextReview.due) : '';
  const bookTitle = getBookTitle(item.book, allBooks);

  return `
    <div class="queue-item ${due ? 'due' : ''}" data-queue-id="${item.id}" style="cursor:${due ? 'pointer' : 'default'}">
      <div class="queue-review-type">${nextType || '—'} Review</div>
      <div class="queue-book-title">${escHtml(bookTitle)} · Ch. ${item.chapter}</div>
      <div class="queue-due">${dueText} · ${(item.concepts || []).length} concepts</div>
      ${due ? `<div style="font-family:var(--font-mono);font-size:0.68rem;color:var(--amber);margin-top:4px">→ Click to begin session</div>` : ''}
    </div>
  `;
}

function getBookTitle(slug, allBooks) {
  return allBooks.find(b => b.book === slug)?.title || slug;
}

function escHtml(s) {
  return String(s || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}
