import React, { useMemo, useRef, useState, useEffect } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { OrbitControls, Html } from '@react-three/drei';
import * as d3 from 'd3-force-3d';
import * as THREE from 'three';

// --- 3D NODE INSTANCE & DATA CARD COMPONENT ---
function Node({ node, hoveredNode, setHoveredNode, linkedNodeIds, themeColors }) {
  const meshRef = useRef();

  // Determine local focus/dimming state based on global hover state
  const isHovered = hoveredNode?.id === node.id;
  const isLinked = linkedNodeIds.has(node.id);
  
  // Custom interactive scales
  const scaleTarget = isHovered ? 1.6 : (isLinked ? 1.25 : 1.0);
  
  // Calculate dynamic visual opacity based on focus
  let opacityTarget = 1.0;
  if (hoveredNode) {
    opacityTarget = (isHovered || isLinked) ? 1.0 : 0.15;
  }

  useFrame(() => {
    if (!meshRef.current) return;
    
    // Smoothly interpolate position calculated by the D3 physics engine
    meshRef.current.position.x += (node.x - meshRef.current.position.x) * 0.1;
    meshRef.current.position.y += (node.y - meshRef.current.position.y) * 0.1;
    meshRef.current.position.z += (node.z - meshRef.current.position.z) * 0.1;

    // Smoothly scale node on interaction
    const currentScale = meshRef.current.scale.x;
    const nextScale = currentScale + (scaleTarget - currentScale) * 0.1;
    meshRef.current.scale.set(nextScale, nextScale, nextScale);

    // Dynamic material adjustments (opacity & emissions)
    if (meshRef.current.material) {
      meshRef.current.material.opacity = THREE.MathUtils.lerp(meshRef.current.material.opacity, opacityTarget, 0.1);
    }
  });

  // Resolve dynamic colors based on current dashboard theme
  const nodeColor = node.isProject ? themeColors.projectNode : themeColors.conceptNode;
  const emissiveColor = node.isProject ? themeColors.projectEmissive : themeColors.conceptEmissive;

  return (
    <mesh
      ref={meshRef}
      onPointerOver={(e) => {
        e.stopPropagation();
        setHoveredNode(node);
      }}
      onPointerOut={(e) => {
        e.stopPropagation();
        setHoveredNode(null);
      }}
    >
      {/* Target sphere geometry: Larger spheres for Projects, smaller spheres for Concepts */}
      <sphereGeometry args={[node.isProject ? 0.35 : 0.22, 32, 32]} />
      <meshStandardMaterial
        color={nodeColor}
        emissive={emissiveColor}
        emissiveIntensity={isHovered ? 1.8 : 0.3}
        transparent
        roughness={0.15}
        metalness={0.2}
      />

      {/* Floating Spatial UI Overlay */}
      <Html distanceFactor={6} position={[0, node.isProject ? 0.55 : 0.35, 0]} center>
        <div style={{
          pointerEvents: 'none',
          userSelect: 'none',
          fontFamily: "'Space Grotesk', sans-serif",
          color: 'white',
          background: 'rgba(5, 5, 10, 0.75)',
          padding: '3px 9px',
          borderRadius: '4px',
          fontSize: '9px',
          letterSpacing: '0.5px',
          whiteSpace: 'nowrap',
          opacity: opacityTarget,
          transition: 'opacity 0.2s ease',
          border: `1px solid ${node.isProject ? themeColors.projectNode : themeColors.conceptNode}`,
          boxShadow: `0 0 10px ${node.isProject ? 'rgba(99, 102, 241, 0.2)' : 'rgba(13, 148, 136, 0.2)'}`,
          backdropFilter: 'blur(4px)'
        }}>
          {node.title}
        </div>
      </Html>

      {/* Interactive Cyber-Tech Glass Data Card */}
      {isHovered && (
        <Html distanceFactor={5.5} position={[0.7, 0, 0]} center>
          <div style={{
            fontFamily: "'Space Grotesk', sans-serif",
            color: 'var(--text-bright)',
            background: 'var(--bg-tertiary)',
            border: `1px solid ${themeColors.accent}`,
            boxShadow: `0 0 25px ${themeColors.accentGlow}`,
            padding: '16px',
            borderRadius: '8px',
            width: '260px',
            fontSize: '11px',
            lineHeight: '1.5',
            backdropFilter: 'blur(16px)',
            position: 'relative'
          }}>
            {/* Holographic Border Accents */}
            <div className="tech-corner c-tl"></div>
            <div className="tech-corner c-tr"></div>
            <div className="tech-corner c-bl"></div>
            <div className="tech-corner c-br"></div>

            <div style={{ 
              color: 'var(--text-highlight)', 
              fontWeight: 'bold', 
              fontSize: '13px', 
              fontFamily: "'Orbitron', sans-serif",
              letterSpacing: '1px',
              marginBottom: '6px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between'
            }}>
              <span>// {node.title.toUpperCase()}</span>
              <span style={{ fontSize: '8px', opacity: 0.6 }}>ID: {node.id}</span>
            </div>
            
            <div style={{ 
              color: 'var(--text-muted)', 
              fontSize: '9px', 
              textTransform: 'uppercase',
              letterSpacing: '0.5px',
              marginBottom: '8px',
              borderBottom: '1px solid rgba(255,255,255,0.08)',
              paddingBottom: '6px'
            }}>
              Node Core: {node.isProject ? 'Project Anchor' : 'Cognitive Concept'}
            </div>
            <div style={{ textShadow: '0 0 1px rgba(255,255,255,0.2)' }}>{node.desc}</div>
          </div>
        </Html>
      )}
    </mesh>
  );
}

