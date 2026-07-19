export async function initNetworkGraph() {
  const container = document.getElementById('panel-network-graph');
  if (!container) return;

  // Clear previous rendering if any
  container.innerHTML = '<h2>Network Graph</h2><div id="network-canvas" style="width:100%; height:calc(100vh - 100px);"></div>';
  const canvas = document.getElementById('network-canvas');

  try {
    const res = await fetch('/src/data/network.json');
    const data = await res.json();
    
    const width = canvas.clientWidth || 800;
    const height = canvas.clientHeight || 600;

    const color = d3.scaleOrdinal()
      .domain([1, 2, 3])
      .range(["var(--copper-flare)", "var(--amber-glow)", "var(--copper-dim)"]);

    const simulation = d3.forceSimulation(data.nodes)
        .force("link", d3.forceLink(data.links).id(d => d.id).distance(120))
        .force("charge", d3.forceManyBody().strength(-400))
        .force("center", d3.forceCenter(width / 2, height / 2));

    const svg = d3.select("#network-canvas").append("svg")
        .attr("width", "100%")
        .attr("height", "100%")
        .call(d3.zoom().on("zoom", (event) => {
          g.attr("transform", event.transform);
        }));

    const g = svg.append("g");

    const link = g.append("g")
        .attr("stroke", "var(--copper-thread)")
        .attr("stroke-opacity", 0.6)
      .selectAll("line")
      .data(data.links)
      .join("line")
        .attr("stroke-width", d => Math.sqrt(d.value));

    const node = g.append("g")
        .attr("stroke", "var(--basalt-deepest)")
        .attr("stroke-width", 2)
      .selectAll("circle")
      .data(data.nodes)
      .join("circle")
        .attr("r", d => d.val)
        .attr("fill", d => color(d.group))
        .call(drag(simulation));

    node.append("title")
        .text(d => d.id);

    const labels = g.append("g")
        .selectAll("text")
        .data(data.nodes)
        .join("text")
        .text(d => d.id)
        .attr("font-family", "var(--font-mono)")
        .attr("font-size", "11px")
        .attr("fill", "var(--text-secondary)")
        .attr("dx", 15)
        .attr("dy", 4);

    simulation.on("tick", () => {
      link
          .attr("x1", d => d.source.x)
          .attr("y1", d => d.source.y)
          .attr("x2", d => d.target.x)
          .attr("y2", d => d.target.y);

      node
          .attr("cx", d => d.x)
          .attr("cy", d => d.y);
          
      labels
          .attr("x", d => d.x)
          .attr("y", d => d.y);
    });

    // Drag behavior
    function drag(simulation) {
      function dragstarted(event) {
        if (!event.active) simulation.alphaTarget(0.3).restart();
        event.subject.fx = event.subject.x;
        event.subject.fy = event.subject.y;
      }
      function dragged(event) {
        event.subject.fx = event.x;
        event.subject.fy = event.y;
      }
      function dragended(event) {
        if (!event.active) simulation.alphaTarget(0);
        event.subject.fx = null;
        event.subject.fy = null;
      }
      return d3.drag()
          .on("start", dragstarted)
          .on("drag", dragged)
          .on("end", dragended);
    }
  } catch (e) {
    console.error("Failed to load network graph", e);
  }
}
