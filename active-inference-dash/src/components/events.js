export async function initEvents() {
  const container = document.getElementById('events-content');
  if (!container) return;

  try {
    const res = await fetch('/src/data/events.json');
    const data = await res.json();
    
    let html = `<div style="display: flex; flex-direction: column; gap: 16px;">`;

    data.forEach(event => {
      let color = 'var(--text-secondary)';
      if (event.type === 'Conference') color = 'var(--amber-node)';
      if (event.type === 'Community') color = 'var(--copper-thread)';
      if (event.type === 'Deadline') color = 'var(--graph-message)';

      html += `
        <div style="padding: 16px; background: var(--basalt-surface); border-left: 3px solid ${color}; border-radius: 4px; display: flex; gap: 24px;">
          <div style="flex-shrink: 0; width: 100px;">
            <div style="font-family: var(--font-mono); font-size: 0.8rem; color: ${color};">${event.date}</div>
            <div style="font-size: 0.75rem; color: var(--text-muted); text-transform: uppercase; margin-top: 4px;">${event.type}</div>
          </div>
          <div>
            <h3 style="margin-bottom: 8px; color: var(--text-primary); font-size: 1.05rem;">${event.title}</h3>
            <p style="font-size: 0.85rem; color: var(--text-secondary); line-height: 1.4; margin: 0;">${event.description}</p>
          </div>
        </div>
      `;
    });

    html += `</div>`;
    container.innerHTML = html;
  } catch (e) {
    container.innerHTML = `<p style="color: red;">Error loading events data.</p>`;
  }
}