// --- 3D CONNECTION STRINGS COMPONENT ---
function LinkLine({ link, nodeMap, hoveredNode, themeColors }) {
  const lineRef = useRef();

  // Find source and target coordinates generated by D3 force simulation
  const sourceNode = nodeMap[link.source.id || link.source];
  const targetNode = nodeMap[link.target.id || link.target];

  useMemo(() => {
    if (!sourceNode || !targetNode) return;
    
    // Instantiate empty geometry placeholder for runtime updates
    const geometry = new THREE.BufferGeometry();
    const positions = new Float32Array(6); // 2 points * 3 spatial dimensions (X,Y,Z)
    geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
    return geometry;
  }, [sourceNode, targetNode]);

  useFrame(() => {
    if (!lineRef.current || !sourceNode || !targetNode) return;

    const positions = lineRef.current.geometry.attributes.position.array;
    
    // Connect link start and end directly to live node trajectories
    positions[0] = sourceNode.x;
    positions[1] = sourceNode.y;
    positions[2] = sourceNode.z;
    positions[3] = targetNode.x;
    positions[4] = targetNode.y;
    positions[5] = targetNode.z;
    
    lineRef.current.geometry.attributes.position.needsUpdate = true;

    // Fluid focus transitions for relationships
    let opacityTarget = 0.18;
    if (hoveredNode) {
      const isCurrentLink = hoveredNode.id === sourceNode.id || hoveredNode.id === targetNode.id;
      opacityTarget = isCurrentLink ? 0.9 : 0.02;
    }
    lineRef.current.material.opacity = THREE.MathUtils.lerp(lineRef.current.material.opacity, opacityTarget, 0.1);
  });

  if (!sourceNode || !targetNode) return null;

  return (
    <line ref={lineRef}>
      <bufferGeometry />
      <lineBasicMaterial color={themeColors.accent} transparent opacity={0.18} linewidth={1.5} />
    </line>
  );
}

