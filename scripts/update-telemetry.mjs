#!/usr/bin/env node
/**
 * Cosmic Midnight // Live GitHub Telemetry Engine
 * Zero-dependency Node.js (>=20) ESM script.
 *
 * Fetches real GitHub GraphQL telemetry for Marshal-Nguyen, computes aggregate
 * metrics and a 53-week contribution pulse waveform, and renders a GitHub
 * <img>-safe animated SVG at assets/telemetry.svg.
 *
 * PRIVACY GUARANTEE:
 * Repository names/URLs/descriptions are NEVER queried, logged, or rendered.
 * Only aggregate counts, language byte shares, and anonymous calendar totals
 * are processed.
 */

import { execSync } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const ROOT_DIR = resolve(__dirname, '..');
const OUTPUT_PATH = resolve(ROOT_DIR, 'assets/telemetry.svg');

const USERNAME = process.env.GITHUB_USERNAME || 'Marshal-Nguyen';
const GRAPHQL_ENDPOINT = 'https://api.github.com/graphql';

// Cosmic Midnight Blue + Electric Violet + Cyber Cyan language spectrum palette
const LANG_PALETTE = [
  '#38BDF8', // Cyber Cyan
  '#A855F7', // Electric Violet
  '#6366F1', // Nebula Indigo
  '#22D3EE', // Bioluminescent Aqua
  '#C084FC', // Starlight Lavender
];
const OTHER_COLOR = '#1E293B';

// Non-programming markup/config languages excluded when computing the
// "PRIMARY STACK" code badge (still included in the full Language Spectrum bar)
const MARKUP_OR_CONFIG = new Set([
  'HTML',
  'CSS',
  'SCSS',
  'Sass',
  'Less',
  'Markdown',
  'JSON',
  'YAML',
  'XML',
  'Makefile',
  'Dockerfile',
  'Shell',
  'Batchfile',
  'PowerShell',
  'Nix',
  'CMake',
  'TeX',
]);

const LANG_SHORT_CODE = {
  TypeScript: 'TS',
  JavaScript: 'JS',
  Swift: 'SWIFT',
  Python: 'PY',
  Rust: 'RUST',
  Go: 'GO',
  Kotlin: 'KT',
  Java: 'JAVA',
  'C++': 'C++',
  'C#': 'C#',
  C: 'C',
  Dart: 'DART',
  Ruby: 'RB',
  PHP: 'PHP',
  SQL: 'SQL',
  Vue: 'VUE',
  Svelte: 'SVELTE',
};

const LANG_DISPLAY_ALIAS = {
  'Jupyter Notebook': 'Jupyter',
  'Objective-C': 'Obj-C',
  'Objective-C++': 'Obj-C++',
  TypeScript: 'TypeScript',
  JavaScript: 'JavaScript',
};

// Verified baseline snapshot used only if offline / no token is available
const BASELINE_SNAPSHOT = {
  source: 'snapshot',
  syncedAt: new Date().toISOString(),
  totalContributions: 2030,
  followers: 0,
  publicRepos: 15,
  privateRepos: 8,
  totalStars: 4,
  weeklyCounts: [
    3, 0, 0, 2, 4, 4, 12, 4, 0, 4, 12, 4, 8, 2, 34, 28, 112, 50, 70, 106, 10,
    114, 166, 60, 41, 120, 114, 24, 12, 52, 46, 2, 50, 8, 12, 0, 1, 0, 0, 16,
    44, 49, 43, 72, 31, 74, 60, 75, 65, 111, 38, 58, 3,
  ],
  languages: [
    { name: 'JavaScript', bytes: 293000 },
    { name: 'HTML', bytes: 282000 },
    { name: 'TypeScript', bytes: 250000 },
    { name: 'Swift', bytes: 102000 },
    { name: 'Python', bytes: 53000 },
    { name: 'CSS', bytes: 12000 },
    { name: 'C', bytes: 5000 },
    { name: 'Go', bytes: 2000 },
  ],
};

function resolveGitHubToken() {
  const envToken = (process.env.GITHUB_TOKEN || '').trim();
  if (envToken) return envToken;

  try {
    const cliToken = execSync('gh auth token', {
      encoding: 'utf8',
      stdio: ['ignore', 'pipe', 'ignore'],
      timeout: 4000,
    }).trim();
    if (cliToken) return cliToken;
  } catch {
    // gh CLI unavailable or unauthenticated; fall back gracefully
  }

  return '';
}

async function graphqlRequest(token, query, variables) {
  const response = await fetch(GRAPHQL_ENDPOINT, {
    method: 'POST',
    headers: {
      Authorization: `Bearer ${token}`,
      'Content-Type': 'application/json',
      'User-Agent': 'Marshal-Nguyen-Telemetry-Engine/1.0',
    },
    body: JSON.stringify({ query, variables }),
  });

  if (!response.ok) {
    throw new Error(`GitHub GraphQL HTTP ${response.status} ${response.statusText}`);
  }

  const payload = await response.json();
  if (payload.errors?.length) {
    const messages = payload.errors.map((e) => e.message).join('; ');
    throw new Error(`GitHub GraphQL error: ${messages}`);
  }

  return payload.data;
}

