import asyncio
import logging
import urllib.request
import json
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters


BOT_TOKEN = "8648703098:AAEO8iypcNfX8RHehtGMgru1vduqzY4PXxQ"
logging.basicConfig(format="%(asctime)s | %(levelname)s | %(message)s", level=logging.INFO)
logger = logging.getLogger(__name__)

SCHEDULE = [
    {"match": "India vs England", "date": "28 Apr 2026", "time": "2:30 PM IST", "type": "T20", "venue": "Lord's, London"},
    {"match": "Australia vs New Zealand", "date": "29 Apr 2026", "time": "9:00 AM IST", "type": "ODI", "venue": "MCG, Melbourne"},
    {"match": "Pakistan vs Bangladesh", "date": "30 Apr 2026", "time": "3:00 PM IST", "type": "Test", "venue": "Karachi"},
    {"match": "IPL: MI vs CSK", "date": "27 Apr 2026", "time": "7:30 PM IST", "type": "IPL", "venue": "Wankhede, Mumbai"},
    {"match": "IPL: RCB vs KKR", "date": "28 Apr 2026", "time": "3:30 PM IST", "type": "IPL", "venue": "Chinnaswamy, Bangalore"},
]

TOP_PLAYERS = {
    "virat kohli": {"runs": "27042", "avg": "57.32", "100s": "80", "country": "India", "role": "Batsman"},
    "rohit sharma": {"runs": "18773", "avg": "48.61", "100s": "48", "country": "India", "role": "Batsman"},
    "ms dhoni": {"runs": "17266", "avg": "50.57", "100s": "16", "country": "India", "role": "WK-Batsman"},
    "jasprit bumrah": {"wickets": "300+", "avg": "21.5", "country": "India", "role": "Bowler"},
    "babar azam": {"runs": "14000+", "avg": "52.3", "100s": "30", "country": "Pakistan", "role": "Batsman"},
    "steve smith": {"runs": "15000+", "avg": "60.1", "100s": "43", "country": "Australia", "role": "Batsman"},
}

IPL_STANDINGS = [
    {"team": "Mumbai Indians", "played": 8, "won": 6, "points": 12},
    {"team": "CSK", "played": 8, "won": 5, "points": 10},
    {"team": "RCB", "played": 8, "won": 5, "points": 10},
    {"team": "KKR", "played": 8, "won": 4, "points": 8},
    {"team": "Delhi Capitals", "played": 8, "won": 3, "points": 6},
    {"team": "Rajasthan Royals", "played": 8, "won": 3, "points": 6},
    {"team": "SRH", "played": 8, "won": 2, "points": 4},
    {"team": "Punjab Kings", "played": 8, "won": 2, "points": 4},
]

async def start(update, context):
    text = (
        "🏏 *Welcome to Cricket Live Updates Bot!*\n\n"
        "*Commands:*\n"
        "📅 `/schedule` — Upcoming matches\n"
        "👤 `/player <naam>` — Player stats\n"
        "🏆 `/ipl` — IPL standings\n"
        "📰 `/news` — Latest cricket news\n"
        "❓ `/help` — Madad\n\n"
        "Example: `/player Virat Kohli`"
    )
    await update.message.reply_text(text, parse_mode="Markdown")

async def help_cmd(update, context):
    await start(update, context)

async def schedule(update, context):
    text = "📅 *Upcoming Matches:*\n\n"
    keyboard = []
    for match in SCHEDULE:
        text += (
            f"🏏 *{match['match']}*\n"
            f"📅 {match['date']} | ⏰ {match['time']}\n"
            f"🏟 {match['venue']} | 🎯 {match['type']}\n\n"
        )
        keyboard.append([InlineKeyboardButton(
            f"📺 {match['match']} Highlights",
            url=f"https://www.youtube.com/results?search_query={match['match'].replace(' ', '+')}+highlights"
        )])
    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

async def player(update, context):
    query = " ".join(context.args).lower()
    if not query:
        await update.message.reply_text("👤 Player ka naam likho!\nExample: `/player Virat Kohli`", parse_mode="Markdown")
        return
    stats = TOP_PLAYERS.get(query)
    if not stats:
        players_list = ", ".join([p.title() for p in TOP_PLAYERS.keys()])
        await update.message.reply_text(f"😕 Player nahi mila!\n\nAvailable: {players_list}", parse_mode="Markdown")
        return
    text = f"👤 *{query.title()}*\n\n"
    text += f"🌍 Country: {stats['country']}\n"
    text += f"🎯 Role: {stats['role']}\n"
    if 'runs' in stats:
        text += f"🏏 Runs: {stats['runs']}\n"
        text += f"📊 Average: {stats['avg']}\n"
    if '100s' in stats:
        text += f"💯 Centuries: {stats['100s']}\n"
    if 'wickets' in stats:
        text += f"🎳 Wickets: {stats['wickets']}\n"
        text += f"📊 Average: {stats['avg']}\n"
    keyboard = [[InlineKeyboardButton(
        f"🔍 {query.title()} Videos",
        url=f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}+cricket"
    )]]
    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

async def ipl(update, context):
    text = "🏆 *IPL 2026 Standings:*\n\n"
    for i, team in enumerate(IPL_STANDINGS, 1):
        emoji = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
        text += f"{emoji} *{team['team']}* — {team['points']} pts ({team['won']}/{team['played']})\n"
    keyboard = [[InlineKeyboardButton("📺 IPL 2026 Highlights", url="https://www.youtube.com/results?search_query=IPL+2026+highlights")]]
    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

async def news(update, context):
    text = "📰 *Latest Cricket News:*\n\n"
    news_items = [
        {"title": "Virat Kohli ne IPL mein 100th six maara!", "url": "https://www.espncricinfo.com"},
        {"title": "India vs England T20 series ka schedule announce!", "url": "https://www.bcci.tv"},
        {"title": "Rohit Sharma ne T20 se retirement ki baat ki", "url": "https://www.cricbuzz.com"},
        {"title": "IPL 2026: MI top pe, CSK doosre number pe", "url": "https://www.iplt20.com"},
        {"title": "Jasprit Bumrah world ka number 1 bowler bana!", "url": "https://www.icc-cricket.com"},
    ]
    keyboard = []
    for i, item in enumerate(news_items, 1):
        text += f"{i}. {item['title']}\n\n"
        keyboard.append([InlineKeyboardButton(f"📖 Read More", url=item['url'])])
    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

async def plain_message(update, context):
    context.args = update.message.text.strip().split()
    await player(update, context)

app = ApplicationBuilder().token(BOT_TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("help", help_cmd))
app.add_handler(CommandHandler("schedule", schedule))
app.add_handler(CommandHandler("player", player))
app.add_handler(CommandHandler("ipl", ipl))
app.add_handler(CommandHandler("news", news))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, plain_message))

print("🏏 Cricket Bot chal raha hai...")
app.run_polling()