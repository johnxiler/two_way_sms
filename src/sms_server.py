#!/usr/bin/env python3
"""
Generic SMS mock server with local logging.

- Simulates a two-way SMS API endpoint (/send_sms)
- Logs all messages and replies to a JSON file (sms_log.json)
- Works with Flet, Postman, or cURL for testing

Usage:
    python sms_mock_server.py
Then POST to: http://127.0.0.1:5001/send_sms
"""

import json
import os
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer

LOG_FILE = "sms_log.json"

def load_logs():
    """Load existing message logs, or start a new list."""
    if os.path.exists(LOG_FILE):
        try:
            with open(LOG_FILE, "r") as f:
                return json.load(f)
        except json.JSONDecodeError:
            # Reset file if corrupted
            return []
    return []

def save_log_entry(entry):
    """Append a single entry to the log file."""
    logs = load_logs()
    logs.append(entry)
    with open(LOG_FILE, "w") as f:
        json.dump(logs, f, indent=4)

class SMSRequestHandler(BaseHTTPRequestHandler):
    def _set_headers(self, status_code=200):
        self.send_response(status_code)
        self.send_header("Content-type", "application/json")
        self.end_headers()

    def log_message(self, format, *args):
        # Silence default console logging
        return

    def do_POST(self):
        if self.path != "/send_sms":
            self._set_headers(404)
            self.wfile.write(json.dumps({"error": "Not Found"}).encode("utf-8"))
            return

        # Read incoming JSON
        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length)
        try:
            data = json.loads(body.decode("utf-8"))
        except json.JSONDecodeError:
            self._set_headers(400)
            self.wfile.write(json.dumps({"error": "Invalid JSON"}).encode("utf-8"))
            return

        message = data.get("message", "").strip()
        sender = data.get("from", "User")

        # Simple response logic
        if not message:
            reply = "Empty message received."
        elif "hello" in message.lower():
            reply = f"Hi {sender}! How can I help you today?"
        elif "bye" in message.lower():
            reply = "Goodbye! Have a great day!"
        else:
            reply = f"You said: '{message}'"

        # Create log entry
        log_entry = {
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "from": sender,
            "message": message,
            "reply": reply
        }

        save_log_entry(log_entry)

        # Return response
        self._set_headers(200)
        self.wfile.write(json.dumps({"reply": reply}).encode("utf-8"))

def run(server_class=HTTPServer, handler_class=SMSRequestHandler, port=5001):
    server_address = ("", port)
    httpd = server_class(server_address, handler_class)
    print(f"✅ SMS Mock Server running at http://127.0.0.1:{port}/send_sms")
    print(f"🗂  Logs saved in {LOG_FILE}")
    print("Press Ctrl+C to stop.")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
        httpd.server_close()

if __name__ == "__main__":
    run()


# #!/usr/bin/env python3
# """
# Standalone SMS server logic for multi-sender Flet app.

# - Handles two-way messages
# - Logs messages with timestamps to sms_log.json
# - Supports multiple senders (threads)
# - No HTTP server required
# """

# import json
# import os
# from datetime import datetime

# LOG_FILE = "sms_log.json"


# def load_logs():
#     """Load multi-sender logs from JSON file."""
#     if os.path.exists(LOG_FILE):
#         try:
#             with open(LOG_FILE, "r") as f:
#                 return json.load(f)
#         except json.JSONDecodeError:
#             return {}
#     return {}


# def save_logs(logs):
#     """Save multi-sender logs to JSON file."""
#     with open(LOG_FILE, "w") as f:
#         json.dump(logs, f, indent=4)


# def send_sms(sender: str, message: str) -> str:
#     """
#     Simulate sending an SMS from a sender.
#     Returns the auto-reply.
#     """

#     message = message.strip()
#     timestamp = datetime.now().isoformat(timespec="seconds")

#     # --- Auto-reply logic ---
#     if not message:
#         reply = "Empty message received."
#     elif "hello" in message.lower():
#         reply = f"Hi {sender}! How can I help you today?"
#     elif "bye" in message.lower():
#         reply = "Goodbye! Have a great day!"
#     else:
#         reply = f"You said: '{message}'"

#     # --- Load and update logs ---
#     logs = load_logs()
#     if sender not in logs:
#         logs[sender] = []

#     logs[sender].append({
#         "timestamp": timestamp,
#         "message": message,
#         "reply": reply
#     })

#     save_logs(logs)

#     return reply


# # --- Optional test ---
# if __name__ == "__main__":
#     test_sender = "Alice"
#     test_message = "Hello server!"
#     print(f"Reply: {send_sms(test_sender, test_message)}")
#     print("Current logs:", json.dumps(load_logs(), indent=2))
