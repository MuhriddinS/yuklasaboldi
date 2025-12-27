import os
import asyncio
from aiogram import Bot, Dispatcher, executor, types
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
import yt_dlp

# 🔑 BOT TOKEN
BOT_TOKEN = "8393907484:AAFQdQLVCvo6e3lEGhA66OVfmPVgVkQHbKk"

# 📢 MAJBURIY OBUNA KANALI
CHANNEL_USERNAME = "@saydaliyev4M"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(bot)

# 🔘 OBUNA KNOPKASI
def subscribe_keyboard():
    kb = InlineKeyboardMarkup(row_width=1)
    kb.add(
        InlineKeyboardButton(
            text="📢 Kanalga obuna bo‘lish",
            url=f"https://t.me/{CHANNEL_USERNAME[1:]}"
        ),
        InlineKeyboardButton(
            text="✅ Tekshirish",
            callback_data="check_sub"
        )
    )
    return kb

# 🔍 OBUNA TEKSHIRISH
async def is_subscribed(user_id: int):
    try:
        member = await bot.get_chat_member(CHANNEL_USERNAME, user_id)
        return member.status in ("member", "administrator", "creator")
    except:
        return False

@dp.message_handler(commands=['start'])
async def start(message: types.Message):
    if not await is_subscribed(message.from_user.id):
        await message.answer(
            "❗ Botdan foydalanish uchun kanalga obuna bo‘ling",
            reply_markup=subscribe_keyboard()
        )
        return

    await message.answer("📥 Instagram video linkini yuboring")

# 🔁 TEKSHIRISH KNOPKASI
@dp.callback_query_handler(lambda c: c.data == "check_sub")
async def check_subscribe(call: types.CallbackQuery):
    if await is_subscribed(call.from_user.id):
        await call.message.edit_text("✅ Obuna tasdiqlandi!\nInstagram link yuboring")
    else:
        await call.answer("❌ Hali obuna bo‘lmagansiz", show_alert=True)

# 🔽 INSTAGRAM VIDEO YUKLASH
def download_instagram(url):
    ydl_opts = {
        'outtmpl': '%(id)s.%(ext)s',
        'format': 'best[ext=mp4]/best',
        'quiet': True,
        'noplaylist': True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url)
        return ydl.prepare_filename(info)

@dp.message_handler()
async def downloader(message: types.Message):
    # 🔒 HAR SAFAR OBUNA TEKSHIRILADI
    if not await is_subscribed(message.from_user.id):
        await message.answer(
            "❗ Avval kanalga obuna bo‘ling",
            reply_markup=subscribe_keyboard()
        )
        return

    url = message.text.strip()

    if "instagram.com" not in url:
        await message.answer("❌ Faqat Instagram link yuboring")
        return

    await message.answer("⏳ Video yuklanmoqda...")

    loop = asyncio.get_event_loop()
    try:
        filename = await loop.run_in_executor(None, download_instagram, url)

        with open(filename, 'rb') as video:
            await message.answer_video(video, caption="✅ Tayyor!")

        os.remove(filename)

    except:
        await message.answer("⚠️ Video yuklab bo‘lmadi")

if __name__ == "__main__":
    executor.start_polling(dp)
