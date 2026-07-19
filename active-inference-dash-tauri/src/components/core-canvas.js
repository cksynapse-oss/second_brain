export function initCoreCanvas() {
    const container = document.querySelector('#layer-core');
    if (!container) return;

    // Remove placeholder
    const placeholder = container.querySelector('.panel');
    if (placeholder) placeholder.remove();

    const html = `
        <div style="display: flex; flex-direction: column; gap: 16px; height: 100%;">
            <div class="panel" style="border: 1px solid var(--basalt-edge); border-top: 3px solid var(--copper-bright);">
                <div style="font-family: var(--font-mono); font-size: 0.75rem; color: var(--text-secondary); margin-bottom: 8px;">ACTIVE PROJECT</div>
                <h3 style="color: var(--text-primary); margin-bottom: 8px;">Implement Deep Active Inference</h3>
                <p style="font-size: 0.85rem; color: var(--text-secondary); line-height: 1.4;">
                    Porting the Mazzaglia et al. (2022) Deep Active Inference architecture to a native Rust backend for the dashboard.
                </p>
                <div style="margin-top: 16px; display: flex; gap: 8px;">
                    <span style="font-size: 0.75rem; background: var(--basalt-deepest); padding: 4px 8px; border-radius: 4px; color: var(--copper-flare);">Status: Writing Code</span>
                </div>
            </div>

            <div class="panel" style="border: 1px solid var(--basalt-edge); border-top: 3px solid var(--amber-node);">
                <div style="font-family: var(--font-mono); font-size: 0.75rem; color: var(--text-secondary); margin-bottom: 8px;">EPISTEMIC TARGET</div>
                <h3 style="color: var(--text-primary); margin-bottom: 8px;">Master Continuous Time FEP</h3>
                <p style="font-size: 0.85rem; color: var(--text-secondary); line-height: 1.4;">
                    Understanding the Fokker-Planck equations and Langevin dynamics under the Free Energy Principle.
                </p>
                <div style="margin-top: 16px;">
                    <div style="font-size: 0.75rem; color: var(--copper-dim); margin-bottom: 4px;">Expected Information Gain (EIG): High</div>
                    <div style="width: 100%; height: 4px; background: var(--basalt-deepest); border-radius: 2px;">
                        <div style="width: 30%; height: 100%; background: var(--amber-glow); border-radius: 2px; box-shadow: 0 0 8px var(--amber-glow);"></div>
                    </div>
                </div>
            </div>
            
            <button id="recalculate-eig-btn" style="margin-top: auto; flex-shrink: 0; padding: 12px; background: transparent; border: 1px solid var(--copper-dim); color: var(--copper-flare); border-radius: 4px; cursor: pointer; font-family: var(--font-mono); transition: all 0.2s;">
                [ Action: Sync Epistemic Engine ]
            </button>
        </div>
    `;

    container.innerHTML += html;

    const btn = document.getElementById('recalculate-eig-btn');
    if (btn) {
        btn.addEventListener('mouseenter', () => {
            btn.style.background = 'rgba(184, 132, 90, 0.1)';
        });
        btn.addEventListener('mouseleave', () => {
            if (btn.textContent.includes('Sync')) {
                btn.style.background = 'transparent';
            }
        });

        btn.addEventListener('click', () => {
            btn.style.background = 'var(--copper-thread)';
            btn.style.color = 'var(--basalt-deepest)';
            btn.textContent = '[ Calculating EIG... ]';
            
            // Trigger pulse on the engine to show Markov Blanket interaction
            const engine = document.getElementById('layer-epistemic');
            engine.classList.add('pulse');
            
            setTimeout(() => {
                btn.style.background = 'transparent';
                btn.style.color = 'var(--copper-flare)';
                btn.textContent = '[ Action: Sync Epistemic Engine ]';
                engine.classList.remove('pulse');
                
                // Simulate graph update by recoloring a node
                const nodes = document.querySelectorAll('.node.unexplored');
                if (nodes.length > 0) {
                    const randomNode = nodes[Math.floor(Math.random() * nodes.length)];
                    randomNode.classList.remove('unexplored');
                    randomNode.classList.add('in-progress');
                }
            }, 1500);
        });
    }
}
