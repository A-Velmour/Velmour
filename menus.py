# menus.py
from telebot.types import ReplyKeyboardMarkup

def main_menu():
    kb = ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row("📋 نمایش پرتال‌ها", "⚙️ مدیریت پرتال‌ها")
    kb.row("📣 منوی تگ اعضا", "📢 پیام همگانی")
    kb.row("📊 آمار ربات", "❓ راهنمای پنل")
    return kb

def edit_menu():
    kb = ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row("➕ افزودن پرتال", "✏️ ویرایش پرتال")
    kb.row("🗑 حذف پرتال")
    kb.row("🔙 بازگشت به منوی اصلی")
    return kb

def tag_menu():
    kb = ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row("👥 تگ کردن همه", "👮‍♂️ تگ ادمین‌ها و ارتقایافته‌ها")
    kb.row("🔢 تگ افراد محدود")
    kb.row("🔙 بازگشت به منوی اصلی")
    return kb
