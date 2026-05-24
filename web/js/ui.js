// Rendering, filtering, and event wiring for the site list.

import { GRADE_ORDER } from './parser.js';

const TYPE_CLASS = { Wreck: 'wreck', Reef: 'reef', Shore: 'shore', Mixed: 'mixed' };
const GRADE_CLASS = {
  'Ocean Diver': 'od',
  'Sports Diver': 'sd',
  'Dive Leader': 'dl',
  'Advanced Diver': 'ad',
};

export function setupFilters(allSites, container) {
  const search  = document.getElementById('search');
  const typeEl  = document.getElementById('filter-type');
  const gradeEl = document.getElementById('filter-grade');
  const depthEl = document.getElementById('filter-depth');
  const tidalEl = document.getElementById('filter-tidal');
  const countEl = document.getElementById('results-count');

  function update() {
    const filters = {
      search: search.value.trim().toLowerCase(),
      type:   typeEl.value,
      grade:  parseInt(gradeEl.value) || 0,
      depth:  depthEl.value,
      tidal:  tidalEl.value,
    };
    const filtered = applyFilters(allSites, filters);
    countEl.textContent = `${filtered.length} of ${allSites.length} sites`;
    renderSites(filtered, container);
  }

  [search, typeEl, gradeEl, depthEl, tidalEl].forEach(el => el.addEventListener('input', update));
  update();
}

function applyFilters(sites, { search, type, grade, depth, tidal }) {
  return sites.filter(s => {
    if (search) {
      const terms = search.split(/\s+/).filter(Boolean);
      if (!terms.every(t => s.searchText.includes(t))) return false;
    }
    if (type  && s.type !== type) return false;
    if (grade && (s.minGradeRank ?? 99) > grade) return false;
    if (depth && s.depthCategory !== depth) return false;
    if (tidal === 'any'   && s.tidalDependent !== false) return false;
    if (tidal === 'tidal' && s.tidalDependent !== true)  return false;
    return true;
  });
}

export function renderSites(sites, container) {
  if (!sites.length) {
    container.innerHTML = '<p class="no-results">No dive sites match the current filters.</p>';
    return;
  }
  container.innerHTML = '';
  for (const site of sites) container.appendChild(makeCard(site));
}

// ── Card ─────────────────────────────────────────────────────────────────────

function makeCard(site) {
  const el = document.createElement('article');
  el.className = 'site-card';

  const typeKey   = TYPE_CLASS[site.type] ?? 'wreck';
  const flags     = parseFlags(site.flags);
  const depthStr  = formatDepth(site);
  const gradeStr  = site.minGrade ?? '—';
  const gradeKey  = GRADE_CLASS[site.minGradeNorm] ?? '';
  const tidalStr  = formatTidal(site);
  const confClass = confidenceClass(site.dataConfidence);

  el.innerHTML = `
    <header class="card-header">
      <div class="card-badges">
        <span class="badge badge-${typeKey}">${esc(site.type ?? 'Unknown')}</span>
        <span class="badge badge-section">${esc(site.section?.label ?? '')}</span>
      </div>
      <h2 class="card-name">${esc(site.name)}</h2>
      <p class="card-location">${esc(site.location ?? '')}${site.distance ? ' · ' + esc(site.distance) : ''}</p>
    </header>
    ${flags.length ? `<div class="card-flags">${flags.map(f => `<span class="flag">${esc(f)}</span>`).join('')}</div>` : ''}
    <dl class="card-stats">
      <dt>Depth</dt>    <dd>${esc(depthStr)}</dd>
      <dt>Grade</dt>    <dd class="grade-${gradeKey}">${esc(gradeStr)}</dd>
      <dt>Tides</dt>    <dd>${esc(tidalStr)}</dd>
      <dt>Visibility</dt><dd>${esc(site.visibility ?? '—')}</dd>
    </dl>
    <div class="card-footer">
      <span class="confidence ${confClass}">${esc(site.dataConfidence ?? 'Unverified')}</span>
      <button class="btn-expand" aria-expanded="false">Details ▾</button>
    </div>
    <div class="card-detail" hidden>
      ${buildDetail(site)}
    </div>`;

  el.querySelector('.btn-expand').addEventListener('click', function () {
    const detail   = el.querySelector('.card-detail');
    const expanded = this.getAttribute('aria-expanded') === 'true';
    this.setAttribute('aria-expanded', String(!expanded));
    this.textContent = expanded ? 'Details ▾' : 'Close ▴';
    detail.hidden = expanded;
    if (!expanded) {
      setTimeout(() => el.scrollIntoView({ behavior: 'smooth', block: 'nearest' }), 50);
    }
  });

  return el;
}

