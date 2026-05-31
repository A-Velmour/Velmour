# loader.py
import telebot
import json
import os

TOKEN = "8873178213:AAFrPKZx20yjKXyx9gCfcu4iq6CmGuDzgWs"
bot = telebot.TeleBot(TOKEN)

# مسیر فایل‌های دیتابیس
DATA_DIR = "/storage/emulated/0/Velmour"
PORTALS_FILE = os.path.join(DATA_DIR, "portals.json")
PROMOTED_FILE = os.path.join(DATA_DIR, "promoted.json")
MEMBERS_FILE = os.path.join(DATA_DIR, "members.json")

# متغیرهای اصلی
group_portals = {}
promoted_users = {}
active_members = {}
user_state = {}

# توابع بارگذاری و ذخیره
def load_json(file_path):
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_json(data, file_path):
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)

# بارگذاری اولیه
group_portals = load_json(PORTALS_FILE)
promoted_users = load_json(PROMOTED_FILE)
active_members = load_json(MEMBERS_FILE)

def save_data(): save_json(group_portals, PORTALS_FILE)
def save_promoted(): save_json(promoted_users, PROMOTED_FILE)
def save_members(): save_json(active_members, MEMBERS_FILE)

def has_access(chat_id, user_id):
    chat_str = str(chat_id)
    # دسترسی مالک (Creator)
    try:
        member = bot.get_chat_member(chat_id, user_id)
        if member.status == "creator": return True
    except: pass
    # دسترسی ادمین‌ها یا افراد ارتقا یافته
    return user_id in promoted_users.get(chat_str, [])
