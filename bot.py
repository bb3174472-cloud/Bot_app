import os
import threading
from flask import Flask
import requests
import urllib.parse
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# 🟢 سيرفر وهمي لإبقاء Render سعيداً
app = Flask('')
@app.route('/')
def home(): return "Bot is alive!"

def run_flask():
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

def keep_alive():
    t = threading.Thread(target=run_flask)
    t.start()

# 🟢 إعدادات البوت
TOKEN = "9165225556:AAERZaP5oFIbnYxf1_mDtZkqysNlewcHP-Q"  # ⚠️ ضع التوكن هنا
WEB_APP_URL = "https://bb3174472-cloud.github.io/Bot_app"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("أرسل لي صورة أو فيديو، وسأعيده لك كرابط يفتح الكاميرا فوراً.")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.photo:
        msg = await update.message.reply_text("⏳ جاري تجهيز الصورة...")
        photo_file = await update.message.photo[-1].get_file()
        file_path = "/tmp/temp_photo.jpg" # مسار مؤقت في السيرفر
        await photo_file.download_to_drive(file_path)
        
        try:
            with open(file_path, 'rb') as f:
                response = requests.post('https://catbox.moe/user/api.php', data={'reqtype': 'fileupload'}, files={'fileToUpload': f})
                image_url = response.text.strip()
            
            if os.path.exists(file_path): os.remove(file_path)
            
            encoded_data = urllib.parse.quote(image_url, safe='')
            final_url = f"{WEB_APP_URL}/?type=photo&data={encoded_data}"
            
            await msg.edit_text(f"🖼️ ها هي صورتك:\n\n{final_url}")
            
        except Exception as e:
            await msg.edit_text(f"حدث خطأ: {e}")

    elif update.message.video:
        msg = await update.message.reply_text("⏳ جاري تجهيز الفيديو (قد يستغرق وقتاً)...")
        video_file = await update.message.video.get_file()
        file_path = "/tmp/temp_video.mp4"
        await video_file.download_to_drive(file_path)
        
        try:
            with open(file_path, 'rb') as f:
                response = requests.post('https://catbox.moe/user/api.php', data={'reqtype': 'fileupload'}, files={'fileToUpload': f})
                video_url = response.text.strip()
            
            if os.path.exists(file_path): os.remove(file_path)
            
            encoded_data = urllib.parse.quote(video_url, safe='')
            final_url = f"{WEB_APP_URL}/?type=video&data={encoded_data}"
            
            await msg.edit_text(f"🎬 ها هو فيديوك:\n\n{final_url}")
            
        except Exception as e:
            await msg.edit_text(f"حدث خطأ: {e}")

if __name__ == '__main__':
    keep_alive() # تشغيل السيرفر الوهمي
    print("البوت يعمل على السيرفر...")
    app_bot = Application.builder().token(TOKEN).build()
    app_bot.add_handler(CommandHandler("start", start))
    app_bot.add_handler(MessageHandler(filters.PHOTO | filters.VIDEO, handle_message))
    app_bot.run_polling()
