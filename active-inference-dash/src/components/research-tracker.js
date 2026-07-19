export async function initResearchTracker() {
  const container = document.getElementById('research-tracker-content');
  if (!container) return;

  try {
    const res = await fetch('/src/data/learning-paths.json');
    const data = await res.json();
    
    let html = `<div style="display: flex; flex-direction: column; gap: 32px;">`;

    data.paths.forEach(path => {
      html += `
        <div>
          <h3 style="color: var(--copper-flare); border-bottom: 1px solid var(--basalt-edge); padding-bottom: 8px; margin-bottom: 16px;">Path ${path.id}: ${path.name}</h3>
          <div style="display: flex; flex-direction: column; gap: 12px;">
      `;

      path.items.forEach((item, index) => {
        let icon = '[ ]';
        let color = 'var(--text-secondary)';
        if (item.status === 'mastered') { icon = '[★]'; color = 'var(--amber-glow)'; }
        if (item.status === 'in_progress') { icon = '[/]'; color = 'var(--copper-bright)'; }

        html += `
          <div style="display: flex; align-items: center; gap: 16px; padding: 12px; background: var(--basalt-deepest); border-radius: 4px; border: 1px solid var(--basalt-edge);">
            <span style="font-family: var(--font-mono); color: ${color}; font-weight: bold; width: 24px;">${icon}</span>
            <span style="font-size: 0.95rem; color: ${color === 'var(--text-secondary)' ? 'var(--text-primary)' : color};">${index + 1}. ${item.title}</span>
          </div>
        `;
      });

      html += `</div></div>`;
    });

    html += `</div>`;
    container.innerHTML = html;
  } catch (e) {
    container.innerHTML = `<p style="color: red;">Error loading learning paths.</p>`;
  }
}
