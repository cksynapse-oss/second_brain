// AIF Commons — Graph Renderer
// D3 force-directed graph. Nodes pin on drag. Cmd+click unpins.
// Highlight subgraph on click. Dim everything else.

import * as d3 from 'd3';
import { state, emit } from '../../state.js';
import { createSimulation, nodeRadius, nodeColor } from './physics.js';
import { renderInspector, clearInspector } from './inspector.js';

window.d3 = d3; // expose for physics.js

let svg, gMain, simulation, nodeSelection, linkSelection, labelSelection;
let currentWidth = 0, currentHeight = 0;

export function initGraph(containerEl) {
  containerEl.innerHTML = '';
  currentWidth = containerEl.clientWidth;
  currentHeight = containerEl.clientHeight;

  svg = d3.select(containerEl).append('svg')
    .attr('width', '100%')
    .attr('height', '100%');

  const defs = svg.append('defs');
  // Pin indicator ring filter
  defs.append('filter').attr('id', 'pinGlow')
    .append('feDropShadow')
    .attr('dx', 0).attr('dy', 0).attr('stdDeviation', 2)
    .attr('flood-color', '#D97706').attr('flood-opacity', 0.6);

  // Zoom + pan
  const zoom = d3.zoom()
    .scaleExtent([0.15, 4])
    .on('zoom', e => gMain.attr('transform', e.transform));
  svg.call(zoom);

  gMain = svg.append('g');

  const gLinks = gMain.append('g').attr('class', 'links');
  const gNodes = gMain.append('g').attr('class', 'nodes');
  const gLabels = gMain.append('g').attr('class', 'labels');

  const nodes = state.nodes.map(d => ({ ...d }));
  const nodeMap = new Map(nodes.map(n => [n.id, n]));

  // Resolve links to objects
  const links = state.links
    .map(l => ({
      source: nodeMap.get(l.source) || l.source,
      target: nodeMap.get(l.target) || l.target,
      relation: l.relation,
    }))
    .filter(l => l.source && l.target);

  // Annotate nodes with chapter count for log-scale sizing
  annotateChapterCounts(nodes);

  simulation = createSimulation(nodes, links, currentWidth, currentHeight);

  // Render links
  linkSelection = gLinks.selectAll('line')
    .data(links)
    .join('line')
    .attr('stroke', '#2e3040')
    .attr('stroke-width', 1.2)
    .attr('stroke-opacity', 0.7)
    .attr('stroke-dasharray', l => isMathRelation(l.relation) ? null : '4, 4');

  // Render nodes
  nodeSelection = gNodes.selectAll('circle')
    .data(nodes)
    .join('circle')
    .attr('r', d => nodeRadius(d))
    .attr('fill', d => nodeColor(d))
    .attr('stroke', '#0a0a0f')
    .attr('stroke-width', 1.5)
    .style('cursor', 'pointer')
    .on('click', onNodeClick)
    .on('dblclick', onNodeDblClick)
    .call(buildDrag());

  // Render labels
  labelSelection = gLabels.selectAll('text')
    .data(nodes)
    .join('text')
    .text(d => d.id)
    .attr('font-family', 'var(--font-mono)')
    .attr('font-size', '10px')
    .attr('fill', 'var(--text-muted)')
    .attr('dx', d => nodeRadius(d) + 4)
    .attr('dy', '0.35em')
    .style('pointer-events', 'none')
    .style('user-select', 'none');

  simulation.on('tick', () => {
    linkSelection
      .attr('x1', d => d.source.x).attr('y1', d => d.source.y)
      .attr('x2', d => d.target.x).attr('y2', d => d.target.y);
    nodeSelection.attr('cx', d => d.x).attr('cy', d => d.y);
    labelSelection.attr('x', d => d.x).attr('y', d => d.y);
  });

  // Status bar
  simulation.on('end', () => {
    const status = document.getElementById('graph-status');
    if (status) status.textContent = `${nodes.length} concepts · ${links.length} connections · ontology live from github`;
  });

  // View filter toggle buttons
  document.getElementById('btn-filter-all')?.addEventListener('click', () => setFilter('browse'));
  document.getElementById('btn-filter-chapter')?.addEventListener('click', () => setFilter('chapter'));

  // Cross-module events
  emit('graph-ready', { nodeCount: nodes.length });
}

// ── Node interaction ──────────────────────────────────────────────────────────

function onNodeClick(event, d) {
  event.stopPropagation();
  state.activeConceptId = d.id;
  highlightNeighborhood(d.id);
  renderInspector(d.id);
  emit('concept-selected', d.id);
}

function onNodeDblClick(event, d) {
  event.stopPropagation();
  // Unpin
  d.fx = null; d.fy = null;
  state.pinnedNodes.delete(d.id);
  d3.select(event.currentTarget).attr('stroke', '#0a0a0f').attr('stroke-width', 1.5);
  simulation.alphaTarget(0.05).restart();
  setTimeout(() => simulation.alphaTarget(0), 600);
}

// Click on canvas background → clear selection
svg?.on('click', () => {
  state.activeConceptId = null;
  clearHighlight();
  clearInspector();
});

// ── Highlight neighborhood ────────────────────────────────────────────────────

function highlightNeighborhood(nodeId) {
  if (!nodeSelection) return;
  const neighborIds = new Set([nodeId]);
  state.links.forEach(l => {
    const s = l.source.id || l.source;
    const t = l.target.id || l.target;
    if (s === nodeId) neighborIds.add(t);
    if (t === nodeId) neighborIds.add(s);
  });
  state.highlightedIds = neighborIds;
  applyHighlight(neighborIds);
}

