import os
import json
import uuid
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler, ConversationHandler

BOT_TOKEN = os.environ.get('BOT_TOKEN', '8954051802:AAE4BU5Yg_YMFF9NRqR9SN_2hFBRvUTpAFs')
FLASK_URL = os.environ.get('FLASK_URL', 'http://localhost:5000')
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
DATA_FILE = os.path.join(BASE_DIR, 'data', 'birds.json')
AUDIO_FOLDER = os.path.join(BASE_DIR, 'website', 'static', 'audio')
VIDEO_FOLDER = os.path.join(BASE_DIR, 'website', 'static', 'videos')

os.makedirs(AUDIO_FOLDER, exist_ok=True)
os.makedirs(VIDEO_FOLDER, exist_ok=True)

NAME, AUDIO, VIDEO = range(3)

def load_birds():
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)['birds']

def save_birds(birds):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump({'birds': birds}, f, indent=2, ensure_ascii=False)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎵 *Meni Yaxshi Ko'rgan Qo'shig'im* botiga xush kelibsiz!\n\n"
        "Bu bot orqali sevimli qo'shiqlaringizni yuklab, saytda tinglashingiz mumkin.\n\n"
        "Buyruqlar:\n"
        "/add - Yangi qo'shiq qo'shish (audio + klip)\n"
        "/list - Barcha qo'shiqlar ro'yxati\n"
        "/delete - Qo'shiqni o'chirish\n"
        "/site - Saytga o'tish\n"
        "/cancel - Bekor qilish",
        parse_mode='Markdown'
    )

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if 'song_data' in context.user_data:
        del context.user_data['song_data']
    await update.message.reply_text("Bekor qilindi.")
    return ConversationHandler.END

async def add_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text(
            "Iltimos, qo'shiq nomini ham yozing.\n"
            "Misol: /add Sevgilim"
        )
        return ConversationHandler.END

    song_name = ' '.join(context.args)
    context.user_data['song_data'] = {'name': song_name}

    await update.message.reply_text(
        f"🎵 Endi *{song_name}* audio faylini yuboring (MP3, WAV).",
        parse_mode='Markdown'
    )
    return AUDIO

async def handle_audio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    audio = update.message.audio or update.message.voice
    if not audio:
        await update.message.reply_text("Iltimos, audio fayl yuboring (MP3 yoki musiqa).")
        return AUDIO

    file = await audio.get_file()
    ext = '.mp3'
    if audio.file_name and '.' in audio.file_name:
        ext = '.' + audio.file_name.rsplit('.', 1)[1]

    song_id = uuid.uuid4().hex[:8]
    filename = f'song_{song_id}{ext}'
    filepath = os.path.join(AUDIO_FOLDER, filename)
    await file.download_to_drive(filepath)

    context.user_data['song_data']['id'] = song_id
    context.user_data['song_data']['file'] = f'/static/audio/{filename}'

    await update.message.reply_text(
        "🎬 Endi klip videosini yuboring (MP4, ixtiyoriy /skip deb yozing):"
    )
    return VIDEO

async def handle_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = context.user_data['song_data']

    if update.message.text and update.message.text == '/skip':
        data['video'] = ''
    else:
        video = update.message.video
        if not video:
            await update.message.reply_text("Iltimos, video yuboring yoki /skip deb yozing.")
            return VIDEO

        file = await video.get_file()
        filename = f'clip_{data["id"]}.mp4'
        filepath = os.path.join(VIDEO_FOLDER, filename)
        await file.download_to_drive(filepath)
        data['video'] = f'/static/videos/{filename}'

    birds = load_birds()
    song = {
        'id': data['id'],
        'name': data['name'],
        'file': data['file'],
        'video': data.get('video', ''),
        'date': update.message.date.isoformat()
    }
    birds.insert(0, song)
    save_birds(birds)

    del context.user_data['song_data']

    await update.message.reply_text(
        f"✅ *{song['name']}* muvaffaqiyatli qo'shildi!\n\n"
        f"Sayt: {FLASK_URL}",
        parse_mode='Markdown'
    )
    return ConversationHandler.END

async def list_songs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    birds = load_birds()
    if not birds:
        await update.message.reply_text("Hali hech qanday qo'shiq qo'shilmagan.")
        return

    msg = "*🎵 Qo'shiqlar ro'yxati:*\n\n"
    for b in birds:
        has_video = "🎬" if b.get('video') else ""
        msg += f"• *{b['name']}* {has_video}\n"
    await update.message.reply_text(msg, parse_mode='Markdown')

async def delete_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    birds = load_birds()
    if not birds:
        await update.message.reply_text("Hali hech qanday qo'shiq qo'shilmagan.")
        return

    keyboard = []
    for b in birds:
        keyboard.append([InlineKeyboardButton(b['name'], callback_data=f"del_{b['id']}")])
    keyboard.append([InlineKeyboardButton("Bekor qilish", callback_data="del_cancel")])
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text("O'chiriladigan qo'shiqni tanlang:", reply_markup=reply_markup)

async def delete_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "del_cancel":
        await query.edit_message_text("Bekor qilindi.")
        return

    song_id = query.data.replace("del_", "")
    birds = load_birds()
    song = next((b for b in birds if b['id'] == song_id), None)
    if not song:
        await query.edit_message_text("Qo'shiq topilmadi.")
        return

    birds = [b for b in birds if b['id'] != song_id]
    save_birds(birds)

    await query.edit_message_text(f"✅ *{song['name']}* o'chirildi!", parse_mode='Markdown')

async def site(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[InlineKeyboardButton("Saytga o'tish", url=FLASK_URL)]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(f"Qo'shiqlar sayti: {FLASK_URL}", reply_markup=reply_markup)

def main():
    app = Application.builder().token(BOT_TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("add", add_start)],
        states={
            AUDIO: [MessageHandler(filters.AUDIO | filters.VOICE, handle_audio)],
            VIDEO: [MessageHandler(filters.VIDEO, handle_video), MessageHandler(filters.TEXT & ~filters.COMMAND, handle_video)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("list", list_songs))
    app.add_handler(CommandHandler("delete", delete_start))
    app.add_handler(CommandHandler("site", site))
    app.add_handler(conv_handler)
    app.add_handler(CallbackQueryHandler(delete_callback, pattern="^del_"))

    print("Bot ishga tushdi...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
