import requests



BOT_TOKEN = "7981832731:AAESD_-nt4u55svd3Qal3FwCwZLezqJ-A20"
CHAT_ID = "6898360686"

url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

payload = {
    "chat_id": CHAT_ID,
    "text": "🔥 Fire detection test message"
}

response = requests.post(url, data=payload)

print(response.text)