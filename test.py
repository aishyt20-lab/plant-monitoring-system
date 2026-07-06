"""
ESP32-CAM Finder & Stream Tester
Run: python find_esp32.py
"""

import socket
import requests
import subprocess
import platform
import sys
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

# ─────────────────────────────────────────────
#  Step 1: Get your PC's local IP & subnet
# ─────────────────────────────────────────────
def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return None

def get_subnet(local_ip):
    parts = local_ip.rsplit(".", 1)
    return parts[0]  # e.g. "192.168.1"

# ─────────────────────────────────────────────
#  Step 2: Ping scan to find live hosts
# ─────────────────────────────────────────────
def ping(ip):
    system = platform.system()
    if system == "Windows":
        cmd = ["ping", "-n", "1", "-w", "300", ip]
    else:
        cmd = ["ping", "-c", "1", "-W", "1", ip]
    try:
        result = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return ip if result.returncode == 0 else None
    except:
        return None

def scan_subnet(subnet):
    print(f"\n🔍 Scanning {subnet}.1 - {subnet}.254 (this takes ~15 sec)...")
    live_hosts = []
    with ThreadPoolExecutor(max_workers=100) as executor:
        futures = {executor.submit(ping, f"{subnet}.{i}"): i for i in range(1, 255)}
        for future in as_completed(futures):
            result = future.result()
            if result:
                live_hosts.append(result)
    return sorted(live_hosts, key=lambda x: int(x.split(".")[-1]))

# ─────────────────────────────────────────────
#  Step 3: Check if host has ESP32 stream on :81
# ─────────────────────────────────────────────
def check_esp32_port(ip, port=81, timeout=2):
    try:
        sock = socket.create_connection((ip, port), timeout=timeout)
        sock.close()
        return True
    except:
        return False

def test_stream(url, timeout=5):
    """Try to grab one JPEG frame from MJPEG stream."""
    try:
        r = requests.get(url, stream=True, timeout=timeout)
        if r.status_code != 200:
            return False, f"HTTP {r.status_code}"

        buf = b""
        for chunk in r.iter_content(chunk_size=4096):
            buf += chunk
            if b"\xff\xd8" in buf and b"\xff\xd9" in buf:
                r.close()
                return True, "JPEG frame received ✅"
            if len(buf) > 50000:  # 50KB limit for test
                r.close()
                return False, "No JPEG found in first 50KB"
        return False, "Stream ended without JPEG"
    except requests.exceptions.Timeout:
        return False, "Timeout"
    except requests.exceptions.ConnectionError as e:
        return False, f"Connection refused: {e}"
    except Exception as e:
        return False, str(e)

# ─────────────────────────────────────────────
#  Main
# ─────────────────────────────────────────────
def main():
    print("=" * 55)
    print("   ESP32-CAM Finder & Stream Tester")
    print("=" * 55)

    # Get local IP
    local_ip = get_local_ip()
    if not local_ip:
        print("❌ Could not determine local IP. Are you connected to WiFi?")
        sys.exit(1)

    print(f"\n✅ Your PC's IP  : {local_ip}")
    subnet = get_subnet(local_ip)
    print(f"   Scanning subnet: {subnet}.0/24")

    # Option: manually enter IP to skip scan
    print("\n💡 Press ENTER to auto-scan, or type the ESP32 IP directly:")
    manual = input("   ESP32 IP (or ENTER to scan): ").strip()

    if manual:
        candidates = [manual]
    else:
        live = scan_subnet(subnet)
        print(f"\n📡 Found {len(live)} live hosts: {', '.join(live)}")

        # Filter to those with port 81 open
        print("\n🔌 Checking port 81 on live hosts...")
        candidates = [ip for ip in live if check_esp32_port(ip)]
        if not candidates:
            print("❌ No device found with port 81 open.")
            print("   → Is ESP32 powered on and connected to WiFi?")
            print("   → Check Serial Monitor for its IP address.")
            sys.exit(1)

        print(f"✅ Port 81 open on: {', '.join(candidates)}")

    # Test each candidate
    print("\n🎥 Testing MJPEG stream on each candidate...\n")
    found = []
    for ip in candidates:
        url = f"http://{ip}:81/stream"
        print(f"   Testing {url} ...", end=" ", flush=True)
        ok, msg = test_stream(url)
        print(msg)
        if ok:
            found.append(url)

    # Results
    print("\n" + "=" * 55)
    if found:
        print(f"🎉 WORKING STREAM URL(s):")
        for url in found:
            print(f"   {url}")
        print("\n👉 Use this URL in your Streamlit app sidebar.")
        print("   Update camera_stream.py default value:")
        print(f'   value="{found[0]}"')
    else:
        print("❌ No working stream found.")
        print("\nTroubleshooting:")
        print("  1. Open Serial Monitor (115200 baud) + Reset ESP32")
        print("     Look for: 'Stream URL: http://X.X.X.X:81/stream'")
        print("  2. Paste that URL in Chrome — you should see live video")
        print("  3. If Chrome shows video but Streamlit fails,")
        print("     reply with the URL and we'll fix the code.")
    print("=" * 55)

if __name__ == "__main__":
    main()