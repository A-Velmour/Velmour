# handlers.py
from loader import bot, group_portals, promoted_users, active_members, user_state, save_data, save_promoted, save_members, has_access
import menus
import sys

@bot.message_handler(commands=['start', 'portal'])
def start(message):
    chat_id = message.chat.id
    user_id = message.from_user.id
    if message.chat.type != "private" and not has_access(chat_id, user_id):
        bot.send_message(chat_id, "❌ این منو فقط برای مالک، ادمین‌ها و افراد ارتقا یافته قابل دسترس است.")
        return
    bot.send_message(chat_id, "👋 به پنل مدیریت خوش آمدید:", reply_markup=menus.main_menu())

@bot.message_handler(commands=['promotion'])
def promote_user(message):
    if message.chat.type == "private":
        bot.send_message(message.chat.id, "❌ این دستور فقط در گروه کار می‌کند.")
        return
    chat_id = message.chat.id
    chat_str = str(chat_id)
    user_id = message.from_user.id
    
    try:
        member = bot.get_chat_member(chat_id, user_id)
        if member.status != "creator":
            bot.send_message(chat_id, "❌ فقط مالک اصلی گروه می‌تواند دیگران را ارتقا دهد.")
            return
    except:
        bot.send_message(chat_id, "❌ خطایی در بررسی هویت مالک رخ داد.")
        return

    if not message.reply_to_message:
        bot.send_message(chat_id, "❌ لطفاً این دستور را روی پیام شخص مورد نظر ریپلای کنید.")
        return
        
    target_user = message.reply_to_message.from_user
    promoted_users.setdefault(chat_str, [])
    if target_user.id in promoted_users[chat_str]:
        bot.send_message(chat_id, f"👤 کاربر {target_user.first_name} از قبل ارتقا یافته بود.")
        return
        
    promoted_users[chat_str].append(target_user.id)
    save_promoted()
    
    # ذخیره در لیست اعضا برای شناختن نام کاربر در آینده
    active_members.setdefault(chat_str, {})
    active_members[chat_str][str(target_user.id)] = target_user.first_name
    save_members()
    
    bot.send_message(chat_id, f"✅ کاربر [{target_user.first_name}](tg://user?id={target_user.id}) ارتقا یافت و دسترسی‌های ربات به او داده شد!", parse_mode="Markdown")

