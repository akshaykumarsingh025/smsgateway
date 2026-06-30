import json
import requests
import sys
import time
from http.server import HTTPServer, BaseHTTPRequestHandler

SMS_URL = "http://192.168.1.12:8080/message"
SMS_USER = "sms"
SMS_PASS = "12345678"
OLLAMA_MODEL = "gemma4:31b-cloud"
WEBHOOK_PORT = 9999

def ask_joker(text):
    print(f"  [2] Sending to Ollama...")
    prompt = f"""You are a hilarious joker. Reply to this SMS with a short, funny joke or witty comeback. Keep it under 200 characters.

Message: {text}

Funny reply:"""
    try:
        r = requests.post("http://localhost:11434/api/generate", json={
            "model": OLLAMA_MODEL,
            "prompt": prompt,
            "stream": False,
            "options": {"num_predict": 80}
        }, timeout=60)
        reply = r.json().get("response", "").strip()
        print(f"  [3] Ollama replied: {reply[:100]}...")
        return reply
    except Exception as e:
        print(f"  [!] Ollama error: {e}")
        return None

def send_sms(phone, text):
    print(f"  [4] Sending reply to {phone} via SMS Gateway...")
    payload = {"textMessage": {"text": text}, "phoneNumbers": [phone]}
    try:
        r = requests.post(SMS_URL, auth=(SMS_USER, SMS_PASS), json=payload, timeout=15)
        print(f"  [5] Reply sent! Status: {r.status_code}")
        print(f"      Response: {r.text[:200]}")
        return True
    except Exception as e:
        print(f"  [!] Failed to send reply: {e}")
        return False

def test_ollama():
    print("[*] Testing Ollama connection...")
    try:
        r = requests.get("http://localhost:11434/api/tags", timeout=5)
        models = r.json().get("models", [])
        found = any(OLLAMA_MODEL in m["name"] for m in models)
        if found:
            print(f"    Model {OLLAMA_MODEL} found!")
        else:
            print(f"    Model {OLLAMA_MODEL} NOT found. Available:")
            for m in models:
                print(f"      - {m['name']}")
        print(f"    Generating test reply...")
        r = requests.post("http://localhost:11434/api/generate", json={
            "model": OLLAMA_MODEL,
            "prompt": "Say hello in one sentence",
            "stream": False,
            "options": {"num_predict": 30}
        }, timeout=30)
        reply = r.json().get("response", "").strip()
        print(f"    Ollama says: {reply}")
        return True
    except Exception as e:
        print(f"    Ollama error: {e}")
        return False

def test_sms_gateway():
    print("[*] Testing SMS Gateway connection...")
    try:
        r = requests.post(SMS_URL, auth=(SMS_USER, SMS_PASS),
            json={"textMessage": {"text": "bot test"}, "phoneNumbers": ["+919999337061"]},
            timeout=15)
        print(f"    Gateway response: {r.status_code}")
        print(f"    Body: {r.text[:200]}")
        return r.status_code == 200
    except Exception as e:
        print(f"    Gateway error: {e}")
        return False

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length)
        data = json.loads(body)
        event = data.get("event")
        payload = data.get("payload", {})
        phone = payload.get("phoneNumber", "") or payload.get("sender", "") or payload.get("from", "")
        msg = payload.get("message", "") or payload.get("body", "") or payload.get("text", "") or payload.get("subject", "")

        print()
        print(f"[+] Webhook received!")
        print(f"    Event: {event}")
        print(f"    Full payload: {json.dumps(data, indent=2)}")
        print(f"    [1] Processing...")

        if event in ("sms:received", "sms:data-received", "mms:received", "mms:downloaded") and phone and msg:
            if phone in ("unknown", "None", ""):
                print(f"  [!] Sender unknown (MMS), cannot reply")
            else:
                reply = ask_joker(msg)
                if reply:
                    send_sms(phone, reply)
                else:
                    print("  [!] No reply from Ollama, skipping")
        else:
            print(f"  [!] Ignored: event={event} phone={phone} msg={bool(msg)}")

        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ok")

    def log_message(self, format, *args):
        pass

if len(sys.argv) > 1 and sys.argv[1] == "test":
    print("=== Testing all connections ===")
    print()
    ollama_ok = test_ollama()
    print()
    sms_ok = test_sms_gateway()
    print()
    if ollama_ok and sms_ok:
        print("[OK] Everything working!")
    else:
        print("[!] Some connections failed")
    sys.exit(0)

print("=" * 50)
print("  SMS Joker Auto-Reply Bot")
print("=" * 50)
print(f"[*] Webhook server:  http://192.168.1.17:{WEBHOOK_PORT}")
print(f"[*] SMS Gateway:     {SMS_URL}")
print(f"[*] Ollama model:    {OLLAMA_MODEL}")
print(f"[*] Status:          Waiting for incoming SMS...")
print()
print("[*] Text your phone to trigger a reply")
print("[*] Press Ctrl+C to stop")
print()

HTTPServer(("0.0.0.0", WEBHOOK_PORT), Handler).serve_forever()
