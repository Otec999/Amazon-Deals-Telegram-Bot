@echo off
title Amazon Deals Telegram Bot
chcp 65001 >nul

echo =============================================
echo   🛒 Amazon Deals Telegram Bot
echo   Avvio in corso...
echo =============================================
echo.

:: Controlla se config.py esiste
if not exist "config.py" (
    echo [ATTENZIONE] config.py non trovato!
    echo.
    echo Copio config.example.py come config.py...
    copy config.example.py config.py
    echo.
    echo ⚠️  Ora modifica config.py con le tue impostazioni!
    echo    - Inserisci il BOT_TOKEN
    echo    - Configura i CHANNEL_IDS
    echo    - Imposta il tuo AMAZON_ASSOCIATE_TAG (opzionale)
    echo.
    pause
    exit /b 1
)

:: Installa dipendenze se necessario
echo [INFO] Verifico dipendenze...
python -c "import telegram" 2>nul
if %errorlevel% neq 0 (
    echo [INFO] Installo dipendenze...
    pip install -r requirements.txt
)

:: Crea directory necessarie
if not exist "data" mkdir data
if not exist "logs" mkdir logs

:: Avvia bot
echo.
echo [INFO] Avvio bot...
python bot.py

pause
