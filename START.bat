@echo off
setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0"
set "DEJA_PYTHON="
set "DEJA_PYTHON_ARGS="

rem An explicit interpreter is authoritative; an invalid choice is reported.
if defined DEJA_METT_PYTHON (
  call :try_python "%DEJA_METT_PYTHON%" ""
  if not defined DEJA_PYTHON goto explicit_missing
  goto run
)

rem Prefer the project's environment before any global installation.
call :try_python "%~dp0.venv\Scripts\python.exe" ""
call :try_python "%~dp0venv\Scripts\python.exe" ""
if defined DEJA_PYTHON goto run

rem Resolve real executable paths; VS Code no longer has to resolve 'py'.
for /f "delims=" %%P in ('%SystemRoot%\System32\where.exe py.exe 2^>nul') do call :try_python "%%P" "-3"
for /f "delims=" %%P in ('%SystemRoot%\System32\where.exe python.exe 2^>nul') do call :try_python "%%P" ""
for /f "delims=" %%P in ('%SystemRoot%\System32\where.exe python3.exe 2^>nul') do call :try_python "%%P" ""
if defined DEJA_PYTHON goto run

rem Standard per-user installations may exist even without a PATH entry.
if defined LOCALAPPDATA for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python*") do call :try_python "%%D\python.exe" ""
if defined DEJA_PYTHON goto run

echo Python 3.10 oder neuer wurde nicht gefunden.
echo Geprueft: .venv, venv, py.exe, python.exe, python3.exe und lokale Python-Installationen.
echo Ein vorhandener Interpreter kann ueber DEJA_METT_PYTHON angegeben werden.
echo Beispiel: set "DEJA_METT_PYTHON=C:\Pfad zu Python\python.exe"
echo Danach START.bat erneut ausfuehren. Weitere Hinweise stehen in README.md.
set "DEJA_EXIT=1"
goto finish

:explicit_missing
echo Der in DEJA_METT_PYTHON angegebene Interpreter ist nicht ausfuehrbar oder aelter als Python 3.10.
echo Bitte den vollstaendigen Pfad zu python.exe in DEJA_METT_PYTHON pruefen.
set "DEJA_EXIT=1"
goto finish

:run
echo Python: "%DEJA_PYTHON%" %DEJA_PYTHON_ARGS%
rem The task's port remains data in the environment; start.py validates it.
"%DEJA_PYTHON%" %DEJA_PYTHON_ARGS% -u "%~dp0start.py" %*
set "DEJA_EXIT=%ERRORLEVEL%"
goto finish

:try_python
if defined DEJA_PYTHON exit /b 0
if not exist "%~1" exit /b 1
"%~1" %~2 -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>nul
if errorlevel 1 exit /b 1
set "DEJA_PYTHON=%~1"
set "DEJA_PYTHON_ARGS=%~2"
exit /b 0

:finish
if not "%DEJA_EXIT%"=="0" if not defined DEJA_METT_TASK pause
exit /b %DEJA_EXIT%