@bot.message_handler(func=lambda m: True)
def handle(message):
    chat_id = message.chat.id
    chat_str = str(chat_id)
    user_id = message.from_user.id
    text = message.text.strip() if message.text else ""

    # ذخیره خودکار هرکسی که در گروه پیام می‌فرستد جهت یادگیری ربات
    if message.chat.type != "private" and not message.from_user.is_bot:
        active_members.setdefault(chat_str, {})
        active_members[chat_str][str(user_id)] = message.from_user.first_name
        save_members()

    if message.chat.type != "private" and not has_access(chat_id, user_id):
        return

    if "آمار ربات" in text:
        msg = f"📊 **آمار سیستم:**\n\n🔹 کل گروه‌ها: {len(group_portals)}\n🔹 کل افراد ارتقا یافته: {len(promoted_users.get(chat_str, []))}\n🔹 اعضای شناسایی شده برای تگ: {len(active_members.get(chat_str, {}))}"
        bot.send_message(chat_id, msg, parse_mode="Markdown")
        return

    if "راهنمای پنل" in text:
        bot.send_message(chat_id, "❓ **راهنما:**\n\n🔹 از دکمه‌های زیر برای مدیریت ربات استفاده کنید.\n🔹 با دستور `/promotion` روی پیام یک کاربر، او را ارتقا دهید.")
        return

    if "پیام همگانی" in text:
        user_state[user_id] = {"mode": "broadcast"}
        bot.send_message(chat_id, "📢 پیام خود را بفرستید:")
        return

    if "منوی تگ" in text:
        bot.send_message(chat_id, "📣 ابزار تگ اعضا:", reply_markup=menus.tag_menu())
        return

    if "تگ کردن همه" in text:
        if message.chat.type == "private":
            bot.send_message(chat_id, "❌ این قابلیت فقط در گروه کاربرد دارد.")
            return
        members_dict = active_members.get(chat_str, {})
        if not members_dict:
            bot.send_message(chat_id, "❌ هنوز عضوی در دیتابیس ربات ثبت نشده است.")
            return
        tag_msg = "📣 **فراخوان عمومی اعضا:**\n\n"
        for u_id, name in members_dict.items():
            tag_msg += f"[{name}](tg://user?id={u_id}) "
        bot.send_message(chat_id, tag_msg, parse_mode="Markdown")
        return

    # 🦾 اصلاح اساسی: این شرط اکنون با هر مدل نوشته‌ای هماهنگ است و قفل نمی‌کند
    if "تگ ادمین" in text or "ارتقا" in text:
        if message.chat.type == "private":
            bot.send_message(chat_id, "❌ این قابلیت فقط در گروه کاربرد دارد.")
            return
        try:
            tagged_ids = set()
            tag_msg = "👮‍♂️ **تگ مدیران و افراد ارتقا یافته:**\n\n"
            
            # ۱. تگ کردن ادمین‌های رسمی گروه
            admins = bot.get_chat_administrators(chat_id)
            for admin in admins:
                if not admin.user.is_bot:
                    tag_msg += f"🔹 [{admin.user.first_name}](tg://user?id={admin.user.id}) (ادمین)\n"
                    tagged_ids.add(admin.user.id)
            
            # ۲. تگ کردن افراد ارتقا یافته از فایل دیتابیس
            promoted_list = promoted_users.get(chat_str, [])
            for p_id in promoted_list:
                if p_id not in tagged_ids:
                    name = active_members.get(chat_str, {}).get(str(p_id), "کاربر ارتقا یافته")
                    if name == "کاربر ارتقا یافته":
                        try:
                            member_info = bot.get_chat_member(chat_id, p_id)
                            name = member_info.user.first_name
                        except:
                            pass
                    tag_msg += f"🔸 [{name}](tg://user?id={p_id}) (ارتقا یافته)\n"
                    tagged_ids.add(p_id)
                    
            bot.send_message(chat_id, tag_msg, parse_mode="Markdown")
        except Exception as e:
            bot.send_message(chat_id, f"❌ خطایی در تگ کردن رخ داد: {e}")
        return

    if "تگ افراد محدود" in text:
        if message.chat.type == "private":
            bot.send_message(chat_id, "❌ این قابلیت فقط در گروه کاربرد دارد.")
            return
        user_state[user_id] = {"mode": "tag_limit"}
        bot.send_message(chat_id, "🔢 تعداد افرادی که می‌خواهید تگ شوند را به عدد بفرستید:")
        return

    if "نمایش پرتال" in text:
        portals = group_portals.get(chat_str, [])
        if not portals: return bot.send_message(chat_id, "هیچ پرتالی ثبت نشده است.")
        bot.send_message(chat_id, "\n".join(f"{i}. {p}" for i, p in enumerate(portals, start=1)))
        return

    if "مدیریت پرتال" in text:
        bot.send_message(chat_id, "🛠 مدیریت پرتال‌ها:", reply_markup=menus.edit_menu())
        return

    if "افزودن پرتال" in text:
        user_state[user_id] = {"mode": "add", "chat": chat_str}
        bot.send_message(chat_id, "🔗 لینک پرتال جدید را بفرستید:")
        return

    if "بازگشت" in text:
        user_state.pop(user_id, None)
        bot.send_message(chat_id, "🔙 به منوی اصلی بازگشتید.", reply_markup=menus.main_menu())
        return

    # مدیریت وضعیت‌ها (States)
    if user_id in user_state:
        state = user_state[user_id]
        mode = state["mode"]

        if mode == "tag_limit":
            try:
                limit = int(text)
                items = list(active_members.get(chat_str, {}).items())[:limit]
                if not items:
                    bot.send_message(chat_id, "❌ عضوی برای تگ کردن یافت نشد.")
                    user_state.pop(user_id)
                    return
                tag_msg = f"🔢 **تگ محدود ({len(items)} نفر):**\n\n"
                for u_id, name in items: 
                    tag_msg += f"[{name}](tg://user?id={u_id}) "
                bot.send_message(chat_id, tag_msg, parse_mode="Markdown")
            except: 
                bot.send_message(chat_id, "❌ لطفاً یک عدد معتبر بفرستید.")
            user_state.pop(user_id)
            return

        if mode == "add":
            group_portals.setdefault(chat_str, [])
            group_portals[chat_str].append(text)
            save_data()
            bot.send_message(chat_id, "✅ پرتال با موفقیت ثبت شد.")
            user_state.pop(user_id)
            return
