# import flet as ft

# def main(page: ft.Page):
#     page.title = "Todo List"
#     page.vertical_alignment = ft.MainAxisAlignment.CENTER
#     page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
#     page.padding = 20
#     page.scroll = "adaptive"
#     def add_clicked(e):
#         page.add(ft.Checkbox(label=new_task.value))
#         new_task.value = ""
#         new_task.focus()
#         new_task.update()

#     new_task = ft.TextField(hint_text="What's needs to be done?", width=300)
#     page.add(ft.Row([new_task, ft.ElevatedButton("Add", on_click=add_clicked)]))


# ft.app(main)

import flet as ft

def main(page: ft.Page):
    page.title = "Todo List"
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.padding = 20
    page.scroll = "adaptive"

    # --- Set default window size to mimic a mobile screen ---
    page.window_width = 400
    page.window_height = 700
    page.window_resizable = False  # optional: prevent resizing for a true mobile feel
    page.update()

    def add_clicked(e):
        if new_task.value.strip():
            page.add(ft.Checkbox(label=new_task.value))
            new_task.value = ""
            new_task.focus()
            new_task.update()

    new_task = ft.TextField(
        hint_text="What needs to be done?",
        expand=True,  # Expands to available width (mobile-friendly)
    )

    add_button = ft.ElevatedButton("Add", on_click=add_clicked)

    # Use a responsive container
    input_area = ft.ResponsiveRow(
        controls=[
            ft.Container(new_task, col={"xs": 12, "sm": 9}),  # full width on mobile
            ft.Container(add_button, col={"xs": 12, "sm": 3}),
        ]
    )

    page.add(input_area)

# Set default size when launching app (for desktop runs)
# ft.app(target=main, view=ft.AppView.FLET_APP, width=400, height=700)


ft.app(main)