async function fetchLiveTelemetry(token) {
  // Privacy by design: NEVER query repo `name`, `nameWithOwner`, `description`, or `url`.
  const initialQuery = `
    query($login: String!) {
      user(login: $login) {
        followers {
          totalCount
        }
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                contributionCount
                date
              }
            }
          }
        }
        repositories(first: 100, ownerAffiliations: OWNER) {
          pageInfo {
            hasNextPage
            endCursor
          }
          nodes {
            isFork
            isPrivate
            stargazerCount
            languages(first: 6, orderBy: { field: SIZE, direction: DESC }) {
              edges {
                size
                node {
                  name
                  color
                }
              }
            }
          }
        }
      }
    }
  `;

  const repoPageQuery = `
    query($login: String!, $cursor: String!) {
      user(login: $login) {
        repositories(first: 100, ownerAffiliations: OWNER, after: $cursor) {
          pageInfo {
            hasNextPage
            endCursor
          }
          nodes {
            isFork
            isPrivate
            stargazerCount
            languages(first: 6, orderBy: { field: SIZE, direction: DESC }) {
              edges {
                size
                node {
                  name
                  color
                }
              }
            }
          }
        }
      }
    }
  `;

  const data = await graphqlRequest(token, initialQuery, { login: USERNAME });
  const user = data?.user;
  if (!user) {
    throw new Error(`GitHub user "${USERNAME}" not found.`);
  }

  const repoNodes = [...(user.repositories?.nodes || [])];
  let pageInfo = user.repositories?.pageInfo;

  // Paginate cleanly if > 100 owned repos (prevents silent hard caps)
  while (pageInfo?.hasNextPage && pageInfo?.endCursor) {
    const nextData = await graphqlRequest(token, repoPageQuery, {
      login: USERNAME,
      cursor: pageInfo.endCursor,
    });
    const nextRepos = nextData?.user?.repositories;
    if (!nextRepos?.nodes?.length) break;
    repoNodes.push(...nextRepos.nodes);
    pageInfo = nextRepos.pageInfo;
  }

  const ownRepos = repoNodes.filter((repo) => repo && !repo.isFork);
  const publicRepos = ownRepos.filter((repo) => !repo.isPrivate).length;
  const privateRepos = ownRepos.filter((repo) => repo.isPrivate).length;
  const totalStars = ownRepos.reduce(
    (sum, repo) => sum + (Number(repo.stargazerCount) || 0),
    0
  );

  const langBytes = new Map();
  for (const repo of ownRepos) {
    const edges = repo.languages?.edges || [];
    for (const edge of edges) {
      const name = edge?.node?.name;
      const size = Number(edge?.size) || 0;
      if (!name || size <= 0) continue;
      langBytes.set(name, (langBytes.get(name) || 0) + size);
    }
  }

  const languages = [...langBytes.entries()]
    .map(([name, bytes]) => ({ name, bytes }))
    .sort((a, b) => b.bytes - a.bytes);

  const calendar = user.contributionsCollection?.contributionCalendar;
  const weeks = calendar?.weeks || [];
  const weeklyCounts = weeks.map((week) =>
    (week.contributionDays || []).reduce(
      (sum, day) => sum + (Number(day.contributionCount) || 0),
      0
    )
  );

  return {
    source: 'live',
    syncedAt: new Date().toISOString(),
    totalContributions: Number(calendar?.totalContributions) || 0,
    followers: Number(user.followers?.totalCount) || 0,
    publicRepos,
    privateRepos,
    totalStars,
    weeklyCounts,
    languages,
  };
}

function escapeXml(value) {
  return String(value)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&apos;');
}

function formatUtcTimestamp(isoString) {
  const date = new Date(isoString);
  const yyyy = date.getUTCFullYear();
  const mm = String(date.getUTCMonth() + 1).padStart(2, '0');
  const dd = String(date.getUTCDate()).padStart(2, '0');
  const hh = String(date.getUTCHours()).padStart(2, '0');
  const min = String(date.getUTCMinutes()).padStart(2, '0');
  return `${yyyy}-${mm}-${dd} ${hh}:${min} UTC`;
}

function computeMetrics(raw) {
  const originalRepos = raw.publicRepos + raw.privateRepos;
  const weeklyCounts = raw.weeklyCounts.length ? raw.weeklyCounts : [0, 0];
  const totalWeeks = weeklyCounts.length;
  const activeWeeks = weeklyCounts.filter((c) => c > 0).length;
  const peakWeek = Math.max(...weeklyCounts, 0);
  const peakIndex = weeklyCounts.indexOf(peakWeek);
  const avgPerWeek = Math.round(raw.totalContributions / Math.max(totalWeeks, 1));

  // Language spectrum percentages
  const totalBytes = raw.languages.reduce((sum, l) => sum + l.bytes, 0) || 1;
  const normalizedLangs = raw.languages.map((l) => ({
    name: l.name,
    displayName: LANG_DISPLAY_ALIAS[l.name] || l.name,
    bytes: l.bytes,
    pct: (l.bytes * 100) / totalBytes,
  }));

  const top5 = normalizedLangs.slice(0, 5).map((l, idx) => ({
    ...l,
    pctLabel: l.pct.toFixed(1),
    color: LANG_PALETTE[idx % LANG_PALETTE.length],
  }));

  const top5Sum = top5.reduce((sum, l) => sum + l.pct, 0);
  const otherPct = Math.max(0, 100 - top5Sum);

  // Primary stack: top 3 programming languages (excluding markup/config)
  const codeLangs = normalizedLangs.filter((l) => !MARKUP_OR_CONFIG.has(l.name));
  const stackPool = codeLangs.length >= 3 ? codeLangs : normalizedLangs;
  const top3Stack = stackPool.slice(0, 3);
  const primaryStackLabel = top3Stack
    .map((l) => LANG_SHORT_CODE[l.name] || l.name.toUpperCase().slice(0, 5))
    .join(' / ');
  const primaryStackShare = top3Stack
    .reduce((sum, l) => sum + l.pct, 0)
    .toFixed(1);

  return {
    ...raw,
    originalRepos,
    weeklyCounts,
    totalWeeks,
    activeWeeks,
    peakWeek,
    peakIndex,
    avgPerWeek,
    top5,
    otherPct,
    primaryStackLabel: primaryStackLabel || 'TS / JS / SWIFT',
    primaryStackShare,
  };
}

/**
 * Generates a monotone cubic Hermite spline (Fritsch-Carlson) SVG path so the
 * waveform smoothly traces real contribution counts without ever overshooting
 * below the baseline or above the chart ceiling.
 */
