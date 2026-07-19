export async function initParadigmMap() {
  const container = document.getElementById('panel-paradigm-map');
  if (!container) return;

  container.innerHTML = '<h2>Paradigm Map</h2><div id="paradigm-canvas" style="width:100%; height:calc(100vh - 100px); overflow: hidden;"></div>';
  const canvas = document.getElementById('paradigm-canvas');

  try {
    const res = await fetch('/src/data/paradigm.json');
    const data = await res.json();
    
    const width = canvas.clientWidth || 800;
    const height = canvas.clientHeight || 800;
    
    // Configure hierarchical tree spacing
    const dx = 40;
    const dy = 200; 
    const margin = {top: 40, right: 120, bottom: 40, left: 120};

    const tree = d3.tree().nodeSize([dx, dy]);
    const diagonal = d3.linkHorizontal().x(d => d.y).y(d => d.x);

    const root = d3.hierarchy(data);
    root.x0 = height / 2;
    root.y0 = 0;
    
    // Assign IDs and collapse after root's direct children
    root.descendants().forEach((d, i) => {
      d.id = i;
      d._children = d.children;
      if (d.depth > 1) d.children = null;
    });

    const svg = d3.select("#paradigm-canvas").append("svg")
        .attr("width", "100%")
        .attr("height", "100%")
        .attr("viewBox", [-margin.left, -margin.top, width, height])
        .attr("style", "max-width: 100%; height: auto; font: 12px var(--font-mono); user-select: none;")
        .call(d3.zoom().on("zoom", (event) => {
          g.attr("transform", event.transform);
        }));

    const g = svg.append("g");

    const gLink = g.append("g")
        .attr("fill", "none")
        .attr("stroke", "var(--copper-thread)")
        .attr("stroke-opacity", 0.4)
        .attr("stroke-width", 1.5);

    const gNode = g.append("g")
        .attr("cursor", "pointer")
        .attr("pointer-events", "all");

    function update(event, source) {
      const duration = event?.altKey ? 2500 : 350;
      const nodes = root.descendants().reverse();
      const links = root.links();

      tree(root);

      let left = root;
      let right = root;
      root.eachBefore(node => {
        if (node.x < left.x) left = node;
        if (node.x > right.x) right = node;
      });

      const trans = svg.transition().duration(duration);

      const node = gNode.selectAll("g")
        .data(nodes, d => d.id);

      const nodeEnter = node.enter().append("g")
          .attr("transform", d => `translate(${source.y0},${source.x0})`)
          .attr("fill-opacity", 0)
          .attr("stroke-opacity", 0)
          .on("click", (event, d) => {
            d.children = d.children ? null : d._children;
            update(event, d);
          });

      nodeEnter.append("circle")
          .attr("r", 7)
          .attr("fill", d => d._children ? "var(--amber-node)" : "var(--copper-flare)")
          .attr("stroke-width", 2)
          .attr("stroke", "var(--basalt-deepest)");

      nodeEnter.append("text")
          .attr("dy", "0.31em")
          .attr("x", d => d._children ? -12 : 12)
          .attr("text-anchor", d => d._children ? "end" : "start")
          .text(d => d.data.name)
          .attr("fill", "var(--text-primary)")
          .clone(true).lower()
          .attr("stroke", "var(--basalt-deepest)")
          .attr("stroke-width", 4);

      const nodeUpdate = node.merge(nodeEnter).transition(trans)
          .attr("transform", d => `translate(${d.y},${d.x})`)
          .attr("fill-opacity", 1)
          .attr("stroke-opacity", 1);

      const nodeExit = node.exit().transition(trans).remove()
          .attr("transform", d => `translate(${source.y},${source.x})`)
          .attr("fill-opacity", 0)
          .attr("stroke-opacity", 0);

      const link = gLink.selectAll("path")
        .data(links, d => d.target.id);

      const linkEnter = link.enter().append("path")
          .attr("d", d => {
            const o = {x: source.x0, y: source.y0};
            return diagonal({source: o, target: o});
          });

      link.merge(linkEnter).transition(trans)
          .attr("d", diagonal);

      link.exit().transition(trans).remove()
          .attr("d", d => {
            const o = {x: source.x, y: source.y};
            return diagonal({source: o, target: o});
          });

      root.eachBefore(d => {
        d.x0 = d.x;
        d.y0 = d.y;
      });
    }

    update(null, root);

    // Initial centering
    svg.call(d3.zoom().transform, d3.zoomIdentity.translate(margin.left, height / 2));

  } catch (e) {
    console.error("Failed to load paradigm map", e);
  }
}
