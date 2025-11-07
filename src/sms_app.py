# import flet as ft
# import requests
# import json
# import os

# API_URL = "http://127.0.0.1:5001/send_sms"
# LOG_FILE = "sms_log.json"

# def load_message_history():
#     """Read stored message log if available."""
#     if os.path.exists(LOG_FILE):
#         try:
#             with open(LOG_FILE, "r") as f:
#                 return json.load(f)
#         except json.JSONDecodeError:
#             return []
#     return []

# def main(page: ft.Page):
#     page.title = "Two-Way SMS Chat"
#     page.vertical_alignment = ft.MainAxisAlignment.CENTER
#     page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
#     page.window_width = 400
#     page.window_height = 700
#     page.window_resizable = False
#     page.padding = 20
#     page.theme_mode = ft.ThemeMode.LIGHT

#     # Chat view container
#     chat = ft.ListView(expand=True, spacing=10, auto_scroll=True)

#     # --- Load and display previous chat history ---
#     def load_chat_history():
#         chat.controls.clear()
#         history = load_message_history()
#         for entry in history:
#             # User message (right-aligned)
#             if entry.get("message"):
#                 chat.controls.append(
#                     ft.Container(
#                         content=ft.Text(entry["message"], color="white"),
#                         bgcolor="blue",
#                         padding=10,
#                         border_radius=10,
#                         alignment=ft.alignment.center_right,
#                     )
#                 )
#             # System reply (left-aligned)
#             if entry.get("reply"):
#                 chat.controls.append(
#                     ft.Container(
#                         content=ft.Text(entry["reply"]),
#                         bgcolor="grey",
#                         padding=10,
#                         border_radius=10,
#                         alignment=ft.alignment.center_left,
#                     )
#                 )
#         page.update()

#     load_chat_history()

#     # --- Message sending logic ---
#     def send_message(e):
#         if not user_input.value.strip():
#             return

#         user_msg = user_input.value.strip()

#         # Display user message immediately
#         chat.controls.append(
#             ft.Container(
#                 content=ft.Text(user_msg, color="white"),
#                 bgcolor="blue",
#                 padding=10,
#                 border_radius=10,
#                 alignment=ft.alignment.center_right,
#             )
#         )
#         page.update()

#         user_input.value = ""
#         user_input.update()

#         # Send to simulated SMS API
#         try:
#             response = requests.post(API_URL, json={"message": user_msg, "from": "User"})
#             data = response.json()
#             reply = data.get("reply", "No response")
#         except Exception as err:
#             reply = f"(Error: {err})"

#         # Display reply
#         chat.controls.append(
#             ft.Container(
#                 content=ft.Text(reply),
#                 bgcolor="grey",
#                 padding=10,
#                 border_radius=10,
#                 alignment=ft.alignment.center_left,
#             )
#         )
#         page.update()

#         # Reload chat to reflect logged messages
#         load_chat_history()

#     user_input = ft.TextField(
#         hint_text="Type your message...",
#         expand=True,
#         border_radius=10,
#         autofocus=True,
#     )

#     send_button = ft.ElevatedButton(
#         # icon=ft.icons.SEND,
#         "SEND",
#         on_click=send_message,
#         bgcolor="blue",
#         icon_color="white",
#     )

#     input_area = ft.Row([user_input, send_button])

#     card = ft.Container(
#         content=ft.Column(
#             [
#                 ft.Text("📱 Two-Way SMS Chat", size=22, weight=ft.FontWeight.BOLD),
#                 ft.Divider(),
#                 chat,
#                 input_area,
#             ],
#             spacing=10,
#             expand=True,
#         ),
#         width=350,
#         height=600,
#         bgcolor="white",
#         border_radius=12,
#         padding=15,
#         # shadow=ft.BoxShadow(
#         #     spread_radius=1, blur_radius=8, color=ft.colors.with_opacity(0.2, ft.colors.BLACK)
#         # ),
#     )

#     page.add(card)

# ft.app(main, assets_dir="assets")

import flet as ft
import requests
import json
import os
import asyncio

API_URL = "http://127.0.0.1:5001/send_sms"
LOG_FILE = "sms_log.json"

REFRESH_INTERVAL = 3  # seconds


def load_message_history():
    """Read stored message log if available."""
    if os.path.exists(LOG_FILE):
        try:
            with open(LOG_FILE, "r") as f:
                return json.load(f)
        except json.JSONDecodeError:
            return []
    return []