function buildWaveformGeometry(weeklyCounts, xMin, xMax, yTop, yBottom) {
  const n = weeklyCounts.length;
  const maxVal = Math.max(...weeklyCounts, 1);

  // Gentle 3-tap smoothing [0.15, 0.70, 0.15] preserving the exact peak value
  const peakIdx = weeklyCounts.indexOf(maxVal);
  const smoothed = weeklyCounts.map((val, i) => {
    if (i === peakIdx) return val;
    const prev = weeklyCounts[Math.max(0, i - 1)];
    const next = weeklyCounts[Math.min(n - 1, i + 1)];
    return 0.15 * prev + 0.7 * val + 0.15 * next;
  });

  const width = xMax - xMin;
  const height = yBottom - yTop;

  const pts = smoothed.map((val, i) => {
    const t = n > 1 ? i / (n - 1) : 0;
    const x = xMin + t * width;
    // Slight square-root lift keeps lower active weeks visible while preserving peak contrast
    const ratio = val <= 0 ? 0 : Math.pow(val / maxVal, 0.85);
    const y = yBottom - ratio * height;
    return { x, y };
  });

  if (pts.length < 2) {
    const d = `M ${xMin.toFixed(1)} ${yBottom.toFixed(1)} L ${xMax.toFixed(1)} ${yBottom.toFixed(1)}`;
    return {
      linePath: d,
      areaPath: `${d} L ${xMax.toFixed(1)} ${yBottom.toFixed(1)} L ${xMin.toFixed(1)} ${yBottom.toFixed(1)} Z`,
      peakPoint: { x: xMin, y: yBottom },
    };
  }

  // Compute secants and monotone tangents
  const secants = [];
  for (let i = 0; i < pts.length - 1; i++) {
    const dx = pts[i + 1].x - pts[i].x || 1;
    secants.push((pts[i + 1].y - pts[i].y) / dx);
  }

  const tangents = new Array(pts.length).fill(0);
  tangents[0] = secants[0];
  tangents[pts.length - 1] = secants[secants.length - 1];

  for (let i = 1; i < pts.length - 1; i++) {
    if (secants[i - 1] * secants[i] <= 0) {
      tangents[i] = 0;
    } else {
      tangents[i] = (secants[i - 1] + secants[i]) / 2;
    }
  }

  // Clamp tangents to preserve monotonicity
  for (let i = 0; i < secants.length; i++) {
    if (Math.abs(secants[i]) < 1e-6) {
      tangents[i] = 0;
      tangents[i + 1] = 0;
    } else {
      const a = tangents[i] / secants[i];
      const b = tangents[i + 1] / secants[i];
      const norm = Math.hypot(a, b);
      if (norm > 3) {
        const scale = 3 / norm;
        tangents[i] = scale * a * secants[i];
        tangents[i + 1] = scale * b * secants[i];
      }
    }
  }

  const segments = [`M ${pts[0].x.toFixed(2)} ${pts[0].y.toFixed(2)}`];
  for (let i = 0; i < pts.length - 1; i++) {
    const p0 = pts[i];
    const p1 = pts[i + 1];
    const dx = p1.x - p0.x;
    const cp1x = p0.x + dx / 3;
    const cp1y = Math.min(yBottom, Math.max(yTop, p0.y + (tangents[i] * dx) / 3));
    const cp2x = p1.x - dx / 3;
    const cp2y = Math.min(yBottom, Math.max(yTop, p1.y - (tangents[i + 1] * dx) / 3));
    segments.push(
      `C ${cp1x.toFixed(2)} ${cp1y.toFixed(2)}, ${cp2x.toFixed(2)} ${cp2y.toFixed(2)}, ${p1.x.toFixed(2)} ${p1.y.toFixed(2)}`
    );
  }

  const linePath = segments.join(' ');
  const areaPath = `${linePath} L ${pts[pts.length - 1].x.toFixed(2)} ${yBottom.toFixed(2)} L ${pts[0].x.toFixed(2)} ${yBottom.toFixed(2)} Z`;

  return {
    linePath,
    areaPath,
    peakPoint: pts[peakIdx] || pts[0],
  };
}

