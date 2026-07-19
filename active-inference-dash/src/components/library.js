import { openReader } from './reader.js';

export async function initLibrary() {
  const container = document.getElementById('library-content');
  if (!container) return;

  try {
    const res = await fetch('/src/data/library.json');
    const data = await res.json();
    
    let html = `
      <div style="margin-bottom: 24px;">
        <input type="text" placeholder="Search library..." style="width: 100%; padding: 12px; background: var(--basalt-deepest); border: 1px solid var(--basalt-edge); color: var(--text-primary); font-family: var(--font-mono); border-radius: 4px; box-sizing: border-box;">
      </div>
      <div style="display: flex; flex-direction: column; gap: 16px;">
    `;

    data.forEach(item => {
      let tagsHtml = item.tags.map(tag => `<span style="font-size: 0.75rem; background: var(--basalt-deepest); padding: 4px 8px; border-radius: 4px; color: var(--copper-dim);">#${tag}</span>`).join('');
      html += `
        <div class="library-item" data-id="${item.id}" data-url="${item.url || ''}" data-title="${item.title}" style="cursor: pointer; padding: 16px; background: var(--basalt-surface); border-left: 3px solid var(--amber-node); border-radius: 4px;">
          <div style="font-family: var(--font-mono); font-size: 0.8rem; color: var(--copper-bright); margin-bottom: 8px;">[${item.type}] ${item.year}</div>
          <h3 style="margin-bottom: 8px;">${item.title}</h3>
          <div style="font-size: 0.9rem; color: var(--text-secondary);">${item.authors}</div>
          <div style="margin-top: 12px; display: flex; gap: 8px;">
            ${tagsHtml}
          </div>
        </div>
      `;
    });

    html += `</div>`;
    container.innerHTML = html;

    const items = container.querySelectorAll('.library-item');
    items.forEach(el => {
      el.addEventListener('click', () => {
        const docId = el.getAttribute('data-id');
        const url = el.getAttribute('data-url');
        const title = el.getAttribute('data-title');
        if (url) {
          openReader(docId, url, title);
        } else {
          console.warn("No URL provided for this document.");
          alert("This document doesn't have a PDF URL attached to it yet. Try clicking the first book!");
        }
      });
    });
  } catch (e) {
    container.innerHTML = `<p style="color: red;">Error loading library data.</p>`;
  }
}
