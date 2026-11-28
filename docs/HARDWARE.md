# Hardware and software used for the Phase 1 profiling run

All profiling numbers in the report (42.6 s for 6,000,000 rows) were measured on
this machine on 2026-11-28. If the script is re-run on another machine, replace
this file with that machine's specification and record the new time — never copy
a timing from another machine.

| Item | Value |
|---|---|
| CPU | AMD EPYC 9D25 (VM: 4 vCPUs presented), 4 physical cores, 4 logical threads |
| RAM | 7.7 GB |
| Disk | overlay disk |
| OS | Linux Ubuntu 24.04, kernel 7.0.0-44, x86_64 |
| Python | 3.12.3 |
| pandas | 2.2.3 |
| PyArrow | 15.0.2 |
| NumPy | 1.26.4 |
| Matplotlib | 3.8.4 |
| MPI / Java | Not used in Phase 1 (serial baseline by design) |

## Recording your own machine (Windows, PowerShell)

```powershell
Get-ComputerInfo | Select-Object CsProcessors, OsName
(Get-CimInstance Win32_Processor).Name
(Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB
python --version
python -c "import pandas, numpy, matplotlib; print(pandas.__version__, numpy.__version__, matplotlib.__version__)"
```

Then write the values into this file and re-run `python src/profile_raw.py` to
record the serial time on your own machine. Do not copy the 42.6 s figure.