// ── Detail panel ─────────────────────────────────────────────────────────────

function buildDetail(site) {
  const parts = [];

  if (site.alternativeNames && site.alternativeNames !== '—') {
    parts.push(`<p class="alt-names">Also known as: <em>${esc(site.alternativeNames)}</em></p>`);
  }

  parts.push(detailSection('Depth', detailTable({
    'Shallowest': site.depthMinStr,
    'Seabed':     site.depthMaxStr,
    'Key depths': site.keyDepths,
  })));

  parts.push(detailSection('Access & Qualification', detailTable({
    'Access':            site.access,
    'Min grade':         site.minGrade,
    'Recommended':       site.recommendedGrade !== site.minGrade ? site.recommendedGrade : null,
    'Additional certs':  site.additionalCerts,
    'Permissions':       site.permissions,
  })));

  parts.push(detailSection('Tidal', detailTable({
    'Springs slack': site.springsSlack,
    'Neaps slack':   site.neapsSlack,
    'Dive window':   site.diveWindow,
    'Max stream':    site.maxStream,
    'Stream notes':  site.streamNotes,
  })));

  parts.push(detailSection('Conditions', detailTable({
    'Visibility': site.visibility,
    'Exposure':   site.exposure,
    'Best in':    site.bestConditions,
    'Avoid in':   site.worstConditions,
  })));

  if (site.type === 'Wreck') {
    parts.push(detailSection('Vessel', detailTable({
      'Type':        site.vesselType,
      'Tonnage':     site.tonnage,
      'Built':       site.built,
      'Dimensions':  site.dimensions,
      'Sunk':        site.sunk,
      'Casualties':  site.casualties,
      'Cargo':       site.cargo !== '—' ? site.cargo : null,
      'Orientation': site.orientation,
      'Condition':   site.condition,
    })));
  } else {
    parts.push(detailSection('Site Character', detailTable({
      'Substrate':    site.substrate,
      'Topography':   site.topography,
      'Key features': site.keyFeatures,
    })));
  }

  const descParts = [
    site.history     ? `<p><strong>History</strong><br>${esc(site.history)}</p>` : '',
    site.features    ? `<p><strong>Features</strong><br>${esc(site.features)}</p>` : '',
    site.marineLife  ? `<p><strong>Marine life</strong><br>${esc(site.marineLife)}</p>` : '',
    site.photography && site.photography !== '—'
      ? `<p><strong>Photography</strong><br>${esc(site.photography)}</p>` : '',
  ].filter(Boolean).join('');
  if (descParts) parts.push(detailSection('Description', `<div class="detail-desc">${descParts}</div>`));

  if (site.hazards?.length) {
    const items = site.hazards.map(h => `<li>${esc(h)}</li>`).join('');
    parts.push(detailSection('Hazards', `<ul class="hazard-list">${items}</ul>`));
  }

  return parts.join('');
}

function detailSection(title, content) {
  if (!content) return '';
  return `<div class="detail-section"><h3>${esc(title)}</h3>${content}</div>`;
}

function detailTable(obj) {
  const rows = Object.entries(obj)
    .filter(([, v]) => v && v !== '—' && !/^not specified$/i.test(v))
    .map(([k, v]) => `<tr><td>${esc(k)}</td><td>${esc(v)}</td></tr>`)
    .join('');
  return rows ? `<table class="detail-table"><tbody>${rows}</tbody></table>` : '';
}

// ── Helpers ───────────────────────────────────────────────────────────────────

function parseFlags(flagStr) {
  if (!flagStr || flagStr === 'None' || flagStr === '—') return [];
  return flagStr.split(/[,;]/).map(f => f.trim()).filter(Boolean);
}

function formatDepth(site) {
  const min = site.depthMinM, max = site.depthMaxM;
  if (min && max && min !== max) return `${min}–${max}m`;
  if (max) return `to ${max}m`;
  if (min) return `${min}m+`;
  if (site.depthMaxStr && !/not specified/i.test(site.depthMaxStr)) return site.depthMaxStr;
  return '—';
}

function formatTidal(site) {
  const s = (site.springsSlack ?? '').toLowerCase().trim();
  if (s === 'any') return 'Any state';
  if (!s || /^(—|not specified)$/i.test(s)) return 'Check locally';
  return site.springsSlack;
}

function confidenceClass(conf) {
  if (!conf) return 'confidence-unverified';
  const c = conf.toLowerCase();
  if (c.startsWith('high'))   return 'confidence-high';
  if (c.startsWith('medium')) return 'confidence-medium';
  if (c.startsWith('low'))    return 'confidence-low';
  return 'confidence-unverified';
}

function esc(str) {
  if (!str) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}
