@echo off
setlocal
cd /d "%~dp0"
for %%N in (zero sequence mixed) do (
  call run.bat assemble -i examples/vector_%%N.csv -o build/%%N.bin
  if errorlevel 1 exit /b 1
  call run.bat run -i build/%%N.bin -o build/%%N.xml --start 100 --end 108
  if errorlevel 1 exit /b 1
)
