@echo off
echo Installing insecure APK (allows HTTP webhooks)...
echo.
echo Download from:
echo https://github.com/capcom6/android-sms-gateway/releases/download/v1.66.0/app-insecure.apk
echo.
echo After installing the insecure APK:
echo 1. Open the app
echo 2. Turn Local Server ON
echo 3. Tap Offline to make it Online
echo 4. Note the new credentials
echo.
curl -X POST -u "sms:12345678" -H "Content-Type: application/json" -d "{\"id\":\"joker-bot\",\"url\":\"http://192.168.1.17:9999\",\"event\":\"sms:received\"}" http://192.168.1.12:8080/webhooks
echo.
pause
