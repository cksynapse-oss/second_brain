const { invoke } = window.__TAURI__.core;

export async function initSensoryFeed() {
    const container = document.querySelector('#layer-sensory .panel');
    if (!container) return;

    try {
        const jsonStr = await invoke('fetch_field_pulse');
        const data = JSON.parse(jsonStr);

        let html = '<h3 style="color: var(--amber-node); margin-bottom: 12px;">Field Pulse</h3>';
        html += '<div style="display: flex; flex-direction: column; gap: 12px;">';

        data.forEach(item => {
            let color = 'var(--text-primary)';
            if (item.category === 'Policy Refinement') color = 'var(--copper-bright)';
            if (item.category === 'Anomaly') color = 'var(--amber-bright)';

            html += `
                <div style="border-left: 2px solid ${color}; padding-left: 10px; background: rgba(0,0,0,0.2); border-radius: 0 4px 4px 0; padding-top: 8px; padding-bottom: 8px;">
                    <div style="font-family: var(--font-mono); font-size: 0.75rem; color: var(--text-secondary); margin-bottom: 4px;">
                        ${item.source} &bull; ${item.date}
                    </div>
                    <div style="font-size: 0.9rem; font-weight: 500; color: ${color};">
                        ${item.title}
                    </div>
                    <div style="font-size: 0.75rem; color: var(--copper-dim); margin-top: 4px;">
                        [${item.category}] Surprise: ${item.surprise_score}
                    </div>
                </div>
            `;
        });

        html += '</div>';
        container.innerHTML = html;
        
        // Trigger Markov Blanket pulse effect to indicate new sensory influx
        const sensoryLayer = document.getElementById('layer-sensory');
        sensoryLayer.classList.add('pulse');
        setTimeout(() => sensoryLayer.classList.remove('pulse'), 4000);

    } catch (error) {
        console.error("Failed to fetch field pulse:", error);
        container.innerHTML += `<p style="color:red">Sensory connection failed.</p>`;
    }
}