// --- MAIN GRAPH ENGINE SYSTEM ---
function SpatialGraph({ nodesList, linksList, forceParams, themeColors, onHoverChange }) {
  const [hoveredNode, setHoveredNode] = useState(null);

  // bubble hover state back up for telemetry FEP logging
  useEffect(() => {
    if (onHoverChange) {
      onHoverChange(hoveredNode);
    }
  }, [hoveredNode, onHoverChange]);

  // Compute linked nodes for rapid rendering lookup during hover
  const linkedNodeIds = useMemo(() => {
    const set = new Set();
    if (!hoveredNode) return set;
    linksList.forEach(link => {
      const sId = link.source.id || link.source;
      const tId = link.target.id || link.target;
      if (sId === hoveredNode.id) set.add(tId);
      if (tId === hoveredNode.id) set.add(sId);
    });
    return set;
  }, [hoveredNode, linksList]);

  // Handle live 3D force physics
  const { simulatedNodes, nodeMap } = useMemo(() => {
    // Clone nodes and links dynamically to maintain state encapsulation
    const nodesCopy = nodesList.map(n => ({ ...n }));
    const linksCopy = linksList.map(l => ({ ...l }));

    // Initialize 3D force simulation with user adjustable forceParams
    const simulation = d3.forceSimulation(nodesCopy)
      .force('link', d3.forceLink(linksCopy).id(d => d.id).distance(forceParams.linkDistance))
      .force('charge', d3.forceManyBody().strength(forceParams.chargeStrength))
      .force('center', d3.forceCenter(0, 0, 0))
      .stop();

    // Iterate simulation loop until layout reaches thermal equilibrium
    for (let i = 0; i < 150; ++i) simulation.tick();

    const map = {};
    nodesCopy.forEach(n => { map[n.id] = n; });

    return { simulatedNodes: nodesCopy, nodeMap: map };
  }, [nodesList, linksList, forceParams.linkDistance, forceParams.chargeStrength]);

  // Live structural depth alignment loop based on hover events
  useFrame(() => {
    if (hoveredNode) {
      simulatedNodes.forEach(node => {
        if (node.id === hoveredNode.id) {
          // Magnetize focused node straight to focal grid foreground
          node.z += (-0.9 - node.z) * 0.12;
        } else if (linkedNodeIds.has(node.id)) {
          // Cluster related concepts inwards gently
          node.z += (-0.3 - node.z) * 0.1;
        } else {
          // Push structural noise backward along depth axis
          node.z += (1.8 - node.z) * 0.08;
        }
      });
    } else {
      // Re-settle structural drift back into flat equilibrium state
      simulatedNodes.forEach(node => {
        node.z += (0 - node.z) * 0.06;
      });
    }
  });

  return (
    <group>
      {linksList.map((link, idx) => (
        <LinkLine 
          key={`${link.source}-${link.target}-${idx}`} 
          link={link} 
          nodeMap={nodeMap} 
          hoveredNode={hoveredNode} 
          themeColors={themeColors}
        />
      ))}
      {simulatedNodes.map((node) => (
        <Node 
          key={node.id} 
          node={node} 
          hoveredNode={hoveredNode} 
          setHoveredNode={setHoveredNode} 
          linkedNodeIds={linkedNodeIds}
          themeColors={themeColors}
        />
      ))}
    </group>
  );
}

// --- CONTAINER WRAPPER SYSTEM ---
export default function SpatialCanvas({ 
  nodesList, 
  linksList, 
  forceParams, 
  themeColors, 
  autoRotate, 
  onHoverChange 
}) {
  return (
    <div className="canvas-container">
      <Canvas camera={{ position: [0, 0, 5.8], fov: 58 }}>
        <ambientLight intensity={0.4} />
        {/* Glowing key lights */}
        <pointLight position={[10, 10, 10]} intensity={1.5} color={themeColors.accent} />
        <pointLight position={[-10, -10, -10]} intensity={0.5} color={themeColors.projectNode} />
        <directionalLight position={[-5, 8, -3]} intensity={0.6} />
        
        <SpatialGraph 
          nodesList={nodesList}
          linksList={linksList}
          forceParams={forceParams}
          themeColors={themeColors}
          onHoverChange={onHoverChange}
        />
        
        {/* Premium Orbit Controls with dynamic damping and auto-rotation toggle */}
        <OrbitControls 
          enableDamping 
          dampingFactor={0.06} 
          minDistance={1.8} 
          maxDistance={12} 
          autoRotate={autoRotate}
          autoRotateSpeed={0.65}
        />
      </Canvas>
    </div>
  );
}
