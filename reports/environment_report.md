# Environment report

Checked on 2026-12-28. Nothing was installed or changed during the checks. No Hadoop service was started.

## Hardware
| Item | Found | Meaning |
|---|---|---|
| CPU | Intel i7-8665U, 4 cores / 8 threads | Enough for this dataset |
| RAM | 15.8 GB total, 2.7 GB free at check time | Close other programs before running Spark and HDFS |
| Disk C: | 95 GB free of 194 GB (rechecked later the same day; first check: 3 GB free of 96 GB) | Enough space |
| Disk E: | 64 GB free of 186 GB | Good place for the Python environment |
| Disk F: | 55 GB free of 96 GB (rechecked; first check: 153 GB free of 194 GB) | Spare space |

## Software
| Tool | Plan | Found | Status |
|---|---|---|---|
| Operating system | Ubuntu 22.04 (WSL) | Windows 11 Pro | Differs, by student's choice |
| Python | - | 3.15 (default), 3.14, 3.13 (Anaconda), 3.11.9 | Use 3.11 for the project |
| Java | OpenJDK 11 | OpenJDK 1.8.0_412 | Differs; Spark 3.5 supports Java 8 (8u371 or later) |
| Hadoop | 3.4.1 | 3.3.6 with winutils.exe and hadoop.dll | Differs; version command works |
| HDFS | Required | Configured: hdfs://localhost:9000, replication 1, data in C:\Hadoop\data | Not started or tested |
| PySpark | 3.5.7 | Not found | To install |
| Jupyter | Needed | Only in Anaconda (Python 3.13) | To install in the project environment |
| Git | Needed | 2.56.0 | Ready |
| Power BI Desktop | Needed in Phase 10 | Not found | Install later |
| MySQL | Needed in Phase 10 | Not found | Install later |

The packages in requirements.txt, except PySpark, resolved for Python 3.11 on Windows in four separate dry runs that
shared the NumPy, pandas and PyArrow pins. PySpark 3.5.7 was confirmed to exist on PyPI (317 MB). A full install has
not been tested.

## Issues
1. **Hadoop fails from the project folder.** `hadoop version` works from `C:\Hadoop` and `E:\`, but gives errors from
   `E:\Big Data project(LAB)`, whose name contains spaces and brackets. Tested workaround:
   `subst P: "E:\Big Data project(LAB)\Agricultural_Market_Price_Analysis"`, then work from `P:\`.
   Hadoop ran and listed a project file that way. The test drive was removed afterwards.
2. **HDFS storage already exists** in `C:\Hadoop\data`, and parts of it could not be read with normal permissions.
   It may hold earlier work, so it must not be formatted without checking.
3. **C: was full during the first checks.** Resolved: the drive is now larger and has about 95 GB free.
4. **Version differences** (operating system, Java, Hadoop) were approved by the instructor, as reported by the student on 2026-12-28.
