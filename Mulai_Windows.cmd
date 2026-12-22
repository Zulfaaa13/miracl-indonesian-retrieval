@echo off
setlocal
pushd "%~dp0" || exit /b 1
py -3 -V >nul 2>&1
if not errorlevel 1 (
  py -3 uji.py
) else (
  python -V >nul 2>&1
  if errorlevel 1 (
    echo Instal Python 3 dari https://www.python.org/downloads/ lalu buka kembali berkas ini.
  ) else (
    python uji.py
  )
)
popd
pause
