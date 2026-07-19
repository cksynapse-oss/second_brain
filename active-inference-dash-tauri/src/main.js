const { invoke } = window.__TAURI__.core;
import { initEpistemicEngine } from './components/epistemic-engine.js';
import { initSensoryFeed } from './components/sensory-feed.js';
import { initCoreCanvas } from './components/core-canvas.js';

console.log("Sāṅkhya Cybernetics Active Inference Dashboard initialized.");

document.addEventListener("DOMContentLoaded", () => {
  initCoreCanvas();
  initEpistemicEngine();
  initSensoryFeed();
});