function renderTelemetrySvg(metrics) {
  const syncedText = escapeXml(formatUtcTimestamp(metrics.syncedAt));
  const beaconText = metrics.source === 'live' ? 'SYNCED' : 'CACHED';

  // KPI 1: Contributions (12M)
  const kpi1Value = escapeXml(metrics.totalContributions.toLocaleString('en-US'));
  const kpi1Sub = escapeXml(`AVG ${metrics.avgPerWeek}/WK · ROLLING 365D`);

  // KPI 2: Original Repos
  const kpi2Value = escapeXml(metrics.originalRepos.toLocaleString('en-US'));
  const kpi2Sub =
    metrics.privateRepos > 0
      ? escapeXml(`${metrics.publicRepos} PUBLIC · ${metrics.privateRepos} PRIVATE`)
      : escapeXml(`${metrics.publicRepos} PUBLIC · ${metrics.totalStars} STARS`);

  // KPI 3: Peak Week + Active Weeks
  const kpi3Value = escapeXml(metrics.peakWeek.toLocaleString('en-US'));
  const kpi3Sub = escapeXml(
    `${metrics.activeWeeks}/${metrics.totalWeeks} ACTIVE WKS · 12M`
  );

  // KPI 4: Primary Stack
  const kpi4Value = escapeXml(metrics.primaryStackLabel);
  const kpi4FontSize =
    metrics.primaryStackLabel.length > 16
      ? 20
      : metrics.primaryStackLabel.length > 13
        ? 23
        : 26;
  const kpi4Sub = escapeXml(`${metrics.primaryStackShare}% CORE CODE SHARE`);

  // Language Energy Bar segments (x=46..674, width=628)
  const barX = 46;
  const barY = 192;
  const barW = 628;
  const barH = 10;

  const segmentsData = [
    ...metrics.top5.map((l) => ({
      name: l.displayName,
      pct: l.pct,
      color: l.color,
    })),
  ];
  if (metrics.otherPct >= 0.4) {
    segmentsData.push({
      name: 'Other',
      pct: metrics.otherPct,
      color: OTHER_COLOR,
    });
  }

  let cursorX = barX;
  const segmentRects = [];
  const separatorLines = [];
  segmentsData.forEach((seg, idx) => {
    const isLast = idx === segmentsData.length - 1;
    const rawW = (seg.pct / 100) * barW;
    const segW = isLast ? Math.max(0, barX + barW - cursorX) : Math.max(2, rawW);
    segmentRects.push(
      `      <rect x="${cursorX.toFixed(2)}" y="${barY}" width="${segW.toFixed(2)}" height="${barH}" fill="${seg.color}"/>`
    );
    if (!isLast) {
      const sepX = cursorX + segW;
      separatorLines.push(
        `      <rect x="${(sepX - 0.75).toFixed(2)}" y="${barY}" width="1.5" height="${barH}" fill="#040714"/>`
      );
    }
    cursorX += segW;
  });

  // Inline legend: distribute 5 items evenly across barW with uniform visual gaps
  const legendEntries = metrics.top5.map((lang) => {
    const label =
      lang.displayName.length > 11
        ? `${lang.displayName.slice(0, 10)}.`
        : lang.displayName;
    const pctText = `${lang.pctLabel}%`;
    // Approximate mono glyph width (~6.2px at 9.8px font-size) + 12px swatch + 4px dx
    const estWidth = 12 + (label.length + pctText.length) * 6.2 + 4;
    return { ...lang, label, pctText, estWidth };
  });

  const totalEstWidth = legendEntries.reduce((sum, e) => sum + e.estWidth, 0);
  const gapCount = Math.max(legendEntries.length - 1, 1);
  const dynamicGap = Math.max(12, (barW - totalEstWidth) / gapCount);

  let legendCursorX = barX;
  const legendItems = legendEntries
    .map((entry) => {
      const sx = legendCursorX;
      legendCursorX += entry.estWidth + dynamicGap;
      return [
        `    <g transform="translate(${sx.toFixed(1)}, 216)">`,
        `      <rect x="0" y="0" width="7" height="7" rx="2" fill="${entry.color}"/>`,
        `      <text x="12" y="7" class="mono-legend" fill="#F8FAFC">${escapeXml(entry.label)}<tspan dx="4" fill="#94A3B8">${entry.pctText}</tspan></text>`,
        `    </g>`,
      ].join('\n');
    })
    .join('\n');

  // Contribution Pulse Waveform (Right Bottom Panel: x=724..1156, y=189..234)
  const waveXMin = 724;
  const waveXMax = 1156;
  const waveYTop = 189;
  const waveYBottom = 234;
  const { linePath, areaPath, peakPoint } = buildWaveformGeometry(
    metrics.weeklyCounts,
    waveXMin,
    waveXMax,
    waveYTop,
    waveYBottom
  );

  // Deterministic starry space backdrop dots (subtle, balanced across 1200x260)
  const stars = [
    { x: 58, y: 24, r: 0.9, c: '#F8FAFC', cls: 'star-a' },
    { x: 142, y: 18, r: 0.7, c: '#7DD3FC', cls: 'star-b' },
    { x: 238, y: 38, r: 1.0, c: '#C084FC', cls: 'star-c' },
    { x: 310, y: 16, r: 0.8, c: '#F8FAFC', cls: 'star-a' },
    { x: 422, y: 32, r: 0.75, c: '#38BDF8', cls: 'star-b' },
    { x: 518, y: 19, r: 1.1, c: '#F8FAFC', cls: 'star-c' },
    { x: 612, y: 36, r: 0.7, c: '#A5B4FC', cls: 'star-a' },
    { x: 716, y: 22, r: 0.95, c: '#7DD3FC', cls: 'star-b' },
    { x: 824, y: 30, r: 0.8, c: '#F8FAFC', cls: 'star-c' },
    { x: 912, y: 15, r: 0.85, c: '#C084FC', cls: 'star-a' },
    { x: 988, y: 40, r: 0.75, c: '#38BDF8', cls: 'star-b' },
    { x: 1126, y: 44, r: 0.9, c: '#F8FAFC', cls: 'star-c' },
    { x: 18, y: 112, r: 0.8, c: '#7DD3FC', cls: 'star-b' },
    { x: 309, y: 151, r: 0.85, c: '#C084FC', cls: 'star-a' },
    { x: 599, y: 152, r: 0.9, c: '#F8FAFC', cls: 'star-c' },
    { x: 889, y: 150, r: 0.8, c: '#38BDF8', cls: 'star-b' },
    { x: 1184, y: 124, r: 0.9, c: '#C084FC', cls: 'star-a' },
    { x: 20, y: 212, r: 0.75, c: '#F8FAFC', cls: 'star-c' },
    { x: 700, y: 198, r: 0.85, c: '#7DD3FC', cls: 'star-a' },
    { x: 1182, y: 216, r: 0.8, c: '#F8FAFC', cls: 'star-b' },
    { x: 164, y: 251, r: 0.7, c: '#A5B4FC', cls: 'star-c' },
    { x: 486, y: 252, r: 0.85, c: '#7DD3FC', cls: 'star-a' },
    { x: 842, y: 251, r: 0.75, c: '#C084FC', cls: 'star-b' },
    { x: 1094, y: 252, r: 0.8, c: '#F8FAFC', cls: 'star-c' },
  ];

  const starFieldMarkup = stars
    .map(
      (s) =>
        `    <circle cx="${s.x}" cy="${s.y}" r="${s.r}" fill="${s.c}" class="${s.cls}"/>`
    )
    .join('\n');

  return `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="260" viewBox="0 0 1200 260" role="img" aria-labelledby="telemetry-title telemetry-desc">
  <title id="telemetry-title">Live GitHub Telemetry — Marshal-Nguyen</title>
  <desc id="telemetry-desc">Automated Cosmic Midnight telemetry readout displaying ${kpi1Value} contributions over 12 months, ${kpi2Value} original repositories, peak weekly cadence of ${kpi3Value}, primary stack ${kpi4Value}, top 5 language energy spectrum, and a ${metrics.totalWeeks}-week contribution pulse waveform.</desc>

  <defs>
    <!-- Deep Cosmic Space Canvas -->
    <linearGradient id="space-canvas" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#040714"/>
      <stop offset="52%" stop-color="#060B1E"/>
      <stop offset="100%" stop-color="#091026"/>
    </linearGradient>

    <!-- Hero Signature: Electric Violet -> Cyber Cyan -->
    <linearGradient id="violet-cyan" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#A855F7"/>
      <stop offset="48%" stop-color="#8B5CF6"/>
      <stop offset="100%" stop-color="#38BDF8"/>
    </linearGradient>

    <!-- Primary Stack Headline (White -> Lavender -> Cyber Cyan) -->
    <linearGradient id="cosmic-stack-ink" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#F8FAFC"/>
      <stop offset="38%" stop-color="#C084FC"/>
      <stop offset="76%" stop-color="#38BDF8"/>
      <stop offset="100%" stop-color="#00E5FF"/>
    </linearGradient>

    <!-- KPI Numerals: Pure Starlight White -> Ice Cyber Cyan -->
    <linearGradient id="starlight-cyan" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF"/>
      <stop offset="58%" stop-color="#F8FAFC"/>
      <stop offset="100%" stop-color="#7DD3FC"/>
    </linearGradient>

    <!-- Cyber Cyan Pulse Bar -->
    <linearGradient id="cyan-pulse" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#38BDF8"/>
      <stop offset="55%" stop-color="#00E5FF"/>
      <stop offset="100%" stop-color="#818CF8"/>
    </linearGradient>

    <!-- Nebula Indigo -> Electric Violet -->
    <linearGradient id="indigo-violet" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#6366F1"/>
      <stop offset="50%" stop-color="#A855F7"/>
      <stop offset="100%" stop-color="#38BDF8"/>
    </linearGradient>

    <!-- Translucent Cosmic Glass Card Fill -->
    <linearGradient id="glass-fill" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#111A3D" stop-opacity="0.88"/>
      <stop offset="52%" stop-color="#0D1530" stop-opacity="0.93"/>
      <stop offset="100%" stop-color="#070C1F" stop-opacity="0.96"/>
    </linearGradient>

    <!-- Outer Card Specular Violet-Cyan Border -->
    <linearGradient id="outer-rim" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#A855F7" stop-opacity="0.46"/>
      <stop offset="45%" stop-color="#6366F1" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="#38BDF8" stop-opacity="0.42"/>
    </linearGradient>

    <!-- Inner Module Glass Border -->
    <linearGradient id="glass-rim" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#8B5CF6" stop-opacity="0.36"/>
      <stop offset="50%" stop-color="#38BDF8" stop-opacity="0.26"/>
      <stop offset="100%" stop-color="#6366F1" stop-opacity="0.16"/>
    </linearGradient>

    <!-- Top Specular Highlight Edge -->
    <linearGradient id="top-specular" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#8B5CF6" stop-opacity="0"/>
      <stop offset="25%" stop-color="#C084FC" stop-opacity="0.55"/>
      <stop offset="55%" stop-color="#F8FAFC" stop-opacity="0.65"/>
      <stop offset="80%" stop-color="#38BDF8" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="#38BDF8" stop-opacity="0"/>
    </linearGradient>

    <!-- Outer Holographic Shimmer Sweep -->
    <linearGradient id="holo-sweep" x1="0%" y1="0%" x2="100%" y2="25%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset="44%" stop-color="#A855F7" stop-opacity="0.06"/>
      <stop offset="50%" stop-color="#F8FAFC" stop-opacity="0.09"/>
      <stop offset="56%" stop-color="#38BDF8" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>

    <!-- Language Bar Specular Glint -->
    <linearGradient id="bar-glint" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset="50%" stop-color="#F8FAFC" stop-opacity="0.44"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>

    <!-- Waveform Stroke (Electric Violet -> Nebula Indigo -> Cyber Cyan) -->
    <linearGradient id="wave-stroke" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#A855F7"/>
      <stop offset="28%" stop-color="#8B5CF6"/>
      <stop offset="56%" stop-color="#38BDF8"/>
      <stop offset="84%" stop-color="#00E5FF"/>
      <stop offset="100%" stop-color="#C084FC"/>
    </linearGradient>

    <!-- Waveform Area Fill -->
    <linearGradient id="wave-area" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.34"/>
      <stop offset="48%" stop-color="#8B5CF6" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#040714" stop-opacity="0"/>
    </linearGradient>

    <!-- Waveform Scanning Highlight -->
    <linearGradient id="scan-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#A855F7" stop-opacity="0"/>
      <stop offset="50%" stop-color="#8B5CF6" stop-opacity="0.16"/>
      <stop offset="78%" stop-color="#00E5FF" stop-opacity="0.24"/>
      <stop offset="100%" stop-color="#38BDF8" stop-opacity="0"/>
    </linearGradient>

    <!-- Waveform Panel Rim -->
    <linearGradient id="wave-panel-rim" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.42"/>
      <stop offset="55%" stop-color="#8B5CF6" stop-opacity="0.32"/>
      <stop offset="100%" stop-color="#00E5FF" stop-opacity="0.26"/>
    </linearGradient>

    <!-- Subtle Cosmic Micro-Dot Grid Pattern -->
    <pattern id="micro-grid" width="24" height="24" patternUnits="userSpaceOnUse">
      <circle cx="1" cy="1" r="0.75" fill="#818CF8" fill-opacity="0.11"/>
    </pattern>

    <!-- Soft Nebula Ambient Glow -->
    <filter id="aurora-blur" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="42"/>
    </filter>

    <!-- Crisp Cyber Cyan / Violet Telemetry Glow -->
    <filter id="cyan-glow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="2.8" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>

    <clipPath id="card-clip">
      <rect x="0.5" y="0.5" width="1199" height="259" rx="20"/>
    </clipPath>

    <clipPath id="lang-bar-clip">
      <rect x="${barX}" y="${barY}" width="${barW}" height="${barH}" rx="5"/>
    </clipPath>

    <clipPath id="wave-box-clip">
      <rect x="${waveXMin}" y="${waveYTop - 4}" width="${waveXMax - waveXMin}" height="${waveYBottom - waveYTop + 6}" rx="4"/>
    </clipPath>
  </defs>

  <style>
    .font-display {
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
    }
    .font-mono {
      font-family: 'SF Mono', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    }
    .eyebrow {
      font-family: 'SF Mono', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      font-size: 10.5px;
      font-weight: 600;
      letter-spacing: 0.22em;
    }
    .kpi-label {
      font-family: 'SF Mono', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      font-size: 9.5px;
      font-weight: 600;
      letter-spacing: 0.16em;
    }
    .kpi-num {
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
      font-size: 32px;
      font-weight: 700;
      letter-spacing: -0.02em;
    }
    .kpi-stack {
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
      font-size: ${kpi4FontSize}px;
      font-weight: 700;
      letter-spacing: 0.03em;
    }
    .kpi-sub {
      font-family: 'SF Mono', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      font-size: 9.8px;
      font-weight: 500;
      letter-spacing: 0.04em;
    }
    .hud-micro {
      font-family: 'SF Mono', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      font-size: 9.5px;
      font-weight: 500;
      letter-spacing: 0.12em;
    }
    .mono-legend {
      font-family: 'SF Mono', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      font-size: 9.8px;
      font-weight: 500;
      letter-spacing: 0.01em;
    }

    @keyframes auroraDrift {
      0%, 100% { transform: translate(0px, 0px); opacity: 0.18; }
      50% { transform: translate(22px, 10px); opacity: 0.28; }
    }
    @keyframes auroraDriftRev {
      0%, 100% { transform: translate(0px, 0px); opacity: 0.16; }
      50% { transform: translate(-20px, -10px); opacity: 0.26; }
    }
    @keyframes starTwinkle {
      0%, 100% { opacity: 0.25; }
      50% { opacity: 0.88; }
    }
    @keyframes holoSweep {
      0% { transform: translateX(-380px) skewX(-22deg); }
      32% { transform: translateX(1520px) skewX(-22deg); }
      100% { transform: translateX(1520px) skewX(-22deg); }
    }
    @keyframes beaconBreathe {
      0% { transform: scale(1); opacity: 0.72; }
      70% { transform: scale(2.35); opacity: 0; }
      100% { transform: scale(2.35); opacity: 0; }
    }
    @keyframes barShimmer {
      0% { transform: translateX(-160px); }
      45% { transform: translateX(740px); }
      100% { transform: translateX(740px); }
    }
    @keyframes scanSweep {
      0% { transform: translateX(-90px); opacity: 0; }
      10% { opacity: 1; }
      85% { opacity: 1; }
      100% { transform: translateX(460px); opacity: 0; }
    }

    .orb-a { animation: auroraDrift 16s ease-in-out infinite; }
    .orb-b { animation: auroraDriftRev 18s ease-in-out infinite; }
    .star-a { animation: starTwinkle 6.2s ease-in-out infinite; }
    .star-b { animation: starTwinkle 8.4s ease-in-out 2.1s infinite; }
    .star-c { animation: starTwinkle 7.3s ease-in-out 4.3s infinite; }
    .holo-sheen { animation: holoSweep 12s cubic-bezier(0.4, 0, 0.2, 1) infinite; }
    .beacon-ring {
      transform-box: fill-box;
      transform-origin: center;
      animation: beaconBreathe 3.6s ease-out infinite;
    }
    .bar-sheen { animation: barShimmer 8.5s ease-in-out infinite; }
    .wave-scanner { animation: scanSweep 9.5s ease-in-out infinite; }

    @media (prefers-reduced-motion: reduce) {
      * { animation: none !important; }
      .smil-motion { display: none; }
    }
  </style>

  <!-- Deep Cosmic Space Backing Card -->
  <rect x="0.5" y="0.5" width="1199" height="259" rx="20" fill="url(#space-canvas)"/>

  <!-- Clipped Cosmic Starfield, Nebula & Micro-Grid Layer -->
  <g clip-path="url(#card-clip)">
    <rect x="0" y="0" width="1200" height="260" fill="url(#micro-grid)"/>
    <ellipse cx="180" cy="24" rx="300" ry="130" fill="#8B5CF6" filter="url(#aurora-blur)" class="orb-a"/>
    <ellipse cx="1030" cy="228" rx="310" ry="135" fill="#38BDF8" filter="url(#aurora-blur)" class="orb-b"/>
    <ellipse cx="600" cy="12" rx="260" ry="86" fill="#6366F1" opacity="0.16" filter="url(#aurora-blur)"/>
${starFieldMarkup}
    <rect x="0" y="-40" width="240" height="340" fill="url(#holo-sweep)" class="holo-sheen"/>
    <rect x="90" y="0.5" width="1020" height="1.2" fill="url(#top-specular)"/>
  </g>

  <!-- Outer Specular Cosmic Rim -->
  <rect x="0.5" y="0.5" width="1199" height="259" rx="20" fill="none" stroke="url(#outer-rim)" stroke-width="1"/>

  <!-- Precision HUD Registration Brackets -->
  <g fill="none" stroke="url(#violet-cyan)" stroke-opacity="0.60" stroke-width="1.2" stroke-linecap="round">
    <path d="M 14 25 L 14 14 L 25 14"/>
    <path d="M 1175 14 L 1186 14 L 1186 25"/>
    <path d="M 14 235 L 14 246 L 25 246"/>
    <path d="M 1175 246 L 1186 246 L 1186 235"/>
  </g>

  <!-- Header Strip -->
  <g>
    <!-- 4-Point Cosmic Star Sparkle Emblem -->
    <path d="M 35 22.5 C 35.6 27.2 36.8 28.4 41.5 29 C 36.8 29.6 35.6 30.8 35 35.5 C 34.4 30.8 33.2 29.6 28.5 29 C 33.2 28.4 34.4 27.2 35 22.5 Z" fill="url(#violet-cyan)" filter="url(#cyan-glow)"/>
    <text x="48" y="33" class="eyebrow" fill="url(#violet-cyan)">LIVE TELEMETRY // GITHUB ENGINE</text>

    <text x="1062" y="33" text-anchor="end" class="hud-micro" fill="#8596B8">UPDATED ${syncedText}</text>

    <!-- Pulsing Cyber Cyan Synced Beacon Pill -->
    <rect x="1076" y="18" width="96" height="22" rx="11" fill="#091128" stroke="#38BDF8" stroke-opacity="0.40" stroke-width="1"/>
    <circle cx="1093" cy="29" r="3.2" fill="#00E5FF" class="beacon-ring"/>
    <circle cx="1093" cy="29" r="3.2" fill="#00E5FF" filter="url(#cyan-glow)"/>
    <text x="1105" y="32.5" class="hud-micro" fill="#38BDF8" font-weight="600">${beaconText}</text>
  </g>

  <!-- KPI Row: 4 Translucent Cosmic Glass Readout Modules -->
  <!-- KPI 01: Contributions (12M) -->
  <g>
    <rect x="28" y="52" width="274" height="94" rx="14" fill="url(#glass-fill)" stroke="url(#glass-rim)" stroke-width="1"/>
    <rect x="46" y="52.5" width="44" height="2" rx="1" fill="url(#violet-cyan)"/>
    <!-- Pulse / Activity Icon -->
    <path d="M 46 70 L 49.5 70 L 51.5 65.5 L 54.5 74.5 L 56.5 70 L 60 70" fill="none" stroke="#C084FC" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round"/>
    <text x="66" y="73" class="kpi-label" fill="#A5B4FC">CONTRIBUTIONS (12M)</text>
    <text x="286" y="73" text-anchor="end" class="hud-micro" fill="#6B7FA6">01</text>
    <text x="46" y="113" class="kpi-num" fill="url(#starlight-cyan)">${kpi1Value}</text>
    <text x="46" y="134" class="kpi-sub" fill="#94A3B8">${kpi1Sub}</text>
  </g>

  <!-- KPI 02: Original Repos -->
  <g>
    <rect x="318" y="52" width="274" height="94" rx="14" fill="url(#glass-fill)" stroke="url(#glass-rim)" stroke-width="1"/>
    <rect x="336" y="52.5" width="44" height="2" rx="1" fill="url(#cyan-pulse)"/>
    <!-- Isometric Cube Icon -->
    <g fill="none" stroke="#38BDF8" stroke-width="1.25" stroke-linejoin="round">
      <path d="M 342 64.5 L 347.5 67.3 L 347.5 73.2 L 342 76 L 336.5 73.2 L 336.5 67.3 Z"/>
      <path d="M 336.5 67.3 L 342 70.2 L 347.5 67.3 M 342 70.2 L 342 76"/>
    </g>
    <text x="355" y="73" class="kpi-label" fill="#7DD3FC">ORIGINAL REPOS</text>
    <text x="576" y="73" text-anchor="end" class="hud-micro" fill="#6B7FA6">02</text>
    <text x="336" y="113" class="kpi-num" fill="url(#starlight-cyan)">${kpi2Value}</text>
    <text x="336" y="134" class="kpi-sub" fill="#94A3B8">${kpi2Sub}</text>
  </g>

  <!-- KPI 03: Peak Week -->
  <g>
    <rect x="608" y="52" width="274" height="94" rx="14" fill="url(#glass-fill)" stroke="url(#glass-rim)" stroke-width="1"/>
    <rect x="626" y="52.5" width="44" height="2" rx="1" fill="url(#wave-stroke)"/>
    <!-- Signal Peak Icon -->
    <g fill="none" stroke="#00E5FF" stroke-width="1.3" stroke-linecap="round">
      <line x1="627" y1="74" x2="627" y2="70"/>
      <line x1="631" y1="74" x2="631" y2="67"/>
      <line x1="635" y1="74" x2="635" y2="64"/>
      <line x1="639" y1="74" x2="639" y2="68.5"/>
    </g>
    <text x="647" y="73" class="kpi-label" fill="#7DD3FC">PEAK WEEK</text>
    <text x="866" y="73" text-anchor="end" class="hud-micro" fill="#6B7FA6">03</text>
    <text x="626" y="113" class="kpi-num" fill="url(#starlight-cyan)">${kpi3Value}</text>
    <text x="626" y="134" class="kpi-sub" fill="#94A3B8">${kpi3Sub}</text>
  </g>

  <!-- KPI 04: Primary Stack -->
  <g>
    <rect x="898" y="52" width="274" height="94" rx="14" fill="url(#glass-fill)" stroke="url(#glass-rim)" stroke-width="1"/>
    <rect x="916" y="52.5" width="44" height="2" rx="1" fill="url(#indigo-violet)"/>
    <!-- Stacked Layers Icon -->
    <g fill="none" stroke="#A855F7" stroke-width="1.25" stroke-linejoin="round">
      <path d="M 922.5 64.5 L 928.5 67.5 L 922.5 70.5 L 916.5 67.5 Z"/>
      <path d="M 916.5 71 L 922.5 74 L 928.5 71"/>
    </g>
    <text x="936" y="73" class="kpi-label" fill="#C4B5FD">PRIMARY STACK</text>
    <text x="1156" y="73" text-anchor="end" class="hud-micro" fill="#6B7FA6">04</text>
    <text x="916" y="112" class="kpi-stack" fill="url(#cosmic-stack-ink)">${kpi4Value}</text>
    <text x="916" y="134" class="kpi-sub" fill="#94A3B8">${kpi4Sub}</text>
  </g>

  <!-- Bottom Left Panel: Language Energy Spectrum -->
  <g>
    <rect x="28" y="160" width="664" height="84" rx="14" fill="url(#glass-fill)" stroke="url(#glass-rim)" stroke-width="1"/>
    <text x="46" y="180" class="kpi-label" fill="#C4B5FD">LANGUAGE ENERGY SPECTRUM</text>
    <text x="674" y="180" text-anchor="end" class="hud-micro" fill="#7D8EB0">TOP 5 · OWN NON-FORK REPOS</text>

    <!-- Energy Bar Track -->
    <rect x="${barX}" y="${barY}" width="${barW}" height="${barH}" rx="5" fill="#050918"/>

    <!-- Segmented Glowing Bar -->
    <g clip-path="url(#lang-bar-clip)">
${segmentRects.join('\n')}
${separatorLines.join('\n')}
      <rect x="${barX}" y="${barY}" width="140" height="${barH}" fill="url(#bar-glint)" class="bar-sheen"/>
    </g>
    <rect x="${barX}" y="${barY}" width="${barW}" height="${barH}" rx="5" fill="none" stroke="#A855F7" stroke-opacity="0.22" stroke-width="0.8"/>

    <!-- Clean Inline Legend (5 Even Slots) -->
${legendItems}
  </g>

  <!-- Bottom Right Panel: 53-Week Contribution Pulse Waveform -->
  <g>
    <rect x="708" y="160" width="464" height="84" rx="14" fill="#060B1E" stroke="url(#wave-panel-rim)" stroke-width="1"/>
    <text x="724" y="178" class="kpi-label" fill="#38BDF8">ACTIVITY PULSE // ${metrics.totalWeeks}W SIGNAL</text>
    <text x="1156" y="178" text-anchor="end" class="hud-micro" fill="#A5B4FC">PEAK ${kpi3Value}/WK</text>

    <!-- Subtle Reference Grid -->
    <line x1="${waveXMin}" y1="194" x2="${waveXMax}" y2="194" stroke="#818CF8" stroke-opacity="0.14" stroke-dasharray="2 4"/>
    <line x1="${waveXMin}" y1="214" x2="${waveXMax}" y2="214" stroke="#818CF8" stroke-opacity="0.14" stroke-dasharray="2 4"/>
    <line x1="${waveXMin}" y1="${waveYBottom}" x2="${waveXMax}" y2="${waveYBottom}" stroke="#38BDF8" stroke-opacity="0.26" stroke-width="0.9"/>

    <!-- Peak Drop Line -->
    <line x1="${peakPoint.x.toFixed(2)}" y1="${peakPoint.y.toFixed(2)}" x2="${peakPoint.x.toFixed(2)}" y2="${waveYBottom}" stroke="#A855F7" stroke-opacity="0.45" stroke-width="1" stroke-dasharray="2 2"/>

    <!-- Waveform Area + Animated Scan Highlight -->
    <g clip-path="url(#wave-box-clip)">
      <path d="${areaPath}" fill="url(#wave-area)"/>
      <rect x="${waveXMin}" y="${waveYTop - 4}" width="84" height="${waveYBottom - waveYTop + 6}" fill="url(#scan-grad)" class="wave-scanner"/>
    </g>

    <!-- Glowing Contribution Curve -->
    <path d="${linePath}" fill="none" stroke="url(#wave-stroke)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" filter="url(#cyan-glow)"/>

    <!-- Peak Week Starlight Marker -->
    <circle cx="${peakPoint.x.toFixed(2)}" cy="${peakPoint.y.toFixed(2)}" r="5" fill="#A855F7" fill-opacity="0.28"/>
    <circle cx="${peakPoint.x.toFixed(2)}" cy="${peakPoint.y.toFixed(2)}" r="2.3" fill="#F8FAFC" stroke="#38BDF8" stroke-width="0.9"/>

    <!-- Animated Travelling Cyber Cyan Pulse along Actual Curve -->
    <g class="smil-motion">
      <circle r="6" fill="#00E5FF" fill-opacity="0.26"/>
      <circle r="2.8" fill="#FFFFFF" stroke="#00E5FF" stroke-width="1.2" filter="url(#cyan-glow)"/>
      <animateMotion path="${linePath}" dur="10s" repeatCount="indefinite" calcMode="linear"/>
    </g>
  </g>
</svg>
`;
}

