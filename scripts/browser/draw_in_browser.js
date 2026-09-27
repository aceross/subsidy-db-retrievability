// Record of the code run in the browser on 25 September 2026, on the
// Search for UK subsidies service (Azure host of searchforuksubsidies.beis.gov.uk).
// It is kept for transparency. The main draw is reproduced offline by
// scripts/draw_sample.py; this file is not needed for that.
//
// Every request below is a GET of a public page, spaced 150 to 300 ms apart.
//
// Timezone (note added after the run): both cutoffs below use
// Date.parse('2023-01-04'), which is midnight UTC, but dates read from the
// pages ('04 January 2023') parse as local midnight. The run was in a UK
// browser, where 4 January is UTC+0, so the two agree. East of UTC, the nine
// eligible schemes dated 4 January 2023 fall before the cutoff and none of the
// 12 drawn schemes is drawn; west of UTC nothing changes. To rerun drawMain,
// set the timezone to UTC or UK time first (TZ=UTC in Node).
// scripts/draw_sample.py compares dates without a timezone and is not affected.
//
// Limits of this record (note added 27 September 2026). The code did not check
// HTTP status codes or that a page had the expected template, so a failed or
// changed page would have been parsed as an empty record: the 11 "empty" IDs are
// parse results, not proven unused IDs. An unreadable 'Date awarded' gives NaN,
// which does not count as before the cutoff, so such an award would have been
// kept; all 35 kept awards have readable dates on or after 4 January 2023. The
// frame loops assume fixed page counts (25 and 16). Which of the other 24
// rejected IDs were empty and which were awarded before the cutoff was not saved
// and cannot be recovered from today's pages.
//
// Any new capture needs its own script: check each response's HTTP status and
// page template, read the pagination rather than fixing page counts, check that
// IDs are unique and that counts match the list, parse dates as dates without a
// timezone and treat unreadable ones as errors, log retries and start and end
// times, and keep a modest pace that respects the service's responses.

function mulberry32(a) {
  return function () {
    a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}

const sleep = ms => new Promise(res => setTimeout(res, ms));

// Read the label/value rows of an award or scheme detail page.
async function fetchRecord(path) {
  const r = await fetch(path, { credentials: 'same-origin' });
  const doc = new DOMParser().parseFromString(await r.text(), 'text/html');
  const f = {};
  doc.querySelectorAll('.govuk-summary-list__row').forEach(row => {
    const k = row.querySelector('dt'), v = row.querySelector('dd');
    if (k && v) f[k.textContent.trim()] = v.textContent.trim().replace(/\s+/g, ' ');
  });
  return f;
}

// 1. Secondary set: uniform draws from award IDs 1..69725 (IDs above 69725
//    returned empty pages that morning). Keep published awards dated on or
//    after 4 Jan 2023 until 35 are kept. Outcome: 63 draws, 11 empty,
//    4 Awaiting Approval, 13 pre-Act, 35 kept.
async function drawSecondarySet() {
  const rnd = mulberry32(20260925), MAXID = 69725, cutoff = Date.parse('2023-01-04');
  const seen = new Set(), kept = [], log = [];
  while (kept.length < 35 && log.length < 400) {
    const id = 1 + Math.floor(rnd() * MAXID);
    if (seen.has(id)) continue;
    seen.add(id);
    const f = await fetchRecord('/searchresultsawardroute/?page=' + id);
    await sleep(250);
    let outcome;
    if (Object.keys(f).length === 0) outcome = 'empty';
    else if (f['Subsidy award status'] !== 'Published') outcome = 'not published';
    else if (Date.parse(f['Date awarded']) < cutoff) outcome = 'pre-Act';
    else { outcome = 'kept'; kept.push(id); }
    log.push([id, outcome]);
  }
  return { kept, log };
}

// 2. Frames: read every row of the standalone awards list (25 pages) and the
//    schemes list (16 pages), 100 rows per page.
async function readFrames() {
  const standalone = [], schemes = [];
  for (let p = 1; p <= 25; p++) {
    const r = await fetch('/standaloneawards/?page=' + p + '&limit=100', { credentials: 'same-origin' });
    const d = new DOMParser().parseFromString(await r.text(), 'text/html');
    d.querySelectorAll('tbody tr').forEach(tr => {
      const tds = tr.querySelectorAll('td'), a = tr.querySelector('a');
      standalone.push({
        id: Number(new URL(a.getAttribute('href'), location.origin).searchParams.get('page')),
        recipient: tds[0].textContent.trim(), awarded: tds[4].textContent.trim(), status: tds[7].textContent.trim(),
      });
    });
    await sleep(250);
  }
  for (let p = 1; p <= 16; p++) {
    const r = await fetch('/schemes/?page=' + p + '&limit=100', { credentials: 'same-origin' });
    const d = new DOMParser().parseFromString(await r.text(), 'text/html');
    d.querySelectorAll('tbody tr').forEach(tr => {
      const tds = tr.querySelectorAll('td');
      schemes.push({ sc: tds[0].textContent.trim(), start: tds[3].textContent.trim(), published: tds[6].textContent.trim() });
    });
    await sleep(250);
  }
  return { standalone, schemes };
}

// 3. Main draw: sort eligible records by number, then Fisher-Yates from the
//    last element down with mulberry32(20260925).
function shuffle(arr, seed) {
  const rnd = mulberry32(seed), a = arr.slice();
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(rnd() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}

function drawMain({ standalone, schemes }) {
  const cutoff = Date.parse('2023-01-04');
  const noTime = s => Date.parse((s || '').replace(/\s+\d{2}:\d{2}:\d{2}$/, ''));
  const saIds = standalone
    .filter(r => r.status === 'Published' && Date.parse(r.awarded) >= cutoff)
    .map(r => r.id).sort((a, b) => a - b);
  const num = s => Number(s.replace(/\D/g, ''));
  const scIds = schemes
    .filter(r => noTime(r.start) >= cutoff && noTime(r.published) >= cutoff)
    .sort((a, b) => num(a.sc) - num(b.sc)).map(r => r.sc);
  return { standalone: shuffle(saIds, 20260925).slice(0, 23), schemes: shuffle(scIds, 20260925).slice(0, 12) };
}
