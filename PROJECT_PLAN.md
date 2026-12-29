# Project plan and status

Source: "Full Project Execution Plan" PDF. Its phase numbers are used everywhere in this repository.
The assignment and lab manual have the final say on requirements.

| Part | Work | Status on 2026-12-29 | Output | Still needed |
|---|---|---|---|---|
| 1 | Setup, HDFS, EDA, PySpark | Code done | notebooks/02_pandas_eda.ipynb, reports/step1-8_data_profiling_report.docx | Screenshot retakes, paper work, review |
| 2 | Analysis, SQL, case study | Code done | notebooks/03_part2_analysis.ipynb | Student run and screenshots; the manual's own orders_udf exercise |
| 3 | BigQuery and ETL | Tables loaded (600, 20, 6 and 4,119 rows) | src/ingestion/load_bigquery.py, sql/ | Google Sheet; own query run; the manual's taxi queries 1-10 |
| 4 | Machine learning, Gradio | Code done | notebooks/04_part4_machine_learning.ipynb, src/apps/ | Student run and screenshots |
| 5 | Streaming | Code done | notebooks/05_part5_streaming.ipynb, src/streaming/ | Student run and screenshots |
| 6 | Quality and privacy | Code done | notebooks/06_part6_quality_privacy.ipynb | Student run and screenshots |
| 7 | Power BI, live data | Steps 7.1, 7.2 and 7.4 built; 7.3 needs small fixes | dashboards/agri_dashboard.pbix, src/powerbi/ | Dashboard, live sheet, two more YouTube snapshots, sentiment page |
| 8 | Report, poster, slides, defence | Report, poster and slides drafted | reports/project_report.docx, project_slides.pptx, project_poster.pdf | Update after Part 7; print the poster; hand-drawn diagram; viva |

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
| 2026-12-29 | Use part code 33 for all parts until the instructor gives new codes | Temporary |
| 2026-12-29 | Use petrol prices only; no reliable diesel history was found | Decided |
