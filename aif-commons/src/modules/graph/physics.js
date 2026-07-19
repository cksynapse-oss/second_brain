// AIF Commons — Graph Physics
// D3 simulation configuration. Aggressive alpha decay → nodes lock in ~400ms.

export function createSimulation(nodes, links, width, height) {
  const { forceSimulation, forceLink, forceManyBody, forceCenter, forceCollide } = window.d3;

  return forceSimulation(nodes)
    .alphaDecay(0.05)          // Aggressive decay → settles fast
    .alphaMin(0.001)
    .velocityDecay(0.4)
    .force('link', forceLink(links)
      .id(d => d.id)
      .distance(d => {
        // Longer edges between distant categories
        if (d.source.category !== d.target.category) return 160;
        return 100;
      })
      .strength(0.5))
    .force('charge', forceManyBody()
      .strength(d => -300 - nodeRadius(d) * 15)
      .distanceMax(400))
    .force('center', forceCenter(width / 2, height / 2).strength(0.05))
    .force('collide', forceCollide().radius(d => nodeRadius(d) + 8).strength(0.7));
}

export function nodeRadius(d) {
  // Log-transform law: R = log(chapterCount + 1) * 4 + 6
  const c = d.chapterCount || 0;
  return Math.log(c + 1) * 4 + 6;
}

export const CATEGORY_COLORS = {
  fep:      '#D97706',
  mdp:      '#B45309',
  dem:      '#4B5563',
  bio:      '#059669',
  resource: '#7C3AED',
};

export function nodeColor(d) {
  return CATEGORY_COLORS[d.category] || CATEGORY_COLORS.fep;
}
