// AIF Commons — Foraging Score
// Computes epistemic curiosity score for un-studied concepts.

import { state } from '../../state.js';

export function computeForagingScore(nodeId) {
  const neighbors = state.links
    .filter(l => (l.source.id || l.source) === nodeId || (l.target.id || l.target) === nodeId)
    .map(l => (l.source.id || l.source) === nodeId ? (l.target.id || l.target) : (l.source.id || l.source));

  if (neighbors.length === 0) return 0;

  const allBooks = window.__aifBooksData || [];
  const neighborScores = neighbors.map(nId => {
    let count = 0;
    allBooks.forEach(book => {
      (book.chapters || []).forEach(ch => {
        if ((ch.concepts || []).includes(nId)) count++;
      });
    });
    return Math.log(count + 1);
  });

  const avg = neighborScores.reduce((s, v) => s + v, 0) / neighborScores.length;
  // Normalize to 0–1
  return Math.min(avg / Math.log(10), 1);
}

export function getTopBlinspots(n = 5) {
  const allBooks = window.__aifBooksData || [];
  const studiedConcepts = new Set();
  allBooks.forEach(book => {
    const completed = state.completedChapters[book.book] || [];
    (book.chapters || []).forEach(ch => {
      if (completed.includes(ch.index)) {
        (ch.concepts || []).forEach(c => studiedConcepts.add(c));
      }
    });
  });

  return state.nodes
    .filter(node => !studiedConcepts.has(node.id))
    .map(node => ({ node, score: computeForagingScore(node.id) }))
    .sort((a, b) => b.score - a.score)
    .slice(0, n);
}