function clearHighlight() {
  state.highlightedIds = new Set();
  if (!nodeSelection) return;
  nodeSelection
    .attr('fill', d => nodeColor(d))
    .attr('fill-opacity', 1)
    .attr('stroke', '#0a0a0f')
    .attr('stroke-width', 1.5);
    
  linkSelection
    .attr('stroke-opacity', 0.7)
    .attr('stroke', '#2e3040')
    .attr('stroke-dasharray', l => isMathRelation(l.relation) ? null : '4, 4');
    
  labelSelection.attr('fill', 'var(--text-muted)').attr('fill-opacity', 1);
}

function applyHighlight(neighborIds) {
  if (!nodeSelection) return;
  
  // Semantic Edge Illumination: 
  // - Contrast-safe dimming: Desaturate inactive nodes to #4B5563 (passes 4.5:1 against #0a0a0f canvas) instead of dropping opacity massively.
  nodeSelection
    .attr('fill', d => neighborIds.has(d.id) ? nodeColor(d) : '#4B5563')
    .attr('fill-opacity', d => neighborIds.has(d.id) ? 1 : 0.6)
    .attr('stroke', d => d.id === state.activeConceptId ? '#D97706' : '#0a0a0f')
    .attr('stroke-width', d => d.id === state.activeConceptId ? 2.5 : 1.5);

  linkSelection
    .attr('stroke-opacity', l => {
      const s = l.source.id || l.source;
      const t = l.target.id || l.target;
      return (neighborIds.has(s) && neighborIds.has(t)) ? 1 : 0.05;
    })
    .attr('stroke', l => {
      const s = l.source.id || l.source;
      const t = l.target.id || l.target;
      return (s === state.activeConceptId || t === state.activeConceptId) ? '#b8845a' : '#2e3040';
    })
    .attr('stroke-dasharray', l => isMathRelation(l.relation) ? null : '4, 4');

  labelSelection
    .attr('fill', d => {
      if (d.id === state.activeConceptId) return '#e8b84a';
      if (neighborIds.has(d.id)) return 'var(--text-secondary)';
      return '#4B5563'; // contrast-safe inactive label
    })
    .attr('fill-opacity', 1);
}

function isMathRelation(rel) {
  const mathRels = ['derives-from', 'operationalized-by', 'mathematical', 'formulation'];
  return mathRels.includes(rel);
}

// ── Navigate to concept (from omni-search or inspector chip click) ────────────

export function navigateToConcept(id) {
  if (!nodeSelection || !svg) return;
  const node = state.nodes.find(n => n.id === id);
  if (!node) return;

  state.activeConceptId = id;
  highlightNeighborhood(id);
  renderInspector(id);

  // Snap camera to node, no elastic bounce
  const scale = 1.4;
  const tx = currentWidth / 2 - scale * node.x;
  const ty = currentHeight / 2 - scale * node.y;
  svg.transition().duration(500).ease(d3.easeCubicOut)
    .call(d3.zoom().transform, d3.zoomIdentity.translate(tx, ty).scale(scale));
}

// ── Filter by chapter ─────────────────────────────────────────────────────────

export function filterByChapterConcepts(conceptIds) {
  if (!nodeSelection) return;
  const ids = new Set(conceptIds);
  nodeSelection.attr('fill-opacity', d => ids.has(d.id) ? 1 : 0.1);
  linkSelection.attr('stroke-opacity', l => {
    const s = l.source.id || l.source;
    const t = l.target.id || l.target;
    return (ids.has(s) && ids.has(t)) ? 0.8 : 0.05;
  });
  labelSelection.attr('fill-opacity', d => ids.has(d.id) ? 1 : 0.08);
}

export function clearFilter() {
  if (!nodeSelection) return;
  nodeSelection.attr('fill-opacity', 1);
  linkSelection.attr('stroke-opacity', 0.7);
  labelSelection.attr('fill-opacity', 1);
}

function setFilter(mode) {
  state.filterMode = mode;
  document.querySelectorAll('.graph-btn').forEach(b => b.classList.remove('active'));
  if (mode === 'browse') {
    clearFilter();
    document.getElementById('btn-filter-all')?.classList.add('active');
  } else if (mode === 'chapter') {
    document.getElementById('btn-filter-chapter')?.classList.add('active');
    emit('request-chapter-filter', null);
  }
}

// ── Drag behavior ─────────────────────────────────────────────────────────────

function buildDrag() {
  return d3.drag()
    .on('start', (event, d) => {
      if (!event.active) simulation.alphaTarget(0.1).restart();
      d.fx = d.x; d.fy = d.y;
    })
    .on('drag', (event, d) => {
      d.fx = event.x; d.fy = event.y;
    })
    .on('end', (event, d) => {
      if (!event.active) simulation.alphaTarget(0);
      // Keep pinned — user must dblclick to unpin
      state.pinnedNodes.add(d.id);
      d3.select(event.sourceEvent.target)
        .attr('stroke', '#4B5563')
        .attr('stroke-width', 2);
    });
}

// ── Annotation helpers ────────────────────────────────────────────────────────

function annotateChapterCounts(nodes) {
  const allBooks = window.__aifBooksData || [];
  const counts = new Map();
  allBooks.forEach(book => {
    (book.chapters || []).forEach(ch => {
      (ch.concepts || []).forEach(c => {
        counts.set(c, (counts.get(c) || 0) + 1);
      });
    });
  });
  nodes.forEach(n => { n.chapterCount = counts.get(n.id) || 0; });
}
