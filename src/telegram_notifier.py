import requests

BOT_TOKEN = "7981832731:AAESD_-nt4u55svd3Qal3FwCwZLezqJ-A20"
CHAT_ID = "6898360686"

def send_telegram_alert(message, video_path=None):

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    payload = {
        "chat_id": CHAT_ID,
        "text": message
    }

    requests.post(url, data=payload)

    # Send video if provided
    if video_path:
        video_url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendVideo"

        with open(video_path, "rb") as video:
            requests.post(
                video_url,
                data={"chat_id": CHAT_ID},
                files={"video": video}
            )