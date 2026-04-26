import asyncio
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
from imdb import Cinemagoer

BOT_TOKEN = "8713232551:AAGNvYPiqPfhenpqjNxMBb2g18qnJBEKqmQ"

logging.basicConfig(format="%(asctime)s | %(levelname)s | %(message)s", level=logging.INFO)
logger = logging.getLogger(__name__)

ia = Cinemagoer()

OTT_UPDATES = [
    {"title": "Daredevil: Born Again", "platform": "Disney+", "type": "Series", "rating": "8.5"},
    {"title": "Avengers: Doomsday", "platform": "Marvel/Disney+", "type": "Movie", "rating": "TBA"},
    {"title": "Mirzapur Season 3", "platform": "Amazon Prime", "type": "Series", "rating": "8.9"},
    {"title": "Panchayat Season 4", "platform": "Amazon Prime", "type": "Series", "rating": "9.0"},
    {"title": "IC 814", "platform": "Netflix", "type": "Series", "rating": "8.2"},
]

SUGGESTIONS = {
    "action": ["The Dark Knight", "RRR", "KGF Chapter 2", "John Wick", "War"],
    "comedy": ["Hera Pheri", "3 Idiots", "Dhamaal", "Munna Bhai MBBS", "PK"],
    "romance": ["Dilwale Dulhania Le Jayenge", "Ae Dil Hai Mushkil", "Jab We Met", "Kal Ho Na Ho"],
    "thriller": ["Andhadhun", "Drishyam", "Kahaani", "Talaash", "Badla"],
    "horror": ["Stree", "Bhool Bhulaiyaa", "Tumbbad", "Roohi", "Pari"],
    "drama": ["Mughal-E-Azam", "Gangs of Wasseypur", "Gully Boy", "Article 15"],
    "sci-fi": ["Ra.One", "Koi Mil Gaya", "2.0", "Love Story 2050"],
}

async def start(update, context):
    text = (
        "🎬 *Welcome to Movie Bot!*\n\n"
        "Main teri movie queries solve karta hoon!\n\n"
        "*Commands:*\n"
        "🔍 `/review <movie name>` — IMDB rating + details\n"
        "🎯 `/suggest <genre>` — genre ke hisaab se movies\n"
        "📺 `/ott` — latest OTT updates\n"
        "❓ `/help` — madad\n\n"
        "*Genres:* action, comedy, romance, thriller, horror, drama, sci-fi\n\n"
        "Example: `/review RRR` ya `/suggest action`"
    )
    await update.message.reply_text(text, parse_mode="Markdown")

async def help_cmd(update, context):
    await start(update, context)

async def review(update, context):
    query = " ".join(context.args)
    if not query:
        await update.message.reply_text("🎬 Movie ka naam likho!\nExample: `/review RRR`", parse_mode="Markdown")
        return

    msg = await update.message.reply_text(f"🔍 Dhundh raha hoon: *{query}*...", parse_mode="Markdown")

    def fetch_movie():
        results = ia.search_movie(query)
        if not results:
            return None
        movie = ia.get_movie(results[0].movieID)
        return movie

    try:
        movie = await asyncio.get_event_loop().run_in_executor(None, fetch_movie)

        if not movie:
            await msg.edit_text("😕 Movie nahi mili. Sahi naam likho!")
            return

        title = movie.get("title", "Unknown")
        year = movie.get("year", "N/A")
        rating = movie.get("rating", "N/A")
        votes = movie.get("votes", 0)
        genres = ", ".join(movie.get("genres", [])[:3]) or "N/A"
        plot = movie.get("plot outline", "") or (movie.get("plot", [""])[0] if movie.get("plot") else "")
        plot = plot[:200] + "..." if len(plot) > 200 else plot
        directors = ", ".join([d["name"] for d in movie.get("directors", [])[:2]]) or "N/A"
        cast = ", ".join([a["name"] for a in movie.get("cast", [])[:3]]) or "N/A"
        movie_id = movie.movieID

        text = (
            f"🎬 *{title}* ({year})\n\n"
            f"⭐ *IMDB Rating:* {rating}/10\n"
            f"🗳 *Votes:* {votes:,}\n"
            f"🎭 *Genre:* {genres}\n"
            f"🎥 *Director:* {directors}\n"
            f"👥 *Cast:* {cast}\n\n"
            f"📖 *Story:* {plot}"
        )

        keyboard = [[
            InlineKeyboardButton("🎬 IMDB Page", url=f"https://www.imdb.com/title/tt{movie_id}/"),
            InlineKeyboardButton("▶️ Trailer", url=f"https://www.youtube.com/results?search_query={title.replace(' ', '+')}+trailer"),
        ]]

        await msg.edit_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

    except Exception as e:
        logger.error(f"Review error: {e}")
        await msg.edit_text("😕 Kuch error aaya. Dobara try karo!")

async def suggest(update, context):
    genre = " ".join(context.args).lower()
    if not genre:
        genres_list = ", ".join(SUGGESTIONS.keys())
        await update.message.reply_text(
            f"🎯 Genre batao!\nExample: `/suggest action`\n\nAvailable: {genres_list}",
            parse_mode="Markdown"
        )
        return

    movies = SUGGESTIONS.get(genre)
    if not movies:
        genres_list = ", ".join(SUGGESTIONS.keys())
        await update.message.reply_text(
            f"😕 '{genre}' genre nahi mila!\n\nAvailable genres: {genres_list}",
            parse_mode="Markdown"
        )
        return

    text = f"🎯 *{genre.upper()}* movies:\n\n"
    keyboard = []
    for i, movie in enumerate(movies, 1):
        text += f"{i}. {movie}\n"
        keyboard.append([InlineKeyboardButton(
            f"🔍 {movie}",
            url=f"https://www.youtube.com/results?search_query={movie.replace(' ', '+')}+trailer"
        )])

    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

async def ott(update, context):
    text = "📺 *Latest OTT Updates:*\n\n"
    keyboard = []
    for show in OTT_UPDATES:
        text += (
            f"🎬 *{show['title']}*\n"
            f"📱 {show['platform']} | 📁 {show['type']} | ⭐ {show['rating']}\n\n"
        )
        keyboard.append([InlineKeyboardButton(
            f"▶️ {show['title']} Trailer",
            url=f"https://www.youtube.com/results?search_query={show['title'].replace(' ', '+')}+trailer"
        )])

    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

async def plain_message(update, context):
    text = update.message.text.strip()
    context.args = text.split()
    await review(update, context)

app = ApplicationBuilder().token(BOT_TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("help", help_cmd))
app.add_handler(CommandHandler("review", review))
app.add_handler(CommandHandler("suggest", suggest))
app.add_handler(CommandHandler("ott", ott))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, plain_message))

print("🎬 Movies Bot chal raha hai...")
app.run_polling()