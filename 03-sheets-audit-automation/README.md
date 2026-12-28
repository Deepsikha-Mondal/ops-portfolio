# Google Sheets audit tool

**Problem.** Picking audit cases by hand is slow and can favour some agents. The weekly summary gets retyped every time.

**What it does**

1. Picks the same number of random cases for every agent.
2. Builds a scorecard with Yes/No drop-downs, weighted scores and a Pass or Coach result.
3. Emails you a summary: pass rate, most missed checks and who needs coaching. It can run every Monday.

**Try it**

1. Open a new Google Sheet, then Extensions > Apps Script.
2. Paste in `Code.gs` and save. Reload the Sheet.
3. Use the new **Audit tools** menu from top to bottom. Google asks for permission the first time.

To use your own cases, make a `Cases` tab with the columns Case ID, Agent, Queue, Closed on. Change the checks and points at the top of `Code.gs`.

**Tests.** `node test.js` checks the sampling and scoring.

**Note.** Step 2 replaces the existing Scorecard tab. Copy last week's tab first if you want to keep it.
