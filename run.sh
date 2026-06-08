#!/bin/bash
# Amazon Deals Telegram Bot - Avvio

echo "============================================="
echo "  🛒 Amazon Deals Telegram Bot"
echo "  Avvio in corso..."
echo "============================================="
echo ""

# Controlla se config.py esiste
if [ ! -f "config.py" ]; then
    echo "[ATTENZIONE] config.py non trovato!"
    echo ""
    echo "Copio config.example.py come config.py..."
    cp config.example.py config.py
    echo ""
    echo "⚠️  Ora modifica config.py con le tue impostazioni!"
    echo "   - Inserisci il BOT_TOKEN"
    echo "   - Configura i CHANNEL_IDS"
    echo "   - Imposta il tuo AMAZON_ASSOCIATE_TAG (opzionale)"
    echo ""
    exit 1
fi

# Verifica dipendenze
echo "[INFO] Verifico dipendenze..."
python3 -c "import telegram" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "[INFO] Installo dipendenze..."
    pip3 install -r requirements.txt
fi

# Crea directory necessarie
mkdir -p data logs

# Avvia bot
echo ""
echo "[INFO] Avvio bot..."
python3 bot.py
