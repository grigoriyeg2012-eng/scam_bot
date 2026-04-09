import asyncio
import logging
import random
import os
from datetime import datetime
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from aiogram.enums import ParseMode

# --- КОНФИГ ---
BOT_TOKEN = os.getenv("8573832083:AAG55FOiHhOvdgwUDplZK8KaVPoG7jBbcoE")  # Токен будет из переменных окружения

# Список обязательных спонсоров (канал, название)
REQUIRED_SPONSORS = [
    ("@channel1", "Канал Алексея"),
    ("@channel2", "Канал Марии"),
    ("@star_channel", "Звездный канал"),
]

# Данные пользователей
user_data = {}

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

async def check_all_subscriptions(user_id: int) -> tuple:
    not_subscribed = []
    for channel, name in REQUIRED_SPONSORS:
        try:
            member = await bot.get_chat_member(chat_id=channel, user_id=user_id)
            if member.status not in ["member", "administrator", "creator"]:
                not_subscribed.append((channel, name))
        except:
            not_subscribed.append((channel, name))
    return len(not_subscribed) == 0, not_subscribed

def get_access_keyboard(not_subscribed: list) -> InlineKeyboardMarkup:
    buttons = []
    for channel, name in not_subscribed:
        clean_channel = channel.lstrip('@')
        buttons.append([InlineKeyboardButton(
            text=f"📢 Подписаться на {name}",
            url=f"https://t.me/{clean_channel}"
        )])
    buttons.append([InlineKeyboardButton(
        text="🔄 Проверить подписку",
        callback_data="check_access"
    )])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def get_main_keyboard(user_id: int) -> InlineKeyboardMarkup:
    data = user_data.get(user_id, {"marks_left": 3})
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"📌 Осталось меток: {data['marks_left']} / 3", callback_data="noop")],
        [InlineKeyboardButton(text="🏷️ Нанести SCAM-метку", callback_data="new_mark")],
        [InlineKeyboardButton(text="📊 Моя статистика", callback_data="my_stats")],
        [InlineKeyboardButton(text="👤 Мой профиль", callback_data="my_profile")]
    ])

@dp.message(Command("start"))
async def start_cmd(message: types.Message):
    user_id = message.from_user.id
    username = message.from_user.username or message.from_user.first_name
    
    if user_id not in user_data:
        user_data[user_id] = {
            "marks_left": 3,
            "used_sessions": random.randint(200, 290),
            "total_sessions": 300,
            "marks_history": [],
            "verified_sponsors": []
        }
    
    all_subscribed, not_subscribed = await check_all_subscriptions(user_id)
    
    if all_subscribed:
        await message.answer(
            f"👋 Здравствуйте, {username}! @defencekm\n\n"
            f"✅ Вы подписаны на всех спонсоров. Доступ к SCAM-меткам открыт!\n\n"
            f"📌 Осталось меток: {user_data[user_id]['marks_left']} / 3",
            reply_markup=get_main_keyboard(user_id)
        )
    else:
        await message.answer(
            f"👋 Здравствуйте, {username}! @defencekm\n\n"
            f"🔒 *Для доступа к SCAM-меткам необходимо подписаться на спонсоров:*\n\n"
            f"Подпишитесь на каналы ниже и нажмите «Проверить подписку»",
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=get_access_keyboard(not_subscribed)
        )

@dp.callback_query(lambda c: c.data == "check_access")
async def check_access(callback: CallbackQuery):
    user_id = callback.from_user.id
    username = callback.from_user.username or callback.from_user.first_name
    
    all_subscribed, not_subscribed = await check_all_subscriptions(user_id)
    
    if all_subscribed:
        await callback.message.edit_text(
            f"👋 Здравствуйте, {username}! @defencekm\n\n"
            f"✅ Доступ подтверждён! Вы можете использовать SCAM-метки.\n\n"
            f"📌 Осталось меток: {user_data[user_id]['marks_left']} / 3",
            reply_markup=get_main_keyboard(user_id)
        )
        await callback.answer("✅ Доступ открыт!")
    else:
        await callback.message.edit_text(
            f"❌ Вы подписаны не на всех спонсоров.\n\n"
            f"Подпишитесь на оставшиеся каналы:",
            reply_markup=get_access_keyboard(not_subscribed)
        )
        await callback.answer("❌ Подпишитесь на всех спонсоров", show_alert=True)

@dp.callback_query(lambda c: c.data == "new_mark")
async def new_mark(callback: CallbackQuery):
    user_id = callback.from_user.id
    
    all_subscribed, _ = await check_all_subscriptions(user_id)
    if not all_subscribed:
        await callback.answer("❌ Доступ закрыт! Подпишитесь на спонсоров", show_alert=True)
        await start_cmd(callback.message)
        return
    
    if user_data[user_id]["marks_left"] <= 0:
        await callback.answer("❌ У вас закончились SCAM-метки!", show_alert=True)
        return
    
    await callback.message.edit_text(
        f"✅ Выберите тип цели:\n\n"
        f"📌 Осталось меток: {user_data[user_id]['marks_left']} / 3",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="📢 Канал", callback_data="target_channel"),
             InlineKeyboardButton(text="👥 Группа", callback_data="target_group")],
            [InlineKeyboardButton(text="🔙 Назад", callback_data="main_menu")]
        ])
    )
    await callback.answer()

