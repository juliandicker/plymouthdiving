// Parses dive-sites.md into an array of site objects.

export const GRADE_ORDER = {
  'Ocean Diver': 1,
  'Sports Diver': 2,
  'Dive Leader': 3,
  'Advanced Diver': 4,
};

export async function loadSites() {
  const res = await fetch('dive-sites.md');
  if (!res.ok) throw new Error(`Failed to load dive-sites.md (${res.status})`);
  return parse(await res.text());
}

function parse(text) {
  const sites = [];
  let section = parseSection('');
  let site = null;
  let block = '';
  let hazards = [];

  const push = () => {
    if (!site) return;
    site.hazards = hazards;
    site.section = section;
    const norm = normaliseGrade(site.minGrade);
    site.minGradeNorm = norm;
    site.minGradeRank = GRADE_ORDER[norm] ?? 99;
    site.depthCategory = getDepthCategory(site);
    site.tidalDependent = getTidalDependency(site);
    site.searchText = [
      site.name, site.alternativeNames, site.location,
      site.type, site.history, site.features, site.vesselType,
    ].filter(Boolean).join(' ').toLowerCase();
    sites.push(site);
    site = null;
    hazards = [];
  };

  for (const raw of text.split('\n')) {
    const line = raw.trimEnd();

    if (line.startsWith('## ')) {
      push();
      section = parseSection(line.slice(3).trim());
      continue;
    }
    if (line.startsWith('### ')) {
      push();
      site = { name: line.slice(4).trim() };
      block = '';
      continue;
    }
    if (!site) continue;
    if (line.startsWith('#### ')) {
      block = line.slice(5).trim().toLowerCase();
      continue;
    }

    // Skip table separator rows
    if (/^\|[-\s|]+\|/.test(line)) continue;

    // Bold field: **Key**: value
    const bm = line.match(/^\*\*(.+?)\*\*:\s*(.*)/);
    if (bm) {
      const key = bm[1];
      const val = bm[2].trimEnd();
      switch (key) {
        case 'Alternative names': site.alternativeNames = val; break;
        case 'Type':              site.type = val.replace(/\s*[(/].*/, '').trim(); break;
        case 'Location':          site.location = val; break;
        case 'Distance from Plymouth': site.distance = val; break;
        case 'Access':            site.access = val; break;
        case 'Canonical position': {
          const c = parseDDM(val);
          if (c) { site.lat = c.lat; site.lon = c.lon; }
          break;
        }
        case 'History':      site.history = val; break;
        case 'Features':     site.features = val; break;
        case 'Marine life':  site.marineLife = val; break;
        case 'Photography':  site.photography = val; break;
      }
      continue;
    }

    // Table row: | Field | Value | ...
    const tm = line.match(/^\|([^|]*)\|([^|]*)\|/);
    if (tm) {
      const f = tm[1].trim();
      const d = tm[2].trim();
      switch (f) {
        case 'Min BSAC grade':     site.minGrade = d; break;
        case 'Recommended grade':  site.recommendedGrade = d; break;
        case 'Flags':              site.flags = d; break;
        case 'Permissions':        site.permissions = d; break;
        case 'Additional certs':   site.additionalCerts = d; break;
        case 'Springs slack':      site.springsSlack = d; break;
        case 'Neaps slack':        site.neapsSlack = d; break;
        case 'Dive window':        site.diveWindow = d; break;
        case 'Max stream':         site.maxStream = d; break;
        case 'Stream notes':       site.streamNotes = d; break;
        case 'Typical visibility': site.visibility = d; break;
        case 'Exposure':           site.exposure = d; break;
        case 'Best conditions':    site.bestConditions = d; break;
        case 'Worst conditions':   site.worstConditions = d; break;
        case 'Shallowest feature': site.depthMinStr = d; site.depthMinM = parseDepthM(d); break;
        case 'Seabed':             site.depthMaxStr = d; site.depthMaxM = parseDepthM(d); break;
        case 'Key depths':         site.keyDepths = d; break;
        case 'Vessel type':        site.vesselType = d; break;
        case 'Tonnage':            site.tonnage = d; break;
        case 'Built':              site.built = d; break;
        case 'Dimensions':         site.dimensions = d; break;
        case 'Sunk':               site.sunk = d; break;
        case 'Casualties':         site.casualties = d; break;
        case 'Cargo':              site.cargo = d; break;
        case 'Orientation':        site.orientation = d; break;
        case 'Condition':          site.condition = d; break;
        case 'Substrate':          site.substrate = d; break;
        case 'Topography':         site.topography = d; break;
        case 'Key features':       site.keyFeatures = d; break;
        case 'Data confidence':    site.dataConfidence = d; break;
        case 'Last verified':      site.lastVerified = d; break;
      }
      continue;
    }

    // Hazard bullet points
    if (block === 'hazards' && line.startsWith('- ')) {
      hazards.push(line.slice(2).trim());
    }
  }

  push();
  return sites;
}

// Converts DDM (degree-decimal minutes) to decimal degrees
function parseDDM(str) {
  const m = str.match(/(\d+)°(\d+\.?\d*)\s*([NS])[,\s]+(\d+)°(\d+\.?\d*)\s*([EW])/);
  if (!m) return null;
  const lat = (parseFloat(m[1]) + parseFloat(m[2]) / 60) * (m[3] === 'S' ? -1 : 1);
  const lon = (parseFloat(m[4]) + parseFloat(m[5]) / 60) * (m[6] === 'W' ? -1 : 1);
  return { lat: +lat.toFixed(6), lon: +lon.toFixed(6) };
}

// Extracts first numeric depth in metres from a messy string
function parseDepthM(str) {
  if (!str || /^(—|not specified)$/i.test(str.trim())) return null;
  const m = str.match(/(\d+(?:\.\d+)?)\s*m/);
  return m ? parseFloat(m[1]) : null;
}

// Normalises compound grade strings like "Ocean Diver (external); Dive Leader for penetration"
function normaliseGrade(grade) {
  if (!grade) return null;
  const first = grade.split(/[;,]/)[0].trim();
  for (const g of Object.keys(GRADE_ORDER)) {
    if (first.toLowerCase().includes(g.toLowerCase())) return g;
  }
  return grade;
}

function parseSection(heading) {
  if (/10.30m/i.test(heading))   return { label: 'Wrecks 10–30m',  depthMin: 10, depthMax: 30 };
  if (/30.50m/i.test(heading))   return { label: 'Wrecks 30–50m',  depthMin: 30, depthMax: 50 };
  if (/50m\+/i.test(heading))    return { label: 'Wrecks 50m+',    depthMin: 50, depthMax: null };
  if (/inner patch/i.test(heading)) return { label: 'Inner Patch', depthMin: null, depthMax: null };
  return { label: 'Reefs & Shore', depthMin: null, depthMax: null };
}

function getDepthCategory(site) {
  const s = site.section;
  if (s.depthMax !== null && s.depthMax <= 30) return 'shallow';
  if (s.depthMax !== null && s.depthMax <= 50) return 'medium';
  if (s.depthMin !== null && s.depthMin >= 50) return 'deep';
  const d = site.depthMaxM;
  if (!d) return null;
  if (d < 30) return 'shallow';
  if (d < 50) return 'medium';
  return 'deep';
}

function getTidalDependency(site) {
  const s = (site.springsSlack ?? '').toLowerCase().trim();
  if (!s || s === '—' || /^not specified$/i.test(s)) return null;
  return s !== 'any';
}
