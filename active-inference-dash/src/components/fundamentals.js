export async function initFundamentals() {
  const container = document.getElementById('fundamentals-content');
  if (!container) return;

  try {
    const res = await fetch('/src/data/fundamentals.json');
    const data = await res.json();
    
    let html = `
      <div style="display: grid; grid-template-columns: 2fr 1fr; gap: 24px;">
        
        <!-- Left: Progress Bars -->
        <div style="background: var(--basalt-deepest); padding: 24px; border: 1px solid var(--basalt-edge); border-radius: 4px;">
          <h3 style="color: var(--copper-bright); margin-bottom: 24px;">Path Progress</h3>
          <div style="display: flex; flex-direction: column; gap: 24px;">
    `;

    data.paths.forEach(path => {
      html += `
        <div>
          <div style="display: flex; justify-content: space-between; margin-bottom: 8px; font-family: var(--font-mono); font-size: 0.85rem; color: var(--text-secondary);">
            <span>${path.name}</span>
            <span style="color: var(--amber-glow);">${path.progress}%</span>
          </div>
          <div style="width: 100%; height: 6px; background: var(--basalt-slab); border-radius: 3px; overflow: hidden;">
            <div style="width: ${path.progress}%; height: 100%; background: var(--amber-node); transition: width 0.5s ease;"></div>
          </div>
        </div>
      `;
    });

    html += `
          </div>
        </div>

        <!-- Right: Stats & Next -->
        <div style="display: flex; flex-direction: column; gap: 24px;">
          <div style="background: var(--basalt-surface); padding: 24px; border: 1px solid var(--basalt-edge); border-radius: 4px; text-align: center;">
            <div style="font-size: 3rem; font-family: var(--font-display); color: var(--copper-flare); line-height: 1;">${data.overallProgress}%</div>
            <div style="font-family: var(--font-mono); font-size: 0.8rem; color: var(--text-secondary); margin-top: 8px;">OVERALL MASTERY</div>
          </div>

          <div style="background: var(--basalt-surface); padding: 24px; border: 1px solid var(--basalt-edge); border-radius: 4px; text-align: center;">
            <div style="font-size: 2rem; font-family: var(--font-display); color: var(--amber-bright); line-height: 1;">${data.streak} Days</div>
            <div style="font-family: var(--font-mono); font-size: 0.8rem; color: var(--text-secondary); margin-top: 8px;">CURRENT STREAK</div>
          </div>

          <div style="background: var(--basalt-deepest); padding: 24px; border: 1px solid var(--copper-thread); border-radius: 4px;">
            <div style="font-family: var(--font-mono); font-size: 0.75rem; color: var(--text-muted); margin-bottom: 8px;">RECOMMENDED NEXT ACTION</div>
            <div style="font-size: 1.1rem; color: var(--text-primary); line-height: 1.4;">${data.nextRecommended}</div>
            <button style="margin-top: 16px; width: 100%; padding: 12px; background: transparent; border: 1px solid var(--amber-node); color: var(--amber-node); border-radius: 4px; cursor: pointer; font-family: var(--font-mono); transition: all 0.2s;">
              [ Jump to Tracker ]
            </button>
          </div>
        </div>

      </div>
    `;

    container.innerHTML = html;
  } catch (e) {
    container.innerHTML = `<p style="color: red;">Error loading fundamentals data.</p>`;
  }
}
