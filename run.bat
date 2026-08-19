@echo off
setlocal enabledelayedexpansion

if "%1"=="setup" (
    call :check_key
    python -m venv venv
    call venv\Scripts\activate
    pip install cloakbrowser beautifulsoup4 flask requests python-dotenv
    python -m cloakbrowser install
    exit /b 0
)

if "%1"=="run" (
    call :check_key
    call venv\Scripts\activate
    python server.py
    exit /b 0
)

echo Usage:
echo   run.bat setup    - Install dependencies and setup environment
echo   run.bat run      - Start the Flask API server
echo.
echo API Call Examples:
echo   GET:
echo     curl "http://localhost:5000/api/fastag?vehicle=GJ05RU6417"
echo   POST:
echo     curl -X POST http://localhost:5000/api/fastag -H "Content-Type: application/json" -d "{\"vehicle_number\": \"GJ05RU6417\"}"
exit /b 0

:check_key
set KEY=
set ASK=
if exist .env (
    for /f "usebackq tokens=1,2 delims==" %%i in (".env") do (
        if "%%i"=="TWOCAPTCHA_API_KEY" set KEY=%%j
    )
)

if "%KEY%"=="" set ASK=1
if "%KEY%"=="YOUR_2CAPTCHA_API_KEY_HERE" set ASK=1

if "%ASK%"=="1" (
    set /p USER_KEY="Enter your 2Captcha API Key: "
    if "!USER_KEY!"=="" (
        echo Error: TWOCAPTCHA_API_KEY is required.
        exit /b 1
    )
    if not exist .env (
        echo TWOCAPTCHA_API_KEY=!USER_KEY!>.env
        echo API_PORT=5000>>.env
        echo API_HOST=0.0.0.0>>.env
        echo HEADLESS=true>>.env
    ) else (
        findstr /v "TWOCAPTCHA_API_KEY" .env > .env.tmp
        move /y .env.tmp .env >nul
        echo TWOCAPTCHA_API_KEY=!USER_KEY!>>.env
        findstr "API_PORT" .env >nul || echo API_PORT=5000>>.env
        findstr "API_HOST" .env >nul || echo API_HOST=0.0.0.0>>.env
        findstr "HEADLESS" .env >nul || echo HEADLESS=true>>.env
    )
    echo API key saved to .env
)
exit /b 0
