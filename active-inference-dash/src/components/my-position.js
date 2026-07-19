export async function initMyPosition() {
  const container = document.getElementById('my-position-content');
  if (!container) return;

  try {
    const res = await fetch('/src/data/projects.json');
    const data = await res.json();
    
    let html = `<div style="display: flex; gap: 16px; overflow-x: auto; height: calc(100vh - 120px); padding-bottom: 16px;">`;

    data.columns.forEach(col => {
      const colProjects = data.projects.filter(p => p.status === col);
      html += `
        <div style="flex: 0 0 300px; background: var(--basalt-deepest); border: 1px solid var(--basalt-edge); border-radius: 4px; display: flex; flex-direction: column;">
          <h3 style="margin: 0; padding: 16px; background: var(--basalt-slab); border-bottom: 2px solid var(--copper-thread); font-size: 1rem; color: var(--copper-flare); position: sticky; top: 0;">${col} (${colProjects.length})</h3>
          <div style="padding: 16px; display: flex; flex-direction: column; gap: 16px; overflow-y: auto;">
      `;

      colProjects.forEach(p => {
        let tagsHtml = p.tags.map(tag => `<span style="font-size: 0.7rem; background: var(--basalt-slab); border: 1px solid var(--basalt-edge); padding: 4px 8px; border-radius: 4px; color: var(--copper-dim);">#${tag}</span>`).join('');
        html += `
          <div style="background: var(--basalt-surface); padding: 16px; border-radius: 4px; cursor: grab; border-left: 3px solid var(--amber-node);">
            <h4 style="margin: 0 0 8px 0; color: var(--text-primary); font-size: 0.95rem;">${p.title}</h4>
            <p style="margin: 0 0 12px 0; font-size: 0.8rem; color: var(--text-secondary); line-height: 1.4;">${p.description}</p>
            <div style="display: flex; flex-wrap: wrap; gap: 6px;">${tagsHtml}</div>
          </div>
        `;
      });

      html += `</div></div>`;
    });

    html += `</div>`;
    container.innerHTML = html;
  } catch (e) {
    container.innerHTML = `<p style="color: red;">Error loading Kanban board.</p>`;
  }
}