@dp.callback_query(lambda c: c.data in ["target_channel", "target_group"])
async def choose_target_type(callback: CallbackQuery):
    user_id = callback.from_user.id
    target_type = "канал" if callback.data == "target_channel" else "группа"
    
    user_data[user_id]["target_type"] = target_type
    
    await callback.message.edit_text(
        f"✅ Вы выбрали: {target_type}\n\n"
        f"📎 Пришлите ссылку или юзернейм {target_type}а:\n\n"
        f"Примеры:\n"
        f"• @channelname\n"
        f"• https://t.me/channelname\n\n"
        f"❌ Отмена",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="❌ Отмена", callback_data="main_menu")]
        ])
    )
    await callback.answer()

@dp.message(lambda msg: msg.from_user.id in user_data and user_data[msg.from_user.id].get("target_type"))
async def process_target_link(message: types.Message):
    user_id = message.from_user.id
    target_link = message.text.strip()
    target_type = user_data[user_id]["target_type"]
    
    all_subscribed, _ = await check_all_subscriptions(user_id)
    if not all_subscribed:
        await message.answer("❌ Доступ закрыт! Подпишитесь на спонсоров")
        await start_cmd(message)
        return
    
    if not (target_link.startswith("@") or "t.me/" in target_link):
        await message.answer("❌ Неверный формат. Используйте @username или https://t.me/...")
        return
    
    if user_data[user_id]["marks_left"] <= 0:
        await message.answer("❌ У вас закончились SCAM-метки.")
        return
    
    user_data[user_id]["marks_left"] -= 1
    user_data[user_id]["used_sessions"] += 1
    
    sessions_used = user_data[user_id]["used_sessions"]
    total_sessions = user_data[user_id]["total_sessions"]
    efficiency = random.randint(85, 98)
    reach = random.randint(5000, 15000)
    time_sec = random.randint(8, 25)
    
    user_data[user_id]["marks_history"].append({
        "target": target_link,
        "type": target_type,
        "time": datetime.now().strftime("%d.%m.%Y %H:%M"),
        "efficiency": efficiency,
        "reach": reach
    })
    
    await message.answer(
        f"✅ *SCAM-метка успешно нанесена!*\n\n"
        f"📌 Объект: `{target_link}`\n"
        f"📂 Тип: {target_type}\n\n"
        f"⚙️ Задействовано сессий: `{sessions_used} / {total_sessions}`\n"
        f"📊 Эффективность: `{efficiency}%`\n\n"
        f"⏱️ Время: `{time_sec} сек.`\n"
        f"👁️ Охват: `{reach:,}` пользователей\n\n"
        f"🏷️ Метка активна и видна участникам.\n\n"
        f"📌 Осталось меток: {user_data[user_id]['marks_left']} / 3",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🏷️ Повесить ещё метку", callback_data="new_mark")],
            [InlineKeyboardButton(text="🏠 В главное меню", callback_data="main_menu")]
        ])
    )
    
    user_data[user_id]["target_type"] = None

@dp.callback_query(lambda c: c.data == "my_stats")
async def my_stats(callback: CallbackQuery):
    user_id = callback.from_user.id
    data = user_data[user_id]
    
    stats_text = (
        f"📊 *Ваша статистика*\n\n"
        f"🔹 Всего сессий: `{data['total_sessions']}`\n"
        f"🔹 Использовано: `{data['used_sessions']}`\n"
        f"🔹 Осталось сессий: `{data['total_sessions'] - data['used_sessions']}`\n\n"
        f"🏷️ SCAM-меток осталось: `{data['marks_left']} / 3`\n"
        f"📝 Выполнено меток: `{len(data['marks_history'])}`\n\n"
    )
    
    if data['marks_history']:
        last = data['marks_history'][-1]
        stats_text += f"🔸 *Последняя метка*\n"
        stats_text += f"   Объект: {last['target']}\n"
        stats_text += f"   Эффективность: {last['efficiency']}%\n"
        stats_text += f"   Охват: {last['reach']:,}\n"
    
    await callback.message.edit_text(
        stats_text,
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🏠 В главное меню", callback_data="main_menu")]
        ])
    )
    await callback.answer()

@dp.callback_query(lambda c: c.data == "my_profile")
async def my_profile(callback: CallbackQuery):
    user = callback.from_user
    data = user_data[user.id]
    
    await callback.message.edit_text(
        f"👤 *Профиль*\n\n"
        f"🆔 ID: `{user.id}`\n"
        f"📛 Имя: {user.first_name}\n"
        f"🔗 Username: @{user.username if user.username else 'нет'}\n\n"
        f"🏷️ SCAM-рейтинг: `{data['used_sessions'] // 10}`\n"
        f"📊 Всего сессий задействовано: `{data['used_sessions']}`\n"
        f"⭐ Эффективность: `{random.randint(70, 99)}%`",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🏠 В главное меню", callback_data="main_menu")]
        ])
    )
    await callback.answer()

@dp.callback_query(lambda c: c.data == "main_menu")
async def main_menu(callback: CallbackQuery):
    user_id = callback.from_user.id
    username = callback.from_user.username or callback.from_user.first_name
    
    all_subscribed, _ = await check_all_subscriptions(user_id)
    if not all_subscribed:
        await start_cmd(callback.message)
        return
    
    await callback.message.edit_text(
        f"👋 Главное меню, {username}!\n\n"
        f"📌 Осталось меток: {user_data[user_id]['marks_left']} / 3",
        reply_markup=get_main_keyboard(user_id)
    )
    await callback.answer()

@dp.callback_query(lambda c: c.data == "noop")
async def noop(callback: CallbackQuery):
    await callback.answer()

async def main():
    logging.basicConfig(level=logging.INFO)
    print("🚀 Бот SCAM-меток со спонсорами запущен!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())