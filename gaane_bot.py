import asyncio
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
import yt_dlp

BOT_TOKEN = "8713232551:AAGNvYPiqPfhenpqjNxMBb2g18qnJBEKqmQ"

logging.basicConfig(format="%(asctime)s | %(levelname)s | %(message)s", level=logging.INFO)
logger = logging.getLogger(__name__)

def youtube_search(query, max_results=5):
    ydl_opts = {"quiet": True, "no_warnings": True, "extract_flat": True, "default_search": "ytsearch", "noplaylist": True}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        try:
            info = ydl.extract_info(f"ytsearch{max_results}:{query}", download=False)
            results = []
            for entry in info.get("entries", []):
                if entry:
                    mins, secs = divmod(int(entry.get("duration", 0) or 0), 60)
                    views = int(entry.get("view_count", 0) or 0)
                    results.append({
                        "title": entry.get("title", "Unknown"),
                        "url": f"https://youtube.com/watch?v={entry.get('id', '')}",
                        "duration": f"{mins}:{secs:02d}",
                        "channel": entry.get("channel", "Unknown"),
                        "views": views
                    })
            return results
        except Exception as e:
            logger.error(f"Search error: {e}")
            return []

def format_views(n):
    n = int(n)
    if n >= 1_000_000: return f"{n//1_000_000}M"
    if n >= 1_000: return f"{n//1_000}K"
    return str(n)

def get_music_links(query):
    q = query.replace(" ", "+")
    return {
        "jiosaavn": f"https://www.jiosaavn.com/search/{q}",
        "gaana": f"https://gaana.com/search/{q}",
        "youtube_music": f"https://music.youtube.com/search?q={q}",
    }

async def start(update, context):
    await update.message.reply_text("🎵 Namaste! Main hoon gaane bot!\n\nGaana dhundne ke liye likho:\n/gaana Arijit Singh kesariya\n\nYa seedha gaane ka naam likho!")

async def gaana_search(update, context):
    query = " ".join(context.args) if context.args else ""
    if not query:
        await update.message.reply_text("🎵 Gaane ka naam likho!\nExample: /gaana Tum Hi Ho")
        return
    msg = await update.message.reply_text(f"🔍 Dhundh raha hoon: {query}...")
    results = await asyncio.get_event_loop().run_in_executor(None, youtube_search, query, 5)
    if not results:
        await msg.edit_text("😕 Koi gaana nahi mila. Alag naam try karo.")
        return
    links = get_music_links(query)
    keyboard = []
    text = f"🎵 {query} ke results:\n\n"
    for i, song in enumerate(results, 1):
        text += f"{i}. {song['title']}\n⏱ {song['duration']} • 👁 {format_views(song['views'])} • 🎤 {song['channel']}\n\n"
        keyboard.append([InlineKeyboardButton(f"▶️ {i}. {song['title'][:40]}", url=song["url"])])
    keyboard.append([
        InlineKeyboardButton("🎵 JioSaavn", url=links["jiosaavn"]),
        InlineKeyboardButton("🎶 Gaana", url=links["gaana"]),
    ])
    keyboard.append([InlineKeyboardButton("🎼 YouTube Music", url=links["youtube_music"])])
    await msg.edit_text(text, reply_markup=InlineKeyboardMarkup(keyboard))

async def plain_message(update, context):
    context.args = update.message.text.strip().split()
    await gaana_search(update, context)

async def top_gaane(update, context):
    keyboard = [
        [InlineKeyboardButton("🎬 Bollywood Hits 2024", url="https://youtube.com/results?search_query=bollywood+hits+2024")],
        [InlineKeyboardButton("🎤 Arijit Singh Best", url="https://youtube.com/results?search_query=arijit+singh+best+songs")],
        [InlineKeyboardButton("🔥 Trending India", url="https://youtube.com/results?search_query=trending+songs+india+2024")],
    ]
    await update.message.reply_text("🎵 Top Categories:", reply_markup=InlineKeyboardMarkup(keyboard))

app = ApplicationBuilder().token(BOT_TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("gaana", gaana_search))
app.add_handler(CommandHandler("top", top_gaane))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, plain_message))

print("🎵 Bot chal raha hai...")
app.run_polling()