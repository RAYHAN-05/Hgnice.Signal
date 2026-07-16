import time
import random
import requests

# ==========================================
# ⚙️ এখানে আপনার টেলিগ্রাম বটের তথ্য দিন ⚙️
# ==========================================
BOT_TOKEN = "8337506318:AAHwg2b1UmploKRuYrYd6q5E-WDGkvmBNkc"      # আপনার বট টোকেন বসান
CHAT_ID = "-1003728787033"          # আপনার গ্রুপ বা চ্যানেলের আইডি বসান (যেমন: -100xxxxxxxxx)
# ==========================================

API_URL = "https://draw.ar-lottery01.com/WinGo/WinGo_1M/GetHistoryIssuePage.json"

current_period = ""
last_predicted_value = ""  # 'BIG' or 'SMALL'
last_predicted_period = ""

def send_telegram_message(text):
    """টেলিগ্রাম চ্যানেলে মেসেজ পাঠানোর ফাংশন"""
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": text,
        "parse_mode": "Markdown"
    }
    try:
        response = requests.post(url, json=payload, timeout=10)
        if response.status_code != 200:
            print(f"[ERROR] Message sending failed: {response.text}")
    except Exception as e:
        print(f"[ERROR] Telegram Connection Issue: {e}")

def get_api_data():
    """এপিআই থেকে ডেটা সংগ্রহ করার ফাংশন"""
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        response = requests.get(API_URL, headers=headers, timeout=10)
        if response.status_code == 200:
            return response.json()
    except Exception as e:
        print(f"[ERROR] API Connection Issue: {e}")
    return None

# বট চালু হওয়ার নোটিফিকেশন
print("Bot is starting...")
send_telegram_message("🤖 *Predictor Bot Started Successfully!* 24/7 automatic monitoring is now active.")

while True:
    data = get_api_data()
    
    if data and "data" in data and "list" in data["data"] and len(data["data"]["list"]) > 0:
        latest_item = data["data"]["list"][0]
        latest_issue = latest_item["issueNumber"]
        
        # পরবর্তী পিরিয়ড বের করা (বর্তমান পিরিয়ড + ১)
        next_id = str(int(latest_issue) + 1)
        
        # যখনই নতুন কোনো পিরিয়ড শুরু হবে
        if next_id != current_period:
            
            # ১. আগের পিরিয়ডের সিগন্যাল রেজাল্ট (WIN/LOSS) পাঠানো
            if current_period != "" and last_predicted_period == current_period:
                actual_number = int(latest_item["number"])
                actual_result = "BIG" if actual_number >= 5 else "SMALL"
                is_win = (last_predicted_value == actual_result)
                status_emoji = "✅ WIN 💯" if is_win else "❌ LOSS ❌"
                
                result_text = (
                    f"📊 *PREDICTOR RESULT* 📊\n\n"
                    f"🔹 *Period:* `{latest_issue[-3:]}`\n"
                    f"🔹 *Your Bet:* `{last_predicted_value}`\n"
                    f"🔹 *Actual Result:* `{actual_result} ({actual_number})`\n\n"
                    f"📢 *Status:* {status_emoji}"
                )
                send_telegram_message(result_text)
                print(f"[LOG] Sent result for period {latest_issue[-3:]}: {status_emoji}")
            
            # ২. নতুন পিরিয়ড সেটআপ এবং নতুন প্রেডিকশন তৈরি করা
            current_period = next_id
            new_prediction = "BIG" if random.random() > 0.5 else "SMALL"
            last_predicted_value = new_prediction
            last_predicted_period = next_id
            
            # ৩. নতুন প্রেডিকশন মেসেজ চ্যানেলে পাঠানো
            signal_text = (
                f"🎯 *NEW SIGNAL ALERT* 🎯\n\n"
                f"🆔 *Period:* `{next_id[-3:]}`\n"
                f"🔥 *Prediction:* *{new_prediction}*\n\n"
                f"⏰ *Place your bets fast!*"
            )
            send_telegram_message(signal_text)
            print(f"[LOG] Sent prediction for period {next_id[-3:]}: {new_prediction}")
            
    # সার্ভারের ওপর চাপ কমাতে প্রতি ৫ সেকেন্ড পরপর এপিআই চেক করবে
    time.sleep(5)


