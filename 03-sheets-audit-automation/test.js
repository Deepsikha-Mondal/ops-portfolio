// Tests the plain functions in Code.gs.  Run:  node test.js
const fs = require('fs'), vm = require('vm'), assert = require('assert'), path = require('path');
const ctx = {}; vm.createContext(ctx);
vm.runInContext(fs.readFileSync(path.join(__dirname, 'Code.gs'), 'utf8'), ctx);
const plain = x => JSON.parse(JSON.stringify(x));

const cases = Array.from({ length: 60 }, (_, i) => ['C' + i, 'Agent ' + (i % 4), 'Orders', '']);
cases.push(['C99', 'Agent 9', 'Orders', '']);                       // an agent with only one case
const picked = ctx.sampleByAgent(cases, 5, Math.random);
assert.equal(picked.length, 4 * 5 + 1);
assert.equal(new Set(picked.map(c => c[0])).size, picked.length);   // no case picked twice

const s = plain(ctx.summarise([
  ['Case ID', 'Agent', 'Queue', 'A', 'B', 'Score', 'Result'],
  ['1', 'Agent 1', 'Q', 'Yes', 'Yes', 100, 'Pass'],
  ['2', 'Agent 2', 'Q', 'Yes', 'No', 60, 'Coach'],
  ['3', 'Agent 2', 'Q', '', '', '', ''],
], 2));
assert.deepEqual(s, { audited: 2, passRate: 50, average: 80, missed: [{ name: 'B', count: 1 }], coach: [['Agent 2', 1]] });
assert.match(ctx.summaryText(s), /50% passed/);
console.log('All tests passed');
