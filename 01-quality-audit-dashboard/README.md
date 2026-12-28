# Quality audit dashboard

**Problem.** Audit scores say how a team is doing, but not what to fix first or who needs help.

**Data.** 6,546 simulated audits in 2025, across 12 agents and 4 queues. `python generate_data.py` recreates it. The fall in errors after each SOP is an assumption written into the simulation.

- `data/audits.csv`: one row per audit. `has_error` is 1 or 0. `root_cause` is blank when there is no error.
- `data/sop_log.csv`: the root cause each SOP targets and the date it went live.

**What the sample shows**

- The top three root causes make up 59% of errors.
- The error rate falls from 28% (January to March) to 14% (October to December).
- Error rates by agent range from 13% to 31%, so coaching can be targeted.

See [BUILD_GUIDE.md](BUILD_GUIDE.md) to rebuild the dashboard.
