/**
 * Audit sampler for Google Sheets.
 * Picks a fair weekly sample of cases, builds the scorecard, and emails a summary.
 *
 * Setup: open a new Google Sheet > Extensions > Apps Script, paste this file,
 * save, reload the Sheet, then use the "Audit tools" menu from top to bottom.
 */
const SETTINGS = { perAgent: 5, passMark: 90 };
const CHECKS = [            // scorecard checks and the points each one is worth
  ['Correct category', 20],
  ['Attributes complete', 25],
  ['Case notes complete', 15],
  ['SLA step followed', 25],
  ['Right team or owner', 15],
];

function onOpen() {
  SpreadsheetApp.getUi().createMenu('Audit tools')
    .addItem('1. Create sample cases', 'createSampleCases')
    .addItem('2. Pick audit sample', 'pickSample')
    .addItem('3. Email me the summary', 'emailSummary')
    .addSeparator()
    .addItem('Email the summary every Monday', 'scheduleWeekly')
    .addToUi();
}

/** Fill a "Cases" tab with made-up cases so the tool can be tried straight away. */
function createSampleCases() {
  const queues = ['Listings', 'Orders', 'Inventory', 'Pricing'];
  const rows = [['Case ID', 'Agent', 'Queue', 'Closed on']];
  for (let i = 1; i <= 240; i++) {
    const closed = new Date();
    closed.setDate(closed.getDate() - (i % 7));
    rows.push(['CASE-' + String(i).padStart(4, '0'), 'Agent ' + String(1 + i % 12).padStart(2, '0'), queues[(i * 7) % 4], closed]);
  }
  writeTab('Cases', rows);
}

/** Pick the same number of random cases for each agent and lay out the scorecard. */
function pickSample() {
  const tab = SpreadsheetApp.getActive().getSheetByName('Cases');
  if (!tab) throw new Error('No "Cases" tab yet. Run step 1, or add your own cases.');
  const cases = tab.getDataRange().getValues().slice(1);
  const picked = sampleByAgent(cases, SETTINGS.perAgent, Math.random);
  const n = CHECKS.length;
  const header = ['Case ID', 'Agent', 'Queue', ...CHECKS.map(([name, pts]) => name + ' (' + pts + ')'), 'Score', 'Result'];
  const rows = picked.map((c, i) => {
    const r = i + 2, first = columnLetter(4), last = columnLetter(3 + n), score = columnLetter(4 + n);
    const points = '{' + CHECKS.map(c => c[1]).join(',') + '}';
    const range = first + r + ':' + last + r;
    return [c[0], c[1], c[2], ...CHECKS.map(() => ''),
      `=IF(COUNTA(${range})<${n},"",SUMPRODUCT((${range}="Yes")*${points}))`,
      `=IF(${score}${r}="","",IF(${score}${r}>=${SETTINGS.passMark},"Pass","Coach"))`];
  });
  const out = writeTab('Scorecard', [header, ...rows]);
  const yesNo = SpreadsheetApp.newDataValidation().requireValueInList(['Yes', 'No'], true).build();
  out.getRange(2, 4, rows.length, n).setDataValidation(yesNo);
}

/** Email the pass rate, the most-missed check and the agents who need coaching. */
function emailSummary() {
  const tab = SpreadsheetApp.getActive().getSheetByName('Scorecard');
  if (!tab) throw new Error('No "Scorecard" tab yet. Run step 2 first.');
  const s = summarise(tab.getDataRange().getValues(), CHECKS.length);
  if (!s.audited) throw new Error('No completed audits yet. Fill in Yes or No for a few cases.');
  MailApp.sendEmail(Session.getEffectiveUser().getEmail(), 'Weekly audit summary: ' + s.passRate + '% passed', summaryText(s));
}

function scheduleWeekly() {
  ScriptApp.getProjectTriggers().filter(t => t.getHandlerFunction() === 'emailSummary').forEach(t => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger('emailSummary').timeBased().onWeekDay(ScriptApp.WeekDay.MONDAY).atHour(9).create();
}

// ---------- Plain functions (no Google services), so they can be tested ----------

function sampleByAgent(cases, perAgent, random) {
  const byAgent = {};
  cases.forEach(c => { if (c[1]) (byAgent[c[1]] = byAgent[c[1]] || []).push(c); });
  return Object.keys(byAgent).sort().flatMap(agent => {
    const pool = byAgent[agent].slice();
    for (let i = pool.length - 1; i > 0; i--) {        // Fisher-Yates shuffle
      const j = Math.floor(random() * (i + 1));
      [pool[i], pool[j]] = [pool[j], pool[i]];
    }
    return pool.slice(0, perAgent);
  });
}

function summarise(values, checkCount) {
  const header = values[0];
  const done = values.slice(1).filter(r => r[3 + checkCount] !== '');
  const passed = done.filter(r => r[4 + checkCount] === 'Pass').length;
  const missed = header.slice(3, 3 + checkCount).map((name, i) => ({ name, count: done.filter(r => r[3 + i] === 'No').length }))
    .sort((a, b) => b.count - a.count);
  const coach = {};
  done.filter(r => r[4 + checkCount] === 'Coach').forEach(r => { coach[r[1]] = (coach[r[1]] || 0) + 1; });
  return {
    audited: done.length,
    passRate: done.length ? Math.round(100 * passed / done.length) : 0,
    average: done.length ? Math.round(done.reduce((t, r) => t + r[3 + checkCount], 0) / done.length) : 0,
    missed: missed.filter(m => m.count),
    coach: Object.entries(coach).sort((a, b) => b[1] - a[1]),
  };
}

function summaryText(s) {
  return [
    `${s.audited} cases audited. ${s.passRate}% passed, average score ${s.average}.`,
    '', 'Most missed checks:', ...(s.missed.length ? s.missed.slice(0, 3).map(m => `- ${m.name}: ${m.count}`) : ['- none']),
    '', 'Needs coaching:', ...(s.coach.length ? s.coach.map(([agent, n]) => `- ${agent}: ${n} case${n > 1 ? 's' : ''}`) : ['- nobody this week']),
  ].join('\n');
}

function columnLetter(n) { return String.fromCharCode(64 + n); }   // up to column Z

function writeTab(name, rows) {
  const book = SpreadsheetApp.getActive();
  const tab = book.getSheetByName(name) || book.insertSheet(name);
  tab.clear();
  tab.getRange(1, 1, tab.getMaxRows(), tab.getMaxColumns()).clearDataValidations();
  tab.getRange(1, 1, rows.length, rows[0].length).setValues(rows);
  tab.getRange(1, 1, 1, rows[0].length).setFontWeight('bold');
  tab.setFrozenRows(1);
  return tab;
}
