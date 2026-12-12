import requests
import json
import os
from bs4 import BeautifulSoup
import time

# --- কনফিগারেশন ---
COOKIE_FILE = "fb_cookies.json"
HISTORY_FILE = "report_history.json"

class FacebookReporter:
    def __init__(self):
        self.session = requests.Session()
        self.cookies = {}
        self.history = []
        self.load_cookies()
        self.load_history()

    def load_cookies(self):
        if os.path.exists(COOKIE_FILE):
            with open(COOKIE_FILE, 'r') as f:
                self.cookies = json.load(f)
            # Session-এ কুকি সেট করা
            for k, v in self.cookies.items():
                self.session.cookies.set(k, v)

    def save_cookies(self):
        # বর্তমান সেশনের সব কুকি সেভ করা
        cookies_dict = dict(self.session.cookies)
        with open(COOKIE_FILE, 'w') as f:
            json.dump(cookies_dict, f)
        print("[+] Cookies saved successfully!")

    def load_history(self):
        if os.path.exists(HISTORY_FILE):
            with open(HISTORY_FILE, 'r') as f:
                self.history = json.load(f)

    def save_history(self, target_id, reason):
        entry = {"target": target_id, "reason": reason, "time": time.strftime("%Y-%m-%d %H:%M:%S")}
        self.history.append(entry)
        with open(HISTORY_FILE, 'w') as f:
            json.dump(self.history, f)

    def set_proxy(self, proxy_url):
        """প্রক্সি সেট করার ফাংশন"""
        # Termux-এর জন্য ফরম্যাট: http://user:pass@ip:port অথবা শুধু ip:port
        proxies = {
            'http': f'http://{proxy_url}',
            'https': f'http://{proxy_url}'
        }
        self.session.proxies.update(proxies)
        print(f"[+] Proxy set to: {proxy_url}")

    def login_and_get_token(self):
        """ফেসবুকে লগইন করে CSRF টোকেন সংগ্রহ করা"""
        url = "https://www.facebook.com/"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        
        try:
            response = self.session.get(url, headers=headers)
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # গুরুত্বপূর্ণ CSRF টোকেন বের করা
                csrf_token = soup.find('input', {'name': 'fb_dtsg'})
                if csrf_token:
                    self.csrf_token = csrf_token['value']
                    
                    # User ID বের করা (যদি থাকে)
                    user_id_meta = soup.find('meta', {'property': 'al:android:url'})
                    # সাধারণত cookie থেকে ID পাওয়া যায়, কিন্তু এখানে আমরা সিম্পল রাখছি।
                    # যদি আগে থেকেই লগইন থাকে, তবে এটি কাজ করবে।
                    
                    self.save_cookies() # নতুন কুকি আপডেট করা
                    print("[+] Login successful & Token fetched.")
                    return True
                else:
                    print("[-] Could not find CSRF token. Please log in manually or check cookies.")
                    return False
            else:
                print(f"[-] Error fetching page: {response.status_code}")
                return False
        except Exception as e:
            print(f"[-] Error: {e}")
            return False

    def report_target(self, target_id, report_type="profile"):
        """
        রিপোর্ট পাঠানোর ফাংশন
        target_id: পেজ, গ্রুপ বা ইউজার আইডি
        report_type: profile, page, group
        """
        # ফেসবুকের ডিফল্ট রিপোর্ট ফর্ম URL (এটি পরিবর্তন হতে পারে)
        report_url = f"https://www.facebook.com/profile/report/{target_id}/"
        
        payload = {
            "fb_dtsg": self.csrf_token,
            "__aai": "1", # AI ডিটেকশন এড়ানোর চেষ্টা
            "reason": "other", # ডিফল্ট রিজেন
            "sub_reason": ""
        }
        
        headers = {
            "Content-Type": "application/x-www-form-urlencoded",
            "X-Requested-With": "XMLHttpRequest"
        }

        try:
            resp = self.session.post(report_url, data=payload, headers=headers)
            if resp.status_code == 200:
                print(f"[+] Successfully reported: {target_id}")
                self.save_history(target_id, "Reported")
                return True
            else:
                print(f"[-] Failed to report {target_id}. Status: {resp.status_code}")
                return False
        except Exception as e:
            print(f"[-] Error reporting {target_id}: {e}")
            return False

    def bulk_report(self, target_list, delay=2):
        """একাধিক আইডি রিপোর্ট করার ফাংশন"""
        print(f"[*] Starting bulk report for {len(target_list)} targets...")
        for i, tid in enumerate(target_list):
            self.report_target(tid)
            print(f"[*] Waiting {delay} seconds before next report...")
            time.sleep(delay)
        print("[*] Bulk process finished.")

# --- মেইন লুপ / UI ---

def main():
    reporter = FacebookReporter()
    
    print("\n--- Facebook Auto Reporter Tool (Termux Edition) ---")
    print("1. Set Proxy")
    print("2. Login / Refresh Cookies")
    print("3. Report Single Target")
    print("4. Bulk Report (Multiple Targets)")
    print("5. View History")
    print("6. Exit")

    while True:
        choice = input("\nEnter choice (1-6): ")
        
        if choice == '1':
            proxy = input("Enter Proxy URL (e.g., ip:port): ")
            reporter.set_proxy(proxy)
        
        elif choice == '2':
            print("[*] Attempting login and fetching tokens...")
            reporter.login_and_get_token()
            
        elif choice == '3':
            tid = input("Enter Target ID (Page/Group/Profile): ")
            reporter.report_target(tid)
            
        elif choice == '4':
            print("Enter IDs one per line. Type 'done' when finished:")
            ids = []
            while True:
                line = input("> ")
                if line.lower() == 'done':
                    break
                if line.strip():
                    ids.append(line.strip())
            if ids:
                reporter.bulk_report(ids)
                
        elif choice == '5':
            print("\n--- Report History ---")
            if not reporter.history:
                print("No history found.")
            else:
                for h in reporter.history:
                    print(f"Target: {h['target']} | Reason: {h['reason']} | Time: {h['time']}")
                    
        elif choice == '6':
            print("Exiting...")
            break
        else:
            print("Invalid choice.")

if __name__ == "__main__":
    main()
