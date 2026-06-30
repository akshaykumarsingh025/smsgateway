@echo off
setlocal enabledelayedexpansion

set "URL=http://192.168.1.12:8080"
set "USER=sms"
set "PASS=12345678"
set "PHONES="
set "MESSAGE="

:parse
if "%~1"=="" goto :exec
if /i "%~1"=="--url" set "URL=%~2" & shift & shift & goto :parse
if /i "%~1"=="-u" set "USER=%~2" & shift & shift & goto :parse
if /i "%~1"=="-p" set "PASS=%~2" & shift & shift & goto :parse
if /i "%~1"=="--phones" set "PHONES=%~2" & shift & shift & goto :parse
if /i "%~1"=="--help" goto :help
if /i "%~1"=="help" goto :help
if /i "%~1"=="/?" goto :help
if not defined MESSAGE set "MESSAGE=%~1" & shift & goto :parse

:exec
if not defined URL set /p "URL=Device URL (e.g. http://192.168.1.100:8080): "
if not defined USER set /p "USER=Username: "
if not defined PASS set /p "PASS=Password: "
if not defined PHONES set /p "PHONES=Phone numbers (comma-separated, e.g. +1234567890,+0987654321): "
if not defined MESSAGE set /p "MESSAGE=SMS text: "

set "JSON_FILE=%TEMP%\smsgateway.json"

(
  echo {"textMessage":{"text":"%MESSAGE%"},"phoneNumbers":["%PHONES:,=","%"]}
) > "%JSON_FILE%"

echo.
echo [*] Sending SMS via %URL%/message ...
echo.

curl -X POST -u "%USER%:%PASS%" ^
  -H "Content-Type: application/json" ^
  -d "@%JSON_FILE%" ^
  "%URL%/message"

echo.
del "%JSON_FILE%" 2>nul
echo.
pause
goto :eof

:help
echo SMS Gateway for Android - CLI Sender
echo.
echo Usage:
echo   smsgateway ^<message^> --phones ^<phones^>
echo.
echo Arguments:
echo   ^<message^>          SMS text to send
echo   --url ^<url^>        Device URL (default: %URL%)
echo   -u ^<user^>          Username (default: %USER%)
echo   -p ^<pass^>          Password (default: %PASS%)
echo   --phones ^<phones^>  Comma-separated phone numbers
echo.
echo Examples:
echo   smsgateway "Hello world" --phones +1234567890
echo   smsgateway "Alert!" --phones +111,+222
echo.
goto :eof
