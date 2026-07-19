import React, { useState, useEffect, useMemo, useCallback } from 'react';
import SpatialCanvas from './components/SpatialCanvas';

// --- INITIAL ACTIVE INFERENCE ARCHITECTURE ---
const initialNodes = [
  { id: 'glassbox', title: 'Glassbox', isProject: true, desc: 'Visual Flutter app builder & APK generator' },
  { id: 'corteon', title: 'Corteon', isProject: true, desc: 'Multimodal pen & agentic hardware hub' },
  { id: 'salience', title: 'Salience Engine', isProject: true, desc: 'Active Inference information foraging system' },
  { id: 'scifi', title: 'Sim Book Project', isProject: true, desc: 'Hard sci-fi novel on multiplayer simulation architectures' },
  
  { id: 'fep', title: 'Free Energy Principle', isProject: false, desc: 'Variational inference framework minimizing surprise' },
  { id: 'calm_tech', title: 'Calm Technology', isProject: false, desc: 'Interfaces that respect human attentional limits' },
  { id: 'deterministic', title: 'Deterministic Gen', isProject: false, desc: 'Canvas-to-code structural validation protocols' },
  { id: 'neuro', title: 'Neurodivergent Design', isProject: false, desc: 'Adaptive cognitive state interfaces' }
];

const initialLinks = [
  { source: 'salience', target: 'fep' },
  { source: 'corteon', target: 'calm_tech' },
  { source: 'glassbox', target: 'deterministic' },
  { source: 'glassbox', target: 'neuro' },
  { source: 'corteon', target: 'neuro' },
  { source: 'scifi', target: 'fep' }
];

// --- 3D THEMATIC RGB GRAPH COLOR SCHEMES ---
const themePalette = {
  obsidian: {
    accent: '#06b6d4',
    accentGlow: 'rgba(6, 182, 212, 0.45)',
    projectNode: '#6366f1',
    projectEmissive: '#4338ca',
    conceptNode: '#0d9488',
    conceptEmissive: '#0f766e'
  },
  gold: {
    accent: '#f59e0b',
    accentGlow: 'rgba(245, 158, 11, 0.45)',
    projectNode: '#ea580c',
    projectEmissive: '#c2410c',
    conceptNode: '#d97706',
    conceptEmissive: '#b45309'
  },
  solar: {
    accent: '#d946ef',
    accentGlow: 'rgba(217, 70, 239, 0.45)',
    projectNode: '#ec4899',
    projectEmissive: '#be185d',
    conceptNode: '#8b5cf6',
    conceptEmissive: '#6d28d9'
  },
  matrix: {
    accent: '#22c55e',
    accentGlow: 'rgba(34, 197, 94, 0.5)',
    projectNode: '#16a34a',
    projectEmissive: '#15803d',
    conceptNode: '#15803d',
    conceptEmissive: '#166534'
  }
};

