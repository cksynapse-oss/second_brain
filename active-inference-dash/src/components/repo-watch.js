export async function initRepoWatch() {
  const container = document.getElementById('repo-watch-content');
  if (!container) return;

  try {
    const res = await fetch('/src/data/repo-watch.json');
    const data = await res.json();
    
    let html = `<div style="display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 16px;">`;

    data.forEach(repo => {
      html += `
        <div style="padding: 16px; background: var(--basalt-deepest); border: 1px solid var(--basalt-edge); border-radius: 4px; border-top: 3px solid var(--copper-bright);">
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
            <h3 style="margin: 0; font-size: 1rem; color: var(--copper-flare); font-family: var(--font-mono);">${repo.name}</h3>
            <span style="font-size: 0.8rem; color: var(--amber-glow);">★ ${repo.stars}</span>
          </div>
          <div style="font-size: 0.85rem; color: var(--text-secondary); margin-bottom: 8px;">
            <span style="color: var(--text-muted);">Last activity:</span> ${repo.lastActivity}
          </div>
          <div style="font-size: 0.85rem; color: var(--text-secondary); margin-bottom: 12px; background: var(--basalt-slab); padding: 8px; border-radius: 4px;">
            <span style="color: var(--text-muted); font-family: var(--font-mono); font-size: 0.75rem;">Latest commit</span><br>
            ${repo.latestCommit}
          </div>
          <div style="font-size: 0.8rem; color: var(--copper-dim);">
            Issues: ${repo.issues}
          </div>
        </div>
      `;
    });

    html += `</div>`;
    container.innerHTML = html;
  } catch (e) {
    container.innerHTML = `<p style="color: red;">Error loading repo watch data.</p>`;
  }
}
