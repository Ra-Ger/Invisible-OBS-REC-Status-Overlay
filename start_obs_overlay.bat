@echo off
setlocal EnableDelayedExpansion

set "SCRIPT_PATH=%~dp0obs_rec_overlay.py"
if not exist "%SCRIPT_PATH%" (
    echo [ERROR] Not found obs_rec_overlay.py w: %~dp0
    pause
    exit /b 1
)

rem 1. search pythonw.exe
set "PYTHONW_EXE="
for /f "delims=" %%P in ('where pythonw 2^>nul') do (
    if not defined PYTHONW_EXE set "PYTHONW_EXE=%%P"
)
if not defined PYTHONW_EXE (
    for %%D in (
        "%LocalAppData%\Programs\Python"
        "C:\Program Files"
        "D:\Program Files"
    ) do (
        if exist "%%~D" (
            for /f "delims=" %%F in ('dir /b /s "%%~D\pythonw.exe" 2^>nul') do (
                if not defined PYTHONW_EXE set "PYTHONW_EXE=%%F"
            )
        )
    )
)
if not defined PYTHONW_EXE (
    echo [ERROR]  pythonw.exe didn't exist. 
    pause
    exit /b 1
)

rem 2. Searching obs64.exe 
set "OBS_EXE="
for %%O in (
    "D:\Program Files\obs-studio\bin\64bit\obs64.exe"
    "C:\Program Files\obs-studio\bin\64bit\obs64.exe"
    "%ProgramFiles%\obs-studio\bin\64bit\obs64.exe"
) do (
    if not defined OBS_EXE if exist "%%~O" set "OBS_EXE=%%~O"
)

if not defined OBS_EXE (
    for %%K in (
        "HKLM\SOFTWARE\OBS Studio"
        "HKLM\SOFTWARE\WOW6432Node\OBS Studio"
    ) do (
        if not defined OBS_EXE (
            for /f "tokens=2*" %%A in ('reg query %%K 2^>nul') do (
                if exist "%%~B\bin\64bit\obs64.exe" set "OBS_EXE=%%~B\bin\64bit\obs64.exe"
            )
        )
    )
)

if not defined OBS_EXE (
    echo [ERROR] Nie udalo sie automatycznie znalezc obs64.exe.
    pause
    exit /b 1
)

rem 3. Run overlay and OBS
start "" "%PYTHONW_EXE%" "%SCRIPT_PATH%"
for %%I in ("%OBS_EXE%") do set "OBS_BIN_DIR=%%~dpI"
cd /d "%OBS_BIN_DIR%"
start "" "%OBS_EXE%"

endlocal
exit /b 0