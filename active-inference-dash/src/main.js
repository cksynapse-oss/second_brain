import './styles/variables.css'
import './styles/sidebar.css'
import { initLibrary } from './components/library.js';
import { initResearchTracker } from './components/research-tracker.js';
import { initFieldPulse } from './components/field-pulse.js';
import { initRepoWatch } from './components/repo-watch.js';
import { initEvents } from './components/events.js';
import { initMyPosition } from './components/my-position.js';
import { initFundamentals } from './components/fundamentals.js';
import { initNetworkGraph } from './components/network-graph.js';
import { initParadigmMap } from './components/paradigm-map.js';

document.addEventListener('DOMContentLoaded', () => {
  initLibrary();
  initResearchTracker();
  initFieldPulse();
  initRepoWatch();
  initEvents();
  initMyPosition();
  initFundamentals();
  initNetworkGraph();
  initParadigmMap();

  const navItems = document.querySelectorAll('.nav-item');
  const panels = document.querySelectorAll('.panel');

  navItems.forEach(item => {
    item.addEventListener('click', () => {
      // Remove active class from all nav items
      navItems.forEach(nav => nav.classList.remove('active'));
      // Add active class to clicked item
      item.classList.add('active');

      // Hide all panels
      panels.forEach(panel => panel.classList.add('hidden'));

      // Show target panel
      const targetId = item.getAttribute('data-target');
      const targetPanel = document.getElementById(targetId);
      if (targetPanel) {
        targetPanel.classList.remove('hidden');
      }
    });
  });
});
