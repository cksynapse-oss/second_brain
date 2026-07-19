// AIF Commons — Book Club Module

import { state, saveState, emit, on } from '../../state.js';
import { createQueueEntry } from '../retrieval/scheduler.js';
import { filterByChapterConcepts, clearFilter } from '../graph/renderer.js';

let selectedBook = null;
let selectedChapter = null;

export function initBookClub() {
  renderBookList();
  on('open-chapter', ({ slug, chapter }) => {
    // Switch to book club module and open that chapter
    document.querySelector('.module-tab[data-module="bookclub"]')?.click();
    const book = (window.__aifBooksData || []).find(b => b.book === slug);
    if (book) { selectBook(book); selectChapter(chapter); }
  });
}

function renderBookList() {
  const canvas = document.getElementById('bookclub-canvas');
  if (!canvas) return;

  const allBooks = window.__aifBooksData || [];

  canvas.innerHTML = `
    <div class="section-heading">Book Club Library</div>
    <div class="section-sub">
      Select a book to see its chapter map and track your reading progress.
      Completing a chapter adds its concepts to your spaced retrieval queue.
    </div>
    ${allBooks.map(book => renderBookCard(book)).join('')}
  `;

  canvas.querySelectorAll('.book-card').forEach(card => {
    card.addEventListener('click', () => {
      const book = allBooks.find(b => b.book === card.dataset.slug);
      if (book) selectBook(book);
    });
  });
}

function renderBookCard(book) {
  const completed = state.completedChapters[book.book] || [];
  const total = (book.chapters || []).length;
  const pct = total ? Math.round((completed.length / total) * 100) : 0;

  return `
    <div class="book-card ${selectedBook?.book === book.book ? 'selected' : ''}" data-slug="${book.book}">
      <div style="display:flex;align-items:flex-start;gap:12px">
        <div style="width:4px;height:60px;background:${book.coverColor || '#D97706'};border-radius:2px;flex-shrink:0;margin-top:2px"></div>
        <div style="flex:1">
          <div class="book-card-title">${escHtml(book.title)}</div>
          ${book.subtitle ? `<div style="font-size:0.75rem;color:var(--text-muted);margin-bottom:4px">${escHtml(book.subtitle)}</div>` : ''}
          <div class="book-card-authors">${(book.authors || []).join(', ')} · ${book.year}</div>
          <div class="book-card-meta">
            <span>${total} chapters</span>
            <span style="color:${book.coverColor}">${completed.length} / ${total} complete</span>
            ${pct > 0 ? `<span>${pct}%</span>` : ''}
          </div>
        </div>
      </div>
      ${pct > 0 ? `
        <div style="height:2px;background:var(--border);border-radius:1px;margin-top:12px">
          <div style="height:100%;width:${pct}%;background:${book.coverColor};border-radius:1px;transition:width 0.3s"></div>
        </div>` : ''}
    </div>
  `;
}

function selectBook(book) {
  selectedBook = book;
  selectedChapter = null;
  renderBookList(); // re-render to update selected state

  const panel = document.getElementById('bookclub-panel');
  if (!panel) return;

  panel.innerHTML = `
    <div style="font-family:var(--font-display);font-size:0.95rem;font-weight:600;color:var(--text-formal);margin-bottom:4px">
      ${escHtml(book.title)}
    </div>
    <div style="font-size:0.75rem;color:var(--text-meta);margin-bottom:16px">
      ${(book.authors || []).join(', ')} · ${book.year}
    </div>
    <div class="chapter-list">
      ${(book.chapters || []).map(ch => renderChapterRow(book, ch)).join('')}
    </div>
  `;

  panel.querySelectorAll('.chapter-row').forEach(row => {
    row.addEventListener('click', () => selectChapter(parseInt(row.dataset.chapter)));
  });
}

function renderChapterRow(book, ch) {
  const completed = state.completedChapters[book.book] || [];
  const done = completed.includes(ch.index);
  return `
    <div class="chapter-row ${done ? 'done' : ''}" data-chapter="${ch.index}">
      <span class="chapter-num">${ch.index}</span>
      <span class="chapter-title-text">${escHtml(ch.title)}</span>
      <span class="chapter-status">${done ? '✓ done' : `${(ch.concepts || []).length} concepts`}</span>
    </div>
  `;
}

