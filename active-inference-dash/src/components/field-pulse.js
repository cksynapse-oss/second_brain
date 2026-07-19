export async function initFieldPulse() {
  const container = document.getElementById('field-pulse-content');
  if (!container) return;

  try {
    const res = await fetch('/src/data/field-pulse.json');
    const data = await res.json();
    
    let html = `<div style="display: flex; flex-direction: column; gap: 16px;">`;

    data.forEach(item => {
      html += `
        <div style="padding: 16px; background: var(--basalt-surface); border-left: 3px solid ${item.color}; border-radius: 4px;">
          <div style="display: flex; justify-content: space-between; font-family: var(--font-mono); font-size: 0.75rem; color: var(--text-secondary); margin-bottom: 8px;">
            <span>[${item.source}]</span>
            <span>${item.date}</span>
          </div>
          <h3 style="margin-bottom: 8px; color: var(--text-primary); font-size: 1.05rem;">${item.title}</h3>
          <p style="font-size: 0.85rem; color: var(--text-secondary); line-height: 1.4; margin-bottom: 12px;">${item.snippet}</p>
          <span style="font-size: 0.7rem; background: var(--basalt-deepest); padding: 4px 8px; border-radius: 4px; color: ${item.color}; border: 1px solid var(--basalt-edge);">#${item.tag}</span>
        </div>
      `;
    });

    html += `</div>`;
    container.innerHTML = html;
  } catch (e) {
    container.innerHTML = `<p style="color: red;">Error loading field pulse data.</p>`;
  }
}
