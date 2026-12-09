import flet as ft

# アプリの配色設定
BACKGROUND = ft.Colors.BLUE_GREY_50
COLOR_SCHEME = ft.Colors.TEAL
FONT_COLOR = ft.Colors.BLACK_87
BORDER_COLOR = ft.Colors.GREY_900
HEADER_BG = ft.Colors.WHITE
SURFACE = ft.Colors.WHITE

def main(page: ft.Page):
    page.title="週間天気予報"
    page.window.width = 1240
    page.window.height = 760
    page.window.min_width = 840
    page.window.min_height = 540
    page.padding = 0
    page.bgcolor = BACKGROUND
    page.theme = ft.Theme(color_scheme_seed=COLOR_SCHEME, use_material3=True)

    header = ft.Container(
        bgcolor=HEADER_BG,
        padding=ft.Padding.symmetric(vertical=12, horizontal=24),
        border=ft.Border.only(bottom=ft.BorderSide(1, ft.Colors.WHITE_30)),
        content=ft.Row(
            [
                ft.Container(
                    ft.Icon(ft.CupertinoIcons.SUN_HAZE_FILL, size=24),
                    padding=0,
                    border_radius=8,
                    bgcolor=COLOR_SCHEME,
                ),
                ft.Container(
                    ft.Text("週間天気予報", size=20,color=ft.Colors.AMBER_200, weight=ft.FontWeight.BOLD, expand=True),
                ),
            ]
        ),
    )

    sidebar = ft.Container(
        ft.Column(
            [
                ft.Container(ft.Text("地域を選択", size=18, color=FONT_COLOR, weight=ft.FontWeight.BOLD)),
                ft.Dropdown(
                    label="地方",
                    value="kusoga",
                    dense=True,
                    text_size=12,
                ),
            ]
        ),
        padding=16,
        bgcolor=SURFACE,
        border=ft.Border.all(1, BORDER_COLOR),
        border_radius=8,
    )

    main_section = ft.Container(
        ft.Column([]),
        padding=16,

    )

    content = ft.ResponsiveRow(
        [
            ft.Container(sidebar, col={"xs": 12, "md" : 4, "lg": 3}),
            ft.Container(main_section, col={"xs": 12, "md" : 8, "lg": 9}),
        ],
        spacing=18,
        run_spacing=16,
        vertical_alignment=ft.CrossAxisAlignment.START,
    )

    page.add(
        ft.Column(
            [
                header,
                ft.Container(content, padding=24, expand=True),
            ],
            expand=True,
            spacing=0,

        )

    )

if __name__ == "__main__":
   ft.run(main)
