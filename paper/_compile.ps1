# Figure data -> pdflatex -> bibtex -> pdflatex x2, then the log lines that matter (pages, overfull, undefined)
Set-Location $PSScriptRoot
& c:\0-Code_py_temp\pytorch_py312\Scripts\python.exe make_data.py
pdflatex -interaction=nonstopmode -halt-on-error main.tex | Out-Null
bibtex main | Out-Null
pdflatex -interaction=nonstopmode main.tex | Out-Null
pdflatex -interaction=nonstopmode main.tex | Out-Null
Select-String -Path main.log -Pattern "Output written|Overfull|undefined" | ForEach-Object { $_.Line }
