import { loadSites } from './parser.js';
import { setupFilters } from './ui.js';

async function init() {
  const container = document.getElementById('sites-container');
  const statusEl  = document.getElementById('status');

  // Keep filter bar flush below header regardless of header height
  const header    = document.querySelector('.app-header');
  const filterBar = document.querySelector('.filter-bar');
  filterBar.style.top = `${header.offsetHeight}px`;

  statusEl.textContent = 'Loading dive sites…';
  try {
    const sites = await loadSites();
    statusEl.textContent = '';
    setupFilters(sites, container);
  } catch (err) {
    statusEl.textContent = `Error loading data: ${err.message}`;
    console.error(err);
  }
}

init();
