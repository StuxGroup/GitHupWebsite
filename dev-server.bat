@echo off
setlocal
REM GitHupWebsite - Local dev server (Windows)
REM Usage: dev-server.bat [--no-dev-mode] [--lan] [port]
REM   port            default: 8000
REM   --no-dev-mode   render the site and demo exactly as production would
REM   --lan           listen on all interfaces so phones/tablets on your network can
REM                   connect (prints the addresses to open); default is 127.0.0.1 only
REM
REM Copies site\ into .dev\public, generates 90 days of example data for the
REM demo monitors in .githup.yml, builds the GitHup status page into
REM .dev\public\demo and serves it all with scripts\devserve.py, so /demo/
REM works locally just like https://githup.stux.group/demo/.
REM
REM GitHup itself is found at %GITHUP_PATH%, else ..\GitHup (a sibling checkout),
REM else it is cloned into .dev\GitHup.
REM DEV_MODE is on by default: the demo shows GitHup's DEV MODE banner and the
REM website's own pages show the shared dev banner too (--no-dev-mode hides both).

set "DIR=%~dp0"
set "PORT=8000"
set "HOST=127.0.0.1"
set "DEV_MODE=1"

:args
if "%~1"=="" goto run
if /i "%~1"=="--no-dev-mode" (
    set "DEV_MODE=0"
) else if /i "%~1"=="--lan" (
    set "HOST=0.0.0.0"
) else (
    set "PORT=%~1"
)
shift
goto args

:run
cd /d "%DIR%"
set "GITHUP=%GITHUP_PATH%"
if not "%GITHUP%"=="" goto found
if exist "%DIR%..\GitHup\githup\__init__.py" (
    set "GITHUP=%DIR%..\GitHup"
    goto found
)
set "GITHUP=%DIR%.dev\GitHup"
if not exist "%GITHUP%" git clone --depth 1 https://github.com/StuxGroup/GitHup.git "%GITHUP%" || exit /b 1

:found
set "PYTHONPATH=%GITHUP%"
set "PYTHONDONTWRITEBYTECODE=1"

if exist .dev\public rmdir /s /q .dev\public
xcopy site .dev\public\ /e /i /q >nul || exit /b 1
REM CHANGELOG.md and VERSION.md feed /changelogs/ and the footer version link.
copy /y CHANGELOG.md .dev\public\ >nul || exit /b 1
copy /y VERSION.md .dev\public\ >nul || exit /b 1
REM The site pages show the dev banner when assets\dev-mode.js says so; the committed copy says
REM false, so only this local build gets true.
if "%DEV_MODE%"=="1" (echo window.DEV_MODE = true;) > ".dev\public\assets\dev-mode.js"
python -m githup demo --config .githup.yml --data-dir .dev/data || exit /b 1
python -m githup site --config .githup.yml --data-dir .dev/data --incidents-file .dev/data/incidents.json --out .dev/public/demo --no-deploy || exit /b 1

if "%DEV_MODE%"=="1" (
    echo GitHup website ^(DEV_MODE=1^) at http://127.0.0.1:%PORT%/  -  demo at http://127.0.0.1:%PORT%/demo/
) else (
    echo GitHup website ^(production rendering^) at http://127.0.0.1:%PORT%/  -  demo at http://127.0.0.1:%PORT%/demo/
)
if "%HOST%"=="0.0.0.0" (
    echo On your local network ^(--lan^), open one of these on the other device:
    for /f "tokens=2 delims=:" %%a in ('ipconfig ^| findstr /c:"IPv4"') do (
        for /f "tokens=* delims= " %%b in ("%%a") do echo     http://%%b:%PORT%/
    )
    echo   ^(usually the 192.168.x.x one; allow Python through the firewall if asked^)
)
REM Dev mode is a copy that is not live: devserve.py marks every page noindex, swaps in a robots.txt
REM with no sitemap and sends X-Robots-Tag. --no-dev-mode serves it the way production renders.
set "LIVE="
if not "%DEV_MODE%"=="1" set "LIVE=--live"
python scripts\devserve.py %LIVE% %PORT% --bind %HOST% --directory .dev/public
