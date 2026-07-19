

export async function initEpistemicEngine() {
  const container = document.getElementById('d3-container');
  if (!container) return;

  // Clear placeholder
  container.innerHTML = '';

  const width = container.clientWidth || 600;
  const height = container.clientHeight || 800;

  try {
    const response = await fetch('./data/library.json');
    const data = await response.json();

    const svg = d3.select('#d3-container')
      .append('svg')
      .attr('width', '100%')
      .attr('height', '100%')
      .attr('viewBox', [0, 0, width, height]);

    // Graph setup
    const simulation = d3.forceSimulation(data.nodes)
      .force('link', d3.forceLink(data.links).id(d => d.id).distance(120))
      .force('charge', d3.forceManyBody().strength(-400))
      .force('center', d3.forceCenter(width / 2, height / 2))
      .force('collide', d3.forceCollide().radius(40));

    // Links
    const link = svg.append('g')
      .attr('class', 'links')
      .selectAll('line')
      .data(data.links)
      .enter().append('line')
      .attr('class', 'link')
      .attr('stroke-width', 1.5);

    // Nodes
    const node = svg.append('g')
      .attr('class', 'nodes')
      .selectAll('circle')
      .data(data.nodes)
      .enter().append('circle')
      .attr('class', d => `node ${d.status}`)
      .attr('r', d => d.weight * 3) // Node size based on epistemic weight
      .call(d3.drag()
        .on('start', dragstarted)
        .on('drag', dragged)
        .on('end', dragended));

    // Labels
    const label = svg.append('g')
      .attr('class', 'labels')
      .selectAll('text')
      .data(data.nodes)
      .enter().append('text')
      .attr('class', 'node-label')
      .attr('dy', 20)
      .attr('dx', -10)
      .text(d => d.label);

    // Simulation tick
    simulation.on('tick', () => {
      link
        .attr('x1', d => d.source.x)
        .attr('y1', d => d.source.y)
        .attr('x2', d => d.target.x)
        .attr('y2', d => d.target.y);

      node
        .attr('cx', d => d.x)
        .attr('cy', d => d.y);

      label
        .attr('x', d => d.x)
        .attr('y', d => d.y);
    });

    // Tooltip / Metadata Display
    node.on('click', (event, d) => {
      console.log('Node clicked:', d);
      // Temporary basic alert; later will update Deep Work Core panel
      alert(`[${d.status.toUpperCase()}] ${d.label}\n\n${d.description}`);
    });

    // Drag functions
    function dragstarted(event, d) {
      if (!event.active) simulation.alphaTarget(0.3).restart();
      d.fx = d.x;
      d.fy = d.y;
    }

    function dragged(event, d) {
      d.fx = event.x;
      d.fy = event.y;
    }

    function dragended(event, d) {
      if (!event.active) simulation.alphaTarget(0);
      d.fx = null;
      d.fy = null;
    }

  } catch (error) {
    console.error("Failed to load epistemic engine data:", error);
    container.innerHTML = `<p class="placeholder-text" style="color: red;">Error loading graph data.</p>`;
  }
}
