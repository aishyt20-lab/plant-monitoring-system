import requests

url = "http://10.73.118.5:81/capture"

try:
    r = requests.get(url, timeout=10)

    print("Status:", r.status_code)
    print("Content-Type:", r.headers.get("Content-Type"))

    with open("capture.jpg", "wb") as f:
        f.write(r.content)

    print("Saved capture.jpg")

except Exception as e:
    print("ERROR:", e)