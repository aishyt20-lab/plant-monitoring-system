import requests

url = "http://10.73.118.5:81/stream"

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Encoding": "gzip, deflate",
    "Connection": "keep-alive"
}

r = requests.get(
    url,
    headers=headers,
    stream=True,
    timeout=30
)

print("Status:", r.status_code)
print("Headers:", r.headers)

for chunk in r.iter_content(chunk_size=4096):
    print("Received:", len(chunk))
    break