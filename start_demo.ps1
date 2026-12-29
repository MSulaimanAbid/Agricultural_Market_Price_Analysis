# CODE:33  Open everything needed for the live demo. Double-click start_demo.cmd to run this.
param([switch]$NoPowerBI)
$root = $PSScriptRoot
function Test-Port($p) { [bool](Get-NetTCPConnection -LocalPort $p -State Listen -ErrorAction SilentlyContinue) }
function Wait-Port($p, $name, $seconds) {
    for ($i = 0; $i -lt $seconds; $i += 2) { if (Test-Port $p) { Write-Host "   $name is ready" -ForegroundColor Green; return $true }; Start-Sleep 2 }
    Write-Host "   $name did not start. Look for an error in its window." -ForegroundColor Red; return $false
}
Write-Host "1. HDFS"
if (-not (Test-Port 9000)) { Start-Process cmd.exe '/c C:\Hadoop\hadoop\sbin\start-dfs.cmd' -WorkingDirectory C:\Hadoop -WindowStyle Minimized }
$ok = (Wait-Port 9000 'NameNode' 60) -and (Wait-Port 9866 'DataNode' 60)
if (-not $ok) { return }
Push-Location C:\Hadoop; hdfs dfsadmin -safemode wait; Pop-Location      # HDFS is read-only for a moment after starting

Write-Host "2. Gradio app (this can take a minute)"
if (-not (Test-Port 7860)) { Start-Process C:\bda\Scripts\python.exe 'src\apps\app_logistic.py' -WorkingDirectory $root -WindowStyle Minimized }
if (Wait-Port 7860 'Gradio app' 120) { Start-Process 'http://127.0.0.1:7860' }

Write-Host "3. Notebooks (your browser opens by itself)"
$open = C:\bda\Scripts\jupyter.exe server list | Select-String -SimpleMatch "$root\notebooks"
if ($open) { Write-Host '   Already open. Use the Jupyter tab in your browser.' }
else { Start-Process C:\bda\Scripts\jupyter-notebook.exe '03_part2_analysis.ipynb' -WorkingDirectory "$root\notebooks" -WindowStyle Minimized }

if (-not $NoPowerBI) { Write-Host "4. Power BI"; Start-Process "$root\dashboards\agri_dashboard.pbix" }
Write-Host "Ready. In the notebook, run the first code cell now. Do not close the minimised windows until the demo is over." -ForegroundColor Green
