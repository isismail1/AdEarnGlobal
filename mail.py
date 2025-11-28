import os
from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from pymongo import MongoClient

# MongoDB লিংক Secrets থেকে নিবে
mongo_url = os.environ.get('MONGO_URL')
cluster = MongoClient(mongo_url)
db = cluster["AdEarnGlobal"]
users = db["users"]

app = Client(
    "AdEarnGlobalBot",
    api_id=2040,
    api_hash="b18441a1ff607e10a989891a5462e627",
    bot_token="8263710617:AAGMeLR_9S8RKJMxUP8tf5aStUhrvBesbAU"
)

def get_user(uid):
    user = users.find_one({"_id": uid})
    if not user:
        users.insert_one({"_id": uid, "balance": 0, "ads": 0, "referrals": 0})
        user = users.find_one({"_id": uid})
    return user

@app.on_message(filters.command("start"))
async def start(c, m):
    uid = m.from_user.id
    args = m.text.split()
    user = get_user(uid)

    # রেফার চেক
    if len(args) > 1 and args[1].startswith("ref"):
        try:
            ref_id = int(args[1][3:])
            if ref_id != uid:
                users.update_one({"_id": ref_id}, {"$inc": {"balance": 10, "referrals": 1}})
                users.update_one({"_id": uid}, {"$inc": {"balance": 10}})
                await m.reply("🎉 রেফার বোনাস! দুজনেই +$0.10 পেয়েছেন!")
        except: pass

    await m.reply(
        f"🌍 স্বাগতম {m.from_user.first_name}!\n\n"
        f"💰 ব্যালেন্স: ${user['balance']/100:.2f}\n"
        "📺 প্রতি ভিডিও → $0.02\n"
        "👥 প্রতি রেফার → $0.10\n"
        "💸 উইথড্র → $2.00 (২০ রেফার লাগবে)\n\nশুরু করুন 👇",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("📺 Watch Video → $0.02", callback_data="watch")],
            [InlineKeyboardButton("👤 Profile", callback_data="profile")],
            [InlineKeyboardButton("👥 Refer & Earn $0.10", url=f"https://t.me/AdEarnGlobal_Bot?start=ref{uid}")],
            [InlineKeyboardButton("💰 Withdraw $2+", callback_data="withdraw")]
        ])
    )

@app.on_callback_query()
async def cb(c, q):
    uid = q.from_user.id
    user = get_user(uid)

    if q.data == "watch":
        await q.message.edit_text(
            "⏳ ভিডিও লোড হচ্ছে... ৩০ সেকেন্ড দেখুন → +$0.02\n\n"
            "<script src='//libtl.com/sdk.js' data-zone='10247526' data-sdk='show_10247526'></script>",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("✅ Claim $0.02", callback_data="claim")]])
        )
    elif q.data == "claim":
        users.update_one({"_id": uid}, {"$inc": {"balance": 2, "ads": 1}})
        await q.answer("+$0.02 যোগ হয়েছে! 🔥", show_alert=True)
        await q.message.edit_text(f"✅ সফল! নতুন ব্যালেন্স: ${get_user(uid)['balance']/100:.2f}")
    elif q.data == "profile":
        await q.message.edit_text(
            f"👤 প্রোফাইল\n\nনাম: {q.from_user.first_name}\n"
            f"💰 ব্যালেন্স: ${user['balance']/100:.2f}\n"
            f"📺 দেখা ভিডিও: {user['ads']}\n"
            f"👥 রেফার করেছেন: {user['referrals']} জন"
        )
    elif q.data == "withdraw":
        if user["balance"] < 200:
            await q.answer("❌ মিনিমাম $2.00 লাগবে!", show_alert=True)
        elif user["referrals"] < 20:
            await q.answer(f"❌ ২০ জন রেফার লাগবে! আপনার আছে: {user['referrals']} জন", show_alert=True)
        else:
            await q.answer("✅ উইথড্র রিকোয়েস্ট গৃহীত! Admin ২৪ ঘণ্টায় পেমেন্ট করবে।", show_alert=True)

print("বট চালু হচ্ছে...")
app.run()
