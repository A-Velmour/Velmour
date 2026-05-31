# main.py
from loader import bot
import handlers # با این کار تمام دستوارت فایل handlers فعال می‌شوند

print("ربات با موفقیت در حالت چندفایلی اجرا شد...")
bot.infinity_polling(skip_pending=True)
