import os
import requests
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

JAMENDO_CLIENT_ID = os.environ['JAMENDO_CLIENT_ID']
TELEGRAM_TOKEN    = os.environ['TELEGRAM_BOT_TOKEN']

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет! Пришли тему (например, «lofi beats»), и я подберу тебе музыку с прямыми ссылками на MP3."
    )

def search_music(query: str) -> str:
    url = "https://api.jamendo.com/v3.0/tracks/"
    params = {
        "client_id":   JAMENDO_CLIENT_ID,
        "format":      "json",
        "limit":       5,
        "namesearch":  query,
        "audioformat": "mp31"
    }
    resp = requests.get(url, params=params).json()
    tracks = resp.get("results", [])
    if not tracks:
        return "Ничего не найдено."
    out = []
    for i, t in enumerate(tracks, start=1):
        artist = t["artist_name"]
        title  = t["name"]
        link   = t["audio"]  # прямая ссылка на MP3
        out.append(f"{i}) {artist} — «{title}»\n🔗 {link}")
    return "\n\n".join(out)

async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.message.text.strip()
    await update.message.chat.send_action(action="typing")
    await update.message.reply_text(search_music(query))

if __name__ == '__main__':
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_message))
    app.run_polling()