export default function App() {
  // Nodes, links and environment variables state
  const [nodes, setNodes] = useState(initialNodes);
  const [links, setLinks] = useState(initialLinks);
  const [theme, setTheme] = useState('obsidian');
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [rightHudOpen, setRightHudOpen] = useState(true);
  
  // Dynamic Force parameters state
  const [chargeStrength, setChargeStrength] = useState(-20);
  const [linkDistance, setLinkDistance] = useState(2.3);
  const [autoRotate, setAutoRotate] = useState(true);

  // New Node Form fields
  const [newNodeId, setNewNodeId] = useState('');
  const [newNodeTitle, setNewNodeTitle] = useState('');
  const [newNodeDesc, setNewNodeDesc] = useState('');
  const [newNodeIsProject, setNewNodeIsProject] = useState(false);
  const [connectToNodeId, setConnectToNodeId] = useState('');

  // Live Telemetry Logs for FEP Foraging simulation
  const [logs, setLogs] = useState([
    { id: 1, time: '12:50:02', text: 'Variational Surprise Bound set at F = 1.000', value: '1.000' },
    { id: 2, time: '12:50:04', text: 'Sensory observations aligned with generative density', value: '0.942' },
    { id: 3, time: '12:50:08', text: 'Information foraging loop initialized successfully.', value: 'OK' }
  ]);
  const [surpriseVal, setSurpriseVal] = useState(0.854);
  const [activeForagingNode, setActiveForagingNode] = useState(null);

  // Periodic FEP surprise tracking update loop
  useEffect(() => {
    const timer = setInterval(() => {
      const delta = (Math.random() - 0.5) * 0.05;
      setSurpriseVal(prev => {
        const next = Math.max(0.12, Math.min(1.2, prev + delta));
        
        // Add log entry dynamically
        const date = new Date();
        const timeStr = date.toTimeString().split(' ')[0];
        
        setLogs(l => [
          {
            id: Date.now(),
            time: timeStr,
            text: `Attentional entropy adjusted: surprises minimize. F-bound`,
            value: next.toFixed(3)
          },
          ...l.slice(0, 15) // Keep last 15 entries
        ]);
        
        return next;
      });
    }, 4500);

    return () => clearInterval(timer);
  }, []);

  // Update dynamic telemetry log when a user hovers a node
  const handleHoverChange = useCallback((node) => {
    setActiveForagingNode(node);
    if (node) {
      const date = new Date();
      const timeStr = date.toTimeString().split(' ')[0];
      setLogs(l => [
        {
          id: Date.now(),
          time: timeStr,
          text: `Foraging state focused: minimized variational error for [${node.title.toUpperCase()}]`,
          value: '0.015'
        },
        ...l
      ]);
    }
  }, []);

  // Hot-swapping environment theme handlers
  const handleThemeChange = (newTheme) => {
    setTheme(newTheme);
    document.documentElement.setAttribute('data-theme', newTheme);
  };

  // Node registration form action
  const handleAddNode = (e) => {
    e.preventDefault();
    if (!newNodeId || !newNodeTitle) return;

    // Verify uniqueness
    if (nodes.some(n => n.id === newNodeId)) {
      alert(`Node ID "${newNodeId}" is already mapped in generative network.`);
      return;
    }

    const createdNode = {
      id: newNodeId,
      title: newNodeTitle,
      desc: newNodeDesc || 'Custom structural mapping concept.',
      isProject: newNodeIsProject
    };

    // Append Node state
    setNodes(prev => [...prev, createdNode]);

    // Draw connecting link if selected
    if (connectToNodeId) {
      setLinks(prev => [
        ...prev,
        { source: createdNode.id, target: connectToNodeId }
      ]);
    }

    // Telemetry logged
    const date = new Date();
    const timeStr = date.toTimeString().split(' ')[0];
    setLogs(l => [
      {
        id: Date.now(),
        time: timeStr,
        text: `Registered new node entity [${newNodeTitle.toUpperCase()}] mapped to [${connectToNodeId || 'none'}]`,
        value: 'NEW'
      },
      ...l
    ]);

    // Reset inputs
    setNewNodeId('');
    setNewNodeTitle('');
    setNewNodeDesc('');
    setNewNodeIsProject(false);
    setConnectToNodeId('');
  };

  // Pre-calculate theme RGB hex parameters for R3F Canvas Standard Material injection
  const currentThemeColors = useMemo(() => {
    return themePalette[theme];
  }, [theme]);

  return (
    <>
      {/* Sci-fi Aesthetic Overlays */}
      <div className="hud-grid"></div>
      <div className="scanline-overlay"></div>
      
      {/* HUD Telemetry Crosshair */}
      <div className="hud-crosshair"></div>
      
      {/* HUD Watermark centered */}
      <div className="hud-watermark">
        ACTIVE INFERENCE // TELEMETRY Blueprint NODE ENGINE
      </div>

      {/* --- COLLAPSIBLE LEFT blue-side TERMINAL blue-sidebar --- */}
      {sidebarOpen ? (
        <aside className="sidebar cyber-card">
          {/* Tech Grid Corner Accents */}
          <div className="tech-corner c-tl"></div>
          <div className="tech-corner c-tr"></div>
          <div className="tech-corner c-bl"></div>
          <div className="tech-corner c-br"></div>

          <div className="sidebar-header">
            <h1 className="cyber-glow-title">
              <span className="glow-dot"></span>
              SALIENCE GRAPH
            </h1>
            <button 
              className="cyber-btn cyber-btn-sm" 
              onClick={() => setSidebarOpen(false)}
              title="Collapse Panel"
              style={{ padding: '4px 6px' }}
            >
              ◀
            </button>
          </div>

          <div className="sidebar-content">
            {/* System Description */}
            <div className="hud-group">
              <div className="panel-title">SYSTEM PROTOCOL</div>
              <div className="intro-banner">
                <div>Environment: <span className="highlight-text">Variational Space 3D</span></div>
                <div>State: <span style={{ color: '#22c55e', fontWeight: 'bold' }}>Active Foraging</span></div>
                <div>Surprise Bound: <span className="highlight-text">Evaluated</span></div>
              </div>
            </div>

            {/* Visual Environment Themes Selector */}
            <div className="hud-group">
              <div className="panel-title">THEMATIC SPECTRUM</div>
              <div className="theme-selector">
                <button 
                  className={`theme-dot theme-obsidian ${theme === 'obsidian' ? 'active' : ''}`}
                  onClick={() => handleThemeChange('obsidian')}
                >
                  Void
                </button>
                <button 
                  className={`theme-dot theme-gold ${theme === 'gold' ? 'active' : ''}`}
                  onClick={() => handleThemeChange('gold')}
                >
                  Gold
                </button>
                <button 
                  className={`theme-dot theme-solar ${theme === 'solar' ? 'active' : ''}`}
                  onClick={() => handleThemeChange('solar')}
                >
                  Solar
                </button>
                <button 
                  className={`theme-dot theme-matrix ${theme === 'matrix' ? 'active' : ''}`}
                  onClick={() => handleThemeChange('matrix')}
                >
                  Mtrx
                </button>
              </div>
            </div>

            {/* D3 Simulation Physics sliders */}
            <div className="hud-group">
              <div className="panel-title">PHYSICS ENGINE FORCES</div>
              
              <div className="slider-container">
                <div className="slider-lbl-row">
                  <span>Charge repulsion</span>
                  <span className="slider-val">{chargeStrength}</span>
                </div>
                <input 
                  type="range" 
                  min="-60" 
                  max="5" 
                  value={chargeStrength} 
                  onChange={(e) => setChargeStrength(Number(e.target.value))}
                  className="cyber-slider"
                />
              </div>

              <div className="slider-container" style={{ marginTop: '12px' }}>
                <div className="slider-lbl-row">
                  <span>Tension distance</span>
                  <span className="slider-val">{linkDistance.toFixed(1)}</span>
                </div>
                <input 
                  type="range" 
                  min="0.8" 
                  max="4.5" 
                  step="0.1"
                  value={linkDistance} 
                  onChange={(e) => setLinkDistance(Number(e.target.value))}
                  className="cyber-slider"
                />
              </div>

              {/* AutoRotate Orbit camera toggle */}
              <label className="cyber-checkbox-group" style={{ marginTop: '14px' }}>
                <input 
                  type="checkbox" 
                  checked={autoRotate}
                  onChange={(e) => setAutoRotate(e.target.checked)}
                  className="cyber-checkbox"
                />
                <span>Ambient system rotation (Orbit Damping)</span>
              </label>
            </div>

            {/* Dynamic Node Addition Form */}
            <div className="hud-group" style={{ border: 'none' }}>
              <div className="panel-title">REGISTER COGNITIVE ENTITY</div>
              <form onSubmit={handleAddNode} className="cyber-form">
                
                <div className="cyber-input-group">
                  <label className="cyber-label">Anchor identifier (ID)</label>
                  <input 
                    type="text" 
                    placeholder="e.g. active_learning"
                    value={newNodeId}
                    onChange={(e) => setNewNodeId(e.target.value.toLowerCase().replace(/\s+/g, '_'))}
                    required
                    className="cyber-input"
                  />
                </div>

                <div className="cyber-input-group">
                  <label className="cyber-label">Title</label>
                  <input 
                    type="text" 
                    placeholder="e.g. Active Learning"
                    value={newNodeTitle}
                    onChange={(e) => setNewNodeTitle(e.target.value)}
                    required
                    className="cyber-input"
                  />
                </div>

                <div className="cyber-input-group">
                  <label className="cyber-label">Description summary</label>
                  <input 
                    type="text" 
                    placeholder="Brief architectural role"
                    value={newNodeDesc}
                    onChange={(e) => setNewNodeDesc(e.target.value)}
                    className="cyber-input"
                  />
                </div>

                <label className="cyber-checkbox-group">
                  <input 
                    type="checkbox"
                    checked={newNodeIsProject}
                    onChange={(e) => setNewNodeIsProject(e.target.checked)}
                    className="cyber-checkbox"
                  />
                  <span>Project Anchor (Large node)</span>
                </label>

                {/* Predefined node selection to draw connection link instantly */}
                <div className="cyber-input-group">
                  <label className="cyber-label">Link to existing concept</label>
                  <select 
                    value={connectToNodeId} 
                    onChange={(e) => setConnectToNodeId(e.target.value)}
                    className="cyber-select"
                  >
                    <option value="">-- No Direct Link --</option>
                    {nodes.map(node => (
                      <option key={node.id} value={node.id}>
                        {node.title} ({node.isProject ? 'Project' : 'Concept'})
                      </option>
                    ))}
                  </select>
                </div>

                <button type="submit" className="cyber-btn" style={{ marginTop: '5px', width: '100%', justifyContent: 'center' }}>
                  Inject Into Grid ⚛
                </button>
              </form>
            </div>

          </div>
        </aside>
      ) : (
        <button 
          className="hud-trigger-btn"
          onClick={() => setSidebarOpen(true)}
          title="Open System Controls"
        >
          ▶ System Controls
        </button>
      )}

      {/* --- COLLAPSIBLE RIGHT SYSTEM TELEMETRY HUD --- */}
      {rightHudOpen ? (
        <aside className="right-hud cyber-card">
          {/* Tech Grid Corner Accents */}
          <div className="tech-corner c-tl"></div>
          <div className="tech-corner c-tr"></div>
          <div className="tech-corner c-bl"></div>
          <div className="tech-corner c-br"></div>

          <div className="sidebar-header" style={{ padding: '14px 18px' }}>
            <h2 className="cyber-glow-title" style={{ fontSize: '11px', letterSpacing: '1px' }}>
              Telemetry HUD
            </h2>
            <button 
              className="cyber-btn cyber-btn-sm" 
              onClick={() => setRightHudOpen(false)}
              title="Hide Telemetry"
              style={{ padding: '2px 5px' }}
            >
              ▶
            </button>
          </div>

          {/* FEP System Metrics */}
          <div className="stats-grid">
            <div className="stat-box">
              <span className="stat-lbl">Entropic Surprise</span>
              <span className="stat-val" style={{ color: surpriseVal > 0.8 ? '#f43f5e' : 'var(--text-highlight)' }}>
                {surpriseVal.toFixed(3)}
              </span>
            </div>
            <div className="stat-box">
              <span className="stat-lbl">Energy Bound</span>
              <span className="stat-val">
                F &lt; {(surpriseVal * 1.15).toFixed(3)}
              </span>
            </div>
            <div className="stat-box">
              <span className="stat-lbl">Graph Vertices</span>
              <span className="stat-val">{nodes.length}</span>
            </div>
            <div className="stat-box">
              <span className="stat-lbl">Tension Edges</span>
              <span className="stat-val">{links.length}</span>
            </div>
          </div>

          {/* User instructions indicator */}
          <div style={{ padding: '0 18px', fontSize: '9px', color: 'var(--text-muted)', lineHeight: '1.4' }}>
            <div style={{ textTransform: 'uppercase', fontWeight: 'bold', color: 'var(--text-bright)', marginBottom: '4px' }}>
              Foraging Instructions:
            </div>
            • <span className="highlight-text">Left-Click & Drag</span> to rotate viewport.<br />
            • <span className="highlight-text">Right-Click & Drag</span> to pan camera.<br />
            • <span className="highlight-text">Scroll</span> to zoom spatial structure.<br />
            • <span className="highlight-text">Hover</span> over node to reveal its descriptive information matrix.
          </div>

          {/* Mini active node HUD details */}
          {activeForagingNode && (
            <div style={{ 
              margin: '0 18px', 
              padding: '10px', 
              background: 'rgba(0,0,0,0.4)', 
              border: `1px solid ${activeForagingNode.isProject ? currentThemeColors.projectNode : currentThemeColors.conceptNode}`,
              borderRadius: '4px'
            }}>
              <div style={{ fontSize: '9px', textTransform: 'uppercase', color: 'var(--text-muted)' }}>Focusing Node:</div>
              <div style={{ fontSize: '12px', fontWeight: 'bold', color: 'var(--text-bright)', fontFamily: "'Orbitron', sans-serif" }}>
                {activeForagingNode.title}
              </div>
              <div style={{ fontSize: '10px', color: 'var(--text-muted)', marginTop: '4px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                {activeForagingNode.desc}
              </div>
            </div>
          )}

          {/* Live Command Logger Terminal ticker */}
          <div className="terminal-block">
            <div className="terminal-header">
              <span>VARIATIONAL ENTROPY LOGS</span>
              <span style={{ color: '#ef4444', animation: 'pulse 1s infinite alternate' }}>● LIVE</span>
            </div>
            <div className="terminal-logs">
              {logs.map((log) => (
                <div key={log.id} className="log-entry">
                  <span className="log-time">[{log.time}]</span>
                  <span className="log-text">{log.text}</span>
                  <span className="log-val"> {log.value}</span>
                </div>
              ))}
            </div>
          </div>
        </aside>
      ) : (
        <button 
          className="right-hud-trigger"
          onClick={() => setRightHudOpen(true)}
          style={{ width: 'auto', padding: '10px 14px' }}
        >
          Telemetry Stats ◀
        </button>
      )}

      {/* --- RENDER SPAITIAL 3D CANVAS COMPONENT --- */}
      <SpatialCanvas 
        nodesList={nodes}
        linksList={links}
        forceParams={{
          linkDistance: linkDistance,
          chargeStrength: chargeStrength
        }}
        themeColors={currentThemeColors}
        autoRotate={autoRotate}
        onHoverChange={handleHoverChange}
      />
    </>
  );
}
