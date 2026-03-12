import requests

BOT_TOKEN = "7981832731:AAESD_-nt4u55svd3Qal3FwCwZLezqJ-A20"
CHAT_ID = "6898360686"

def send_telegram_alert(message, video_path=None):

    try:

        # Send text message
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

        data = {
            "chat_id": CHAT_ID,
            "text": message
        }

        requests.post(url, data=data)

        # Send video if available
        if video_path:

            url_video = f"https://api.telegram.org/bot{BOT_TOKEN}/sendVideo"

            with open(video_path, "rb") as video:

                files = {"video": video}

                data = {"chat_id": CHAT_ID}

                requests.post(url_video, files=files, data=data)

        print("📲 Telegram alert sent")

    except Exception as e:

        print("❌ Telegram alert failed:", e)