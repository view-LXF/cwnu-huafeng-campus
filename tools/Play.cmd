@echo off
setlocal EnableExtensions DisableDelayedExpansion
rem Open only the local campus page. Leave other browser profiles untouched.
set "PAGE=%~dp0Huafeng.html"
if not exist "%PAGE%" set "PAGE=%~dp0..\build\index.html"
if not exist "%PAGE%" (
  echo Place Play.cmd beside Huafeng.html or build the project first.
  pause
  exit /b 1
)
set "BROWSER="
for %%B in (
  "%ProgramFiles%\Google\Chrome\Application\chrome.exe"
  "%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"
  "%LocalAppData%\Google\Chrome\Application\chrome.exe"
  "%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe"
  "%ProgramFiles%\Microsoft\Edge\Application\msedge.exe"
  "%LocalAppData%\Microsoft\Edge\Application\msedge.exe"
) do if not defined BROWSER if exist "%%~fB" set "BROWSER=%%~fB"
if not defined BROWSER (
  echo Chrome and Edge were not found. Open the HTML in a WebGL browser.
  pause
  exit /b 1
)
for %%B in ("%BROWSER%") do set "PROFILE=%TEMP%\HuafengCampus-%%~nB"
for %%F in ("%PAGE%") do set "PAGE=%%~fF"
start "" "%BROWSER%" --user-data-dir="%PROFILE%" --enable-gpu --no-first-run --no-default-browser-check --force_high_performance_gpu --use-angle=d3d11 --new-window "%PAGE%"