function selectChapter(chapterIndex) {
  if (!selectedBook) return;
  selectedChapter = chapterIndex;
  const ch = (selectedBook.chapters || []).find(c => c.index === chapterIndex);
  if (!ch) return;

  const completed = state.completedChapters[selectedBook.book] || [];
  const done = completed.includes(chapterIndex);

  const panel = document.getElementById('bookclub-panel');
  panel.innerHTML = `
    <button id="back-to-book-btn" style="background:none;border:none;color:var(--amber);font-family:var(--font-mono);font-size:0.72rem;cursor:pointer;margin-bottom:16px;padding:0">
      ← ${escHtml(selectedBook.title)}
    </button>

    <div class="chapter-detail">
      <div>
        <div style="font-family:var(--font-mono);font-size:0.65rem;color:var(--text-muted);text-transform:uppercase">
          Chapter ${ch.index}
        </div>
        <div style="font-family:var(--font-display);font-size:1rem;font-weight:600;color:var(--text-formal);margin:4px 0 8px">
          ${escHtml(ch.title)}
        </div>
        ${ch.summary ? `<div style="font-size:0.8rem;color:var(--text-secondary);line-height:1.5;margin-bottom:12px">${escHtml(ch.summary)}</div>` : ''}
      </div>

      <div>
        <div class="inspector-section-label">Concepts in this chapter</div>
        <div class="chapter-concept-list">
          ${(ch.concepts || []).map(c => `
            <span class="concept-chip" data-concept="${escHtml(c)}">${escHtml(c)}</span>
          `).join('')}
        </div>
      </div>

      ${ch.key_equations?.length ? `
        <div>
          <div class="inspector-section-label">Key Equations</div>
          ${ch.key_equations.map(eq => `<div class="math-block">${escHtml(eq)}</div>`).join('')}
        </div>` : ''}

      ${ch.key_papers?.length ? `
        <div>
          <div class="inspector-section-label">Key Papers</div>
          ${ch.key_papers.map(p => `<div style="font-size:0.78rem;color:var(--text-secondary);padding:4px 0">📄 ${escHtml(p)}</div>`).join('')}
        </div>` : ''}

      <div>
        <button class="btn-primary" id="focus-graph-btn" style="margin-bottom:8px">
          ◈ Focus graph on this chapter
        </button>
        <button class="btn-primary ${done ? '' : ''}" id="mark-done-btn" ${done ? 'style="opacity:0.6"' : ''}>
          ${done ? '✓ Chapter complete' : 'Mark chapter complete → add to queue'}
        </button>
      </div>
    </div>
  `;

  // Back button
  document.getElementById('back-to-book-btn')?.addEventListener('click', () => selectBook(selectedBook));

  // Concept chip → navigate graph
  panel.querySelectorAll('.concept-chip').forEach(chip => {
    chip.addEventListener('click', () => {
      emit('navigate-concept', chip.dataset.concept);
      document.querySelector('.module-tab[data-module="graph"]')?.click();
    });
  });

  // Focus graph
  document.getElementById('focus-graph-btn')?.addEventListener('click', () => {
    filterByChapterConcepts(ch.concepts || []);
    document.querySelector('.module-tab[data-module="graph"]')?.click();
  });

  // Mark done
  document.getElementById('mark-done-btn')?.addEventListener('click', () => {
    if (!done) markChapterDone(selectedBook, ch);
  });
}

function markChapterDone(book, chapter) {
  const slug = book.book;
  if (!state.completedChapters[slug]) state.completedChapters[slug] = [];
  if (!state.completedChapters[slug].includes(chapter.index)) {
    state.completedChapters[slug].push(chapter.index);
  }

  // Add to retrieval queue
  state.queue.push(createQueueEntry(slug, chapter.index, chapter.concepts || []));
  saveState();

  emit('retrieval-queue-updated', null);
  selectBook(book); // re-render book to show updated progress
  selectChapter(chapter.index);
}

function escHtml(s) {
  return String(s || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}
