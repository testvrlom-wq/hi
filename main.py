import asyncio
import os

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.client.default import DefaultBotProperties

TOKEN = os.getenv("BOT_TOKEN")
if not TOKEN:
    raise RuntimeError("Не задана переменная окружения BOT_TOKEN")

bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode="HTML"))
dp = Dispatcher()


@dp.message(Command("start"))
async def cmd_start(message: Message):
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="👤 Моя информация", callback_data="my_info")],
        ]
    )
    await message.answer(
        "Привет! Нажми кнопку ниже, чтобы посмотреть информацию о своём аккаунте.",
        reply_markup=keyboard,
    )


@dp.callback_query(F.data == "my_info")
async def send_my_info(callback: CallbackQuery):
    user = callback.from_user

    # Получаем аватарку (если есть)
    photos = await bot.get_user_profile_photos(user_id=user.id, limit=1)
    avatar_info = "нет"
    if photos.total_count > 0:
        # Берём последний размер последней фотографии
        file_id = photos.photos[0][-1].file_id
        avatar_info = f"есть (file_id: <code>{file_id}</code>)"

    text = (
        f"👤 <b>Информация о вашем аккаунте</b>\n\n"
        f"🆔 <b>ID:</b> <code>{user.id}</code>\n"
        f"📛 <b>Имя:</b> {user.first_name or 'не указано'}\n"
        f"📛 <b>Фамилия:</b> {user.last_name or 'не указана'}\n"
        f"🔗 <b>Username:</b> @{user.username if user.username else 'не указан'}\n"
        f"🌐 <b>Язык:</b> {user.language_code or 'не указан'}\n"
        f"🤖 <b>Бот:</b> {'да' if user.is_bot else 'нет'}\n"
        f"🖼 <b>Аватарка:</b> {avatar_info}\n"
        f"⭐ <b>Premium:</b> {'да' if user.is_premium else 'нет'}\n"
    )

    await callback.message.answer(text)
    await callback.answer()


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())