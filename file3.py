import requests
import time
import random
import sys
import json

# --- CONFIGURATION ---
TARGET_ID = "1000000000"  # <-- CHANGE THIS TO TARGET ID
PROXY_FILE = "proxies.txt" 

HEADERS_BASE = {
    'User-Agent': 'Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Mobile Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.9',
    'Connection': 'keep-alive',
}

def load_proxies():
    try:
        with open(PROXY_FILE, 'r') as f:
            proxies = [line.strip() for line in f if line.strip()]
        return proxies
    except FileNotFoundError:
        print(f"❌ Error: {PROXY_FILE} not found!")
        sys.exit(1)

def get_proxy_dict(proxy_str):
    if '@' in proxy_str:
        creds, host_port = proxy_str.split('@')
        proxy_url = f"http://{creds}@{host_port}"
    else:
        proxy_url = f"http://{proxy_str}"
    return {"http": proxy_url, "https": proxy_url}

def send_report(proxy_str):
    proxy = get_proxy_dict(proxy_str)
    
    # Modern Endpoint
    url = "https://www.facebook.com/api/graphql/"
    
    # Payload
    payload = {
        "doc_id": "5061002497301292", 
        "variables": f'{{"id":"{TARGET_ID}","source":"profile_menu","reason_id":123456789}}', 
        "av": TARGET_ID,
        "__a": "1",
        "__req": "d"
    }
    
    headers = HEADERS_BASE.copy()
    headers['Content-Type'] = 'application/x-www-form-urlencoded'
    
    try:
        response = requests.post(url, data=payload, proxies=proxy, timeout=10)
        
        if response.status_code == 200:
            try:
                data = response.json()
                if "errors" not in data and "error" not in str(data).lower():
                    return True
            except:
                pass
        
        return False
    except Exception:
        return False

def main():
    print("="*50)
    print("🚀 NEW FB BULK REPORT TOOL (2026)")
    print("="*50)
    print(f"🎯 Target ID: {TARGET_ID}")
    
    proxies = load_proxies()
    print(f"✅ Loaded {len(proxies)} proxies.")
    print("⏳ Starting... (Ctrl+C to stop)\n")
    
    count = 0
    while True:
        proxy = random.choice(proxies)
        result = send_report(proxy)
        
        if result:
            print(f"[✅] Success: {proxy.split('@')[1] if '@' in proxy else proxy}")
        else:
            print(f"[❌] Failed: {proxy.split('@')[1] if '@' in proxy else proxy}")
            
        count += 1
        delay = random.randint(3, 8)
        time.sleep(delay)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[!] Stopped.")