def main(page: ft.Page):
    page.title = "Two-Way SMS Chat (Live)"
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.window_width = 400
    page.window_height = 700
    page.window_resizable = False
    page.padding = 20
    page.theme_mode = ft.ThemeMode.LIGHT

    chat = ft.ListView(expand=True, spacing=10, auto_scroll=True)
    last_loaded_count = 0

    # --- Display chat history ---
    def load_chat_history():
        nonlocal last_loaded_count
        history = load_message_history()
        if len(history) == last_loaded_count:
            return  # No new messages
        last_loaded_count = len(history)
        chat.controls.clear()

        for entry in history:
            # user message (right)
            if entry.get("message"):
                chat.controls.append(
                    ft.Container(
                        content=ft.Text(entry["message"], color="white"),
                        bgcolor="blue",
                        padding=10,
                        border_radius=10,
                        alignment=ft.alignment.center_right,
                    )
                )
            # system reply (left)
            if entry.get("reply"):
                chat.controls.append(
                    ft.Container(
                        content=ft.Text(entry["reply"]),
                        bgcolor="grey",
                        padding=10,
                        border_radius=10,
                        alignment=ft.alignment.center_left,
                    )
                )
        page.update()

    load_chat_history()

    # --- Background live update task ---
    async def live_refresh():
        while True:
            await asyncio.sleep(REFRESH_INTERVAL)
            load_chat_history()

    # Run background refresh task
    page.run_task(live_refresh)

    # --- Message sending logic ---
    def send_message(e):
        nonlocal last_loaded_count
        if not user_input.value.strip():
            return

        user_msg = user_input.value.strip()
        user_input.value = ""
        user_input.update()

        # Display user message instantly
        chat.controls.append(
            ft.Container(
                content=ft.Text(user_msg, color="white"),
                bgcolor="blue",
                padding=10,
                border_radius=10,
                alignment=ft.alignment.center_right,
            )
        )
        page.update()

        # Send to the simulated SMS API
        try:
            response = requests.post(API_URL, json={"message": user_msg, "from": "User"})
            data = response.json()
            reply = data.get("reply", "No response")
        except Exception as err:
            reply = f"(Error: {err})"

        # Display reply immediately
        chat.controls.append(
            ft.Container(
                content=ft.Text(reply),
                bgcolor="grey",
                padding=10,
                border_radius=10,
                alignment=ft.alignment.center_left,
            )
        )
        page.update()

        # Reload chat from file (sync logs)
        load_chat_history()

    user_input = ft.TextField(
        hint_text="Type your message...",
        expand=True,
        border_radius=10,
        autofocus=True,
    )

    send_button = ft.ElevatedButton(
        #icon=ft.icons.SEND,
        "SEND",
        on_click=send_message,
        bgcolor="blue",
        # icon_color="white",
        color="white"
    )

    input_area = ft.Row([user_input, send_button])

    # Chat card container
    card = ft.Container(
        content=ft.Column(
            [
                ft.Text("📱 Two-Way SMS Chat (Live)", size=22, weight=ft.FontWeight.BOLD),
                ft.Divider(),
                chat,
                input_area,
            ],
            spacing=10,
            expand=True,
        ),
        width=350,
        height=600,
        bgcolor="white",
        border_radius=12,
        padding=15
    )

    page.add(card)


ft.app(target=main)

# import flet as ft
# import asyncio
# from sms_server import send_sms, load_logs

# REFRESH_INTERVAL = 3  # seconds


# def main(page: ft.Page):
#     page.title = "Multi-User SMS Inbox"
#     page.window_width = 800
#     page.window_height = 600
#     page.window_resizable = False
#     page.padding = 20

#     # --- UI Components ---
#     sender_list = ft.ListView(expand=True, spacing=5, auto_scroll=True)
#     chat_view = ft.ListView(expand=True, spacing=10, auto_scroll=True)
#     user_input = ft.TextField(hint_text="Type your message...", expand=True)
#     send_button = ft.ElevatedButton("SEND", bgcolor="blue", icon_color="white")

#     selected_sender = ft.Ref[None]  # Currently selected sender

#     # --- Load sender threads ---
#     def load_senders():
#         logs = load_logs()
#         sender_list.controls.clear()
#         for sender in logs.keys():
#             sender_list.controls.append(
#                 ft.ListTile(
#                     title=ft.Text(sender),
#                     on_click=lambda e, s=sender: select_sender(s)
#                 )
#             )
#         page.update()

#     # --- Load chat for selected sender ---
#     def select_sender(sender_name):
#         selected_sender.current = sender_name
#         chat_view.controls.clear()
#         logs = load_logs()
#         messages = logs.get(sender_name, [])
#         for msg in messages:
#             if "message" in msg:
#                 chat_view.controls.append(
#                     ft.Container(
#                         content=ft.Text(f"{msg['timestamp']} - {msg['message']}", color=ft.colors.WHITE),
#                         bgcolor="blue",
#                         padding=10,
#                         border_radius=10,
#                         alignment=ft.alignment.center_right,
#                     )
#                 )
#             if "reply" in msg:
#                 chat_view.controls.append(
#                     ft.Container(
#                         content=ft.Text(f"{msg['timestamp']} - {msg['reply']}"),
#                         bgcolor="grey",
#                         padding=10,
#                         border_radius=10,
#                         alignment=ft.alignment.center_left,
#                     )
#                 )
#         page.update()

#     # --- Send message ---
#     def send_message(e):
#         if not user_input.value.strip() or not selected_sender.current:
#             return
#         msg = user_input.value.strip()
#         sender_name = selected_sender.current
#         user_input.value = ""
#         user_input.update()

#         # Display user message immediately
#         chat_view.controls.append(
#             ft.Container(
#                 content=ft.Text(f"{msg}", color="white"),
#                 bgcolor="blue",
#                 padding=10,
#                 border_radius=10,
#                 alignment=ft.alignment.center_right,
#             )
#         )
#         page.update()

#         # Send message using sms_server.py
#         reply = send_sms(sender_name, msg)

#         chat_view.controls.append(
#             ft.Container(
#                 content=ft.Text(f"{reply}"),
#                 bgcolor="grey",
#                 padding=10,
#                 border_radius=10,
#                 alignment=ft.alignment.center_left,
#             )
#         )
#         page.update()

#     send_button.on_click = send_message

#     # --- Input row ---
#     input_row = ft.Row([user_input, send_button])

#     # --- Layout ---
#     page.add(
#         ft.Row(
#             [
#                 ft.Container(sender_list, width=200, bgcolor="grey"),
#                 ft.Column([chat_view, input_row], expand=True)
#             ],
#             expand=True
#         )
#     )

#     # --- Live refresh task ---
#     async def live_refresh():
#         while True:
#             await asyncio.sleep(REFRESH_INTERVAL)
#             load_senders()
#             if selected_sender.current:
#                 select_sender(selected_sender.current)

#     page.run_task(live_refresh)


# ft.app(target=main)
