# Project plan and status

Source: "Full Project Execution Plan" PDF. Its phase numbers are used everywhere in this repository.
The assignment and lab manual have the final say on requirements.

| Phase | Work | Assignment part | Status | Evidence / output | Blocker / next action |
|---|---|---|---|---|---|
| 0 | Setup, scope, rules | - | Awaiting student confirmation | README.md, reports/environment_report.md, logs/project_log.csv | Assignment read; lab manual not yet received |
| 1 | Source verification, feasibility | - | Not started | | |
| 2 | Data acquisition | - | Not started | | |
| 3 | Cleaning, integration, data dictionary | - | Not started | | |
| 4 | HDFS and PySpark foundation, EDA | 1 | Not started | | Lab manual needed for its exercises |
| 5 | Analysis, SQL, text study, BigQuery | 2, 3 | Not started | | |
| 6 | Fuel and weather impact | Extension | Not started | | |
| 7 | Machine learning, Gradio | 4 | Not started | | |
| 8 | Structured Streaming | 5 | Not started | | |
| 9 | Quality, privacy, bias, access | 6 | Not started | | |
| 10 | Power BI, live data | 7 | Not started | | Power BI Desktop and MySQL not found |
| 11 | Report, evidence, viva | 8 | Not started | | |

## Working rules
- One small task at a time; student confirmation before each new phase.
- Raw data is never changed. No invented data, results or sources.
- Simulated fields need instructor approval and a clear label.
- Chronological splits only; no future information in model features.
- Ask before deleting, formatting HDFS, changing credentials, or any action that may cost money.
- No secrets or personal data in Git.

## Decisions
| Date | Decision | Status |
|---|---|---|
| 2026-12-28 | Run natively on Windows, not Ubuntu/WSL (student's choice) | Approved by the instructor, as reported by the student |
| 2026-12-28 | Java 8 and Hadoop 3.3.6 instead of Java 11 and Hadoop 3.4.1 | Approved, as reported by the student |
| 2026-12-28 | Simulate quantity, unit cost and comments, with clear labels | Approved, as reported by the student |
| 2026-12-28 | AI assistance on the project | Approved, as reported by the student |
