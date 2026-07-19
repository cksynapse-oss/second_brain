// AIF Commons — CSV Parser
// Converts the Institute's ontology CSVs into the internal graph JSON format.
// Column names are inferred heuristically since the CSV format may evolve.

const CATEGORY_MAP = {
  'fep': 'fep', 'free energy': 'fep', 'core': 'fep', 'markov': 'fep',
  'mdp': 'mdp', 'discrete': 'mdp', 'pomdp': 'mdp', 'policy': 'mdp',
  'dem': 'dem', 'continuous': 'dem', 'generalized': 'dem', 'langevin': 'dem',
  'bio': 'bio', 'biology': 'bio', 'self-org': 'bio', 'autopoiesis': 'bio',
};

function detectCategory(term, domain) {
  const combined = `${term} ${domain}`.toLowerCase();
  for (const [key, cat] of Object.entries(CATEGORY_MAP)) {
    if (combined.includes(key)) return cat;
  }
  return 'fep'; // default
}

function parseCSV(text) {
  const lines = text.trim().split('\n');
  if (lines.length === 0) return [];
  const headers = lines[0].split(',').map(h => h.trim().replace(/^"|"$/g, '').toLowerCase());
  return lines.slice(1).map(line => {
    // Handle quoted fields with commas inside them
    const cols = [];
    let current = '';
    let inQuotes = false;
    for (const ch of line) {
      if (ch === '"') { inQuotes = !inQuotes; }
      else if (ch === ',' && !inQuotes) { cols.push(current.trim()); current = ''; }
      else { current += ch; }
    }
    cols.push(current.trim());
    const obj = {};
    headers.forEach((h, i) => { obj[h] = (cols[i] || '').replace(/^"|"$/g, '').trim(); });
    return obj;
  }).filter(row => Object.values(row).some(v => v !== ''));
}

function findCol(headers, ...candidates) {
  for (const c of candidates) {
    const match = headers.find(h => h.includes(c.toLowerCase()));
    if (match) return match;
  }
  return null;
}

export function parseOntologyCSV(termsText, defsText) {
  const nodes = [];
  const links = [];
  const nodeIds = new Set();

  // Parse definitions CSV (richer data)
  try {
    const rows = parseCSV(defsText);
    if (rows.length === 0) throw new Error('Empty defs CSV');
    const headers = Object.keys(rows[0]);
    const termCol = findCol(headers, 'term', 'concept', 'name');
    const defCol = findCol(headers, 'definition', 'primary def', 'def');
    const altCol = findCol(headers, 'alternative', 'proposed', 'alt');
    const domainCol = findCol(headers, 'domain', 'category', 'type', 'class');
    const mathCol = findCol(headers, 'math', 'symbol', 'formula', 'equation');
    const connCol = findCol(headers, 'connection', 'related', 'link');

    rows.forEach(row => {
      const id = row[termCol];
      if (!id || id.length < 2) return;
      if (nodeIds.has(id)) return;
      nodeIds.add(id);

      const domain = row[domainCol] || '';
      nodes.push({
        id,
        category: detectCategory(id, domain),
        definition: row[defCol] || '',
        alt_definition: row[altCol] || '',
        math: row[mathCol] || null,
        symbol: row[mathCol] ? row[mathCol].split('=')[0].trim() : null,
      });

      // Parse connections column for edges
      const conns = row[connCol] || '';
      conns.split(/[;,|]/).map(s => s.trim()).filter(Boolean).forEach(target => {
        if (target && target !== id) {
          links.push({ source: id, target, relation: 'related-to' });
        }
      });
    });
  } catch (_) {
    // Fall back to terms-only CSV
    try {
      const rows = parseCSV(termsText);
      const headers = Object.keys(rows[0] || {});
      const termCol = findCol(headers, 'term', 'concept', 'name') || headers[0];
      rows.forEach(row => {
        const id = row[termCol];
        if (!id || id.length < 2 || nodeIds.has(id)) return;
        nodeIds.add(id);
        nodes.push({ id, category: detectCategory(id, ''), definition: '', alt_definition: '', math: null });
      });
    } catch (_) { /* both failed */ }
  }

  return { nodes, links };
}