async function main() {
  const token = resolveGitHubToken();
  let rawData;

  if (token) {
    try {
      rawData = await fetchLiveTelemetry(token);
      console.log(`[telemetry] Live GraphQL telemetry fetched for ${USERNAME}.`);
    } catch (err) {
      console.warn(
        `[telemetry] Live fetch failed (${err.message}); falling back to verified baseline snapshot.`
      );
      rawData = { ...BASELINE_SNAPSHOT, syncedAt: new Date().toISOString() };
    }
  } else {
    console.warn(
      '[telemetry] No GITHUB_TOKEN or authenticated gh CLI found; using verified baseline snapshot.'
    );
    rawData = { ...BASELINE_SNAPSHOT, syncedAt: new Date().toISOString() };
  }

  const metrics = computeMetrics(rawData);
  const svg = renderTelemetrySvg(metrics);

  mkdirSync(dirname(OUTPUT_PATH), { recursive: true });
  writeFileSync(OUTPUT_PATH, svg, 'utf8');

  // Privacy-safe aggregate summary log (never logs any repository names)
  const langSummary = metrics.top5
    .map((l) => `${l.displayName} ${l.pctLabel}%`)
    .join(', ');

  console.log(`[telemetry] Rendered ${OUTPUT_PATH}`);
  console.log(
    `[telemetry] Source: ${metrics.source} | Contributions(12M): ${metrics.totalContributions} | Own Repos: ${metrics.originalRepos} (${metrics.publicRepos} Public, ${metrics.privateRepos} Private) | Stars: ${metrics.totalStars} | Peak Week: ${metrics.peakWeek} | Active Weeks: ${metrics.activeWeeks}/${metrics.totalWeeks} | Primary Stack: ${metrics.primaryStackLabel}`
  );
  console.log(`[telemetry] Top 5 Languages: ${langSummary}`);
}

main().catch((err) => {
  console.error('[telemetry] Fatal error:', err);
  process.exitCode = 1;
});
