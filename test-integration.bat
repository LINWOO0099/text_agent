@echo off
REM Text Agent - Windows Integration Test Script
REM Run comprehensive tests against the API

setlocal enabledelayedexpansion

set BASE_URL=%BASE_URL:-http://localhost:5000%
set PASSED=0
set FAILED=0

echo ======================================
echo Text Agent Integration Tests
echo ======================================
echo Target: %BASE_URL%
echo.

REM Check if server is running
echo Checking server availability...
curl -s "%BASE_URL%/health" >nul 2>&1
if errorlevel 1 (
    echo Server not available at %BASE_URL%
    echo Start the server with: python server_agent.py
    exit /b 1
)
echo Server is running!
echo.

echo Running API tests...
echo.

REM Test function for Windows
:run_test
setlocal
set name=%1
set method=%2
set endpoint=%3
set expected=%4
set data=%5

set /p "Testing %name%... "

if "%method%"=="GET" (
    curl -s -o response.json -w "%%{http_code}" "%BASE_URL%%endpoint%" > httpcode.txt
) else if "%method%"=="POST" (
    curl -s -o response.json -w "%%{http_code}" -X POST "%BASE_URL%%endpoint%" -H "Content-Type: application/json" -d "%data%" > httpcode.txt
)

set /p http_code=<httpcode.txt

if "!http_code!"=="%expected%" (
    echo [PASS]
    set /a PASSED+=1
) else (
    echo [FAIL] Expected %expected%, got !http_code!
    set /a FAILED+=1
)

del /q response.json httpcode.txt 2>nul
endlocal
goto :eof

REM Run tests
call :run_test "Health Check" "GET" "/health" "200"
call :run_test "Index Page" "GET" "/" "200"
call :run_test "Help Endpoint" "GET" "/api/help" "200"
call :run_test "Time Command" "POST" "/api/command" "200" "{\"command\": \"what time is it\"}"
call :run_test "Date Command" "POST" "/api/command" "200" "{\"command\": \"what is the date\"}"
call :run_test "Hello Command" "POST" "/api/command" "200" "{\"command\": \"hello\"}"

echo.
echo ======================================
echo Test Results
echo ======================================
echo Passed: %PASSED%
echo Failed: %FAILED%
echo.

if %FAILED%==0 (
    echo All tests passed!
    exit /b 0
) else (
    echo Some tests failed!
    exit /b 1
)
