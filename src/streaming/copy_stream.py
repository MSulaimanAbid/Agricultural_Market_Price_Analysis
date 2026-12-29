# CODE:33  Step 5.1 - copy the files one at a time into an HDFS folder
"""Usage: python copy_stream.py <local folder> <HDFS folder> <first file> <last file> <seconds between files>"""
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

local, target, first, last, wait = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5])
for i in range(first, last + 1):
    file = local / f"part_{i:02d}.csv"
    subprocess.run(f"hdfs dfs -put -f {file.as_posix()} {target}/", shell=True, check=True, cwd="C:/Hadoop")
    print(datetime.now().strftime("%H:%M:%S"), "copied", file.name, flush=True)
    time.sleep(wait)
