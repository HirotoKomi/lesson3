import asyncio
import json
import urllib.request
from datetime import datetime
import flet as ft

# アプリの配色設定
BACKGROUND = ft.Colors.BLUE_GREY_50
COLOR_SCHEME = ft.Colors.TEAL
FONT_COLOR = ft.Colors.BLACK_87
BORDER_COLOR = ft.Colors.GREY_900
HEADER_BG = ft.Colors.WHITE
SURFACE = ft.Colors.WHITE

# 気象庁API
AREA_URL = "https://www.jma.go.jp/bosai/common/const/area.json"
FORECAST_URL = "https://www.jma.go.jp/bosai/forecast/data/forecast/{code}.json"
DEFAULT_OFFICE = "130000"  # 起動時に選んでおく地域(東京都)

WEEKDAYS = "月火水木金土日"

# 天気コード → 天気の名前(主なもののみ。未登録コードは系統名で表示)
WEATHER_TEXT = {
    "100": "晴れ", "101": "晴れ時々くもり", "102": "晴れ一時雨", "103": "晴れ時々雨",
    "104": "晴れ一時雪", "105": "晴れ時々雪", "106": "晴れ一時雨か雪", "107": "晴れ時々雨か雪",
    "108": "晴れ一時雨か雷雨", "110": "晴れのち時々くもり", "111": "晴れのちくもり",
    "112": "晴れのち一時雨", "113": "晴れのち時々雨", "114": "晴れのち雨",
    "115": "晴れのち一時雪", "116": "晴れのち時々雪", "117": "晴れのち雪",
    "118": "晴れのち雨か雪", "119": "晴れのち雨か雷雨", "123": "晴れ山沿い雷雨",
    "124": "晴れ山沿い雪", "125": "晴れ午後は雷雨", "126": "晴れ昼頃から雨",
    "127": "晴れ夕方から雨", "128": "晴れ夜は雨", "129": "晴れ夜半から雨",
    "130": "朝の内霧後晴れ", "131": "晴れ明け方霧", "132": "晴れ朝夕くもり",
    "140": "晴れ時々雨で雷を伴う", "160": "晴れ一時雪か雨", "170": "晴れ時々雪か雨",
    "181": "晴れのち雪か雨",
    "200": "くもり", "201": "くもり時々晴れ", "202": "くもり一時雨", "203": "くもり時々雨",
    "204": "くもり一時雪", "205": "くもり時々雪", "206": "くもり一時雨か雪",
    "207": "くもり時々雨か雪", "208": "くもり一時雨か雷雨", "209": "霧",
    "210": "くもりのち時々晴れ", "211": "くもりのち晴れ", "212": "くもりのち一時雨",
    "213": "くもりのち時々雨", "214": "くもりのち雨", "215": "くもりのち一時雪",
    "216": "くもりのち時々雪", "217": "くもりのち雪", "218": "くもりのち雨か雪",
    "219": "くもりのち雨か雷雨", "224": "くもり昼頃から雨", "225": "くもり夕方から雨",
    "226": "くもり夜は雨", "227": "くもり夜半から雨", "228": "くもり昼頃から雪",
    "229": "くもり夕方から雪", "230": "くもり夜は雪", "240": "くもり時々雨で雷を伴う",
    "260": "くもり一時雪か雨", "270": "くもり時々雪か雨", "281": "くもりのち雪か雨",
    "300": "雨", "301": "雨時々晴れ", "302": "雨時々止む", "303": "雨時々雪",
    "304": "雨か雪", "306": "大雨", "308": "雨で暴風を伴う", "309": "雨一時雪",
    "311": "雨のち晴れ", "313": "雨のちくもり", "314": "雨のち時々雪", "315": "雨のち雪",
    "316": "雨か雪のち晴れ", "317": "雨か雪のちくもり", "328": "雨一時強く降る",
    "329": "雨一時みぞれ", "340": "雪か雨", "350": "雨で雷を伴う",
    "400": "雪", "401": "雪時々晴れ", "402": "雪時々止む", "403": "雪時々雨",
    "405": "大雪", "406": "風雪強い", "407": "暴風雪", "409": "雪一時雨",
    "411": "雪のち晴れ", "413": "雪のちくもり", "414": "雪のち雨", "450": "雪で雷を伴う",
}
WEATHER_FAMILY = {"1": "晴れ系", "2": "くもり系", "3": "雨系", "4": "雪系"}
WEATHER_ICON = {"1": "☀️", "2": "☁️", "3": "🌧️", "4": "❄️"}


def fetch_json(url):
    """URLからJSONを取得して返す(通信待ちが発生するのでスレッドで呼ぶ)"""
    req = urllib.request.Request(url, headers={"User-Agent": "flet-weather-app"})
    with urllib.request.urlopen(req, timeout=15) as res:
        return json.load(res)

def bind_select(dropdown, handler):          # ← ここに追加
    """Dropdownの選択イベントを、バージョンに合う名前で登録する"""
    fields = getattr(ft.Dropdown, "__dataclass_fields__", {})
    event = "on_select" if "on_select" in fields else "on_change"
    setattr(dropdown, event, handler)

def at(values, i, default=""):
    """リストの i 番目を安全に取り出す(範囲外・Noneなら default)"""
    if values is None or i >= len(values) or values[i] is None:
        return default
    return values[i]


def fmt_date(iso):
    d = datetime.fromisoformat(iso)
    return f"{d.month}/{d.day}({WEEKDAYS[d.weekday()]})"


def fmt_datetime(iso):
    return datetime.fromisoformat(iso).strftime("%Y/%m/%d %H:%M")


def weather_info(code):
    """天気コードから (アイコン, 天気名) を返す"""
    if not code:
        return "—", "—"
    icon = WEATHER_ICON.get(code[:1], "❔")
    text = WEATHER_TEXT.get(code) or WEATHER_FAMILY.get(code[:1]) or f"コード{code}"
    return icon, text


def section(title, controls):
    return ft.Container(
        ft.Column(
            [ft.Text(title, size=16, weight=ft.FontWeight.BOLD, color=FONT_COLOR), *controls],
            spacing=12,
        ),
        padding=16,
        bgcolor=SURFACE,
        border=ft.Border.all(1, ft.Colors.GREY_300),
        border_radius=8,
    )

def day_card(date_text, code, pop, tmin, tmax):
    icon, label = weather_info(code)
    return ft.Container(
        ft.Column(
            [
                ft.Text(date_text, size=13, weight=ft.FontWeight.BOLD, color=FONT_COLOR),
                ft.Text(icon, size=34),
                ft.Text(label, size=12, text_align=ft.TextAlign.CENTER, color=FONT_COLOR),
                ft.Text(f"降水 {pop}%" if pop != "" else "降水 --", size=12, color=ft.Colors.GREY_700),
                ft.Row(
                    [
                        ft.Text(f"{tmin}℃" if tmin != "" else "--", size=13, color=ft.Colors.BLUE_700),
                        ft.Text("/", size=13, color=ft.Colors.GREY_600),
                        ft.Text(f"{tmax}℃" if tmax != "" else "--", size=13, color=ft.Colors.RED_700),
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=4,
                ),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=4,
        ),
        width=118,
        padding=10,
        bgcolor=BACKGROUND,
        border_radius=8,
    )


def build_weekly_blocks(weekly):
    """週間予報(JSONの2番目の要素)から、地域ごとのカード列を作る"""
    series = weekly.get("timeSeries", [])
    if not series:
        return []
    weather_ts = series[0]
    temp_ts = series[1] if len(series) > 1 else None
    dates = weather_ts.get("timeDefines", [])

    blocks = []
    for idx, area in enumerate(weather_ts.get("areas", [])):
        # 気温は観測地点ごとに別の配列。同じ順番の地点があればそれ、なければ先頭を使う
        temp_area = None
        if temp_ts and temp_ts.get("areas"):
            temp_areas = temp_ts["areas"]
            temp_area = temp_areas[idx] if idx < len(temp_areas) else temp_areas[0]

        codes = area.get("weatherCodes", [])
        pops = area.get("pops", [])
        tmins = temp_area.get("tempsMin", []) if temp_area else []
        tmaxs = temp_area.get("tempsMax", []) if temp_area else []

        cards = [
            day_card(
                fmt_date(date),
                at(codes, i),
                at(pops, i),
                at(tmins, i),
                at(tmaxs, i),
            )
            for i, date in enumerate(dates)
        ]
        title = area["area"]["name"]
        if temp_area:
            title += f"(気温: {temp_area['area']['name']})"
        blocks.append(ft.Text(title, size=14, weight=ft.FontWeight.W_500, color=FONT_COLOR))
        blocks.append(ft.Row(cards, wrap=True, spacing=12, run_spacing=12))
    return blocks


def build_short_blocks(short):
    """3日間の予報(JSONの1番目の要素)から、地域ごとの天気文を作る"""
    series = short.get("timeSeries", [])
    if not series:
        return []
    ts = series[0]
    dates = ts.get("timeDefines", [])

    blocks = []
    for area in ts.get("areas", []):
        rows = [ft.Text(area["area"]["name"], size=14, weight=ft.FontWeight.W_500, color=FONT_COLOR)]
        weathers = area.get("weathers", [])
        winds = area.get("winds", [])
        for i, date in enumerate(dates):
            weather = at(weathers, i).replace("\u3000", " ")
            wind = at(winds, i).replace("\u3000", " ")
            rows.append(ft.Text(f"{fmt_date(date)}  {weather}", size=13, color=FONT_COLOR))
            if wind:
                rows.append(ft.Text(f"風: {wind}", size=12, color=ft.Colors.GREY_700))
        blocks.append(ft.Column(rows, spacing=2))
    return blocks


def build_forecast_view(office_name, data):
    """天気予報JSON全体から、メイン部分に表示するコントロールのリストを作る"""
    short = data[0]
    controls = [
        ft.Text(f"{office_name}の天気予報", size=22, weight=ft.FontWeight.BOLD, color=FONT_COLOR),
        ft.Text(
            f"{short.get('publishingOffice', '')}  {fmt_datetime(short['reportDatetime'])} 発表",
            size=12,
            color=ft.Colors.GREY_700,
        ),
    ]
    if len(data) > 1:
        controls.append(section("週間天気予報", build_weekly_blocks(data[1])))
    controls.append(section("3日間の天気", build_short_blocks(short)))
    return controls


async def main(page: ft.Page):
    page.title="週間天気予報"
    page.window.width = 1240
    page.window.height = 760
    page.window.min_width = 840
    page.window.min_height = 540
    page.padding = 0
    page.bgcolor = BACKGROUND
    page.theme = ft.Theme(color_scheme_seed=COLOR_SCHEME, use_material3=True)

    centers = {}  # 地方
    offices = {}  # 地域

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
                    ft.Text("週間天気予報", size=20,color=ft.Colors.BLACK, weight=ft.FontWeight.BOLD, expand=True),
                ),
            ]
        ),
    )

    center_dd = ft.Dropdown(label="地方", dense=True, text_size=12, width=240)
    office_dd = ft.Dropdown(label="地域", dense=True, text_size=12, width=240)

    sidebar = ft.Container(
        ft.Column(
            [
                ft.Container(ft.Text("地域を選択", size=18, color=FONT_COLOR, weight=ft.FontWeight.BOLD)),
                center_dd,
                office_dd,
            ],
            spacing=14,
        ),
        padding=16,
        bgcolor=SURFACE,
        border=ft.Border.all(1, BORDER_COLOR),
        border_radius=8,
    )

    main_body = ft.Column([ft.ProgressRing()], spacing=16)
    main_section = ft.Container(main_body, padding=16)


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
                ft.Container(content, padding=24),
            ],
            expand=True,
            spacing=0,
            scroll=ft.ScrollMode.AUTO

        )

    )

    def set_offices(center_code):
        """選んだ地方に属する地域だけを、地域ドロップダウンに入れる"""
        children = centers[center_code].get("children", [])
        office_dd.options = [
            ft.DropdownOption(key=code, text=offices[code]["name"])
            for code in children
            if code in offices
        ]
        office_dd.value = None

    async def show_forecast(office_code):
        main_body.controls = [ft.ProgressRing()]
        page.update()
        try:
            data = await asyncio.to_thread(fetch_json, FORECAST_URL.format(code=office_code))
            if office_dd.value != office_code:  # 取得中に別の地域へ切り替えられていたら捨てる
                return
            main_body.controls = build_forecast_view(offices[office_code]["name"], data)
        except Exception as ex:
            main_body.controls = [
                ft.Text(f"天気情報の取得に失敗しました: {ex}", color=ft.Colors.RED_700)
            ]
        page.update()

    def on_center_select(e):
        set_offices(center_dd.value)
        main_body.controls = [ft.Text("地域を選択してください", color=ft.Colors.GREY_700)]
        page.update()

    async def on_office_select(e):
        if office_dd.value:
            await show_forecast(office_dd.value)

    bind_select(center_dd, on_center_select)
    bind_select(office_dd, on_office_select)
    # ---------- 地域リストの取得 ----------
    try:
        area = await asyncio.to_thread(fetch_json, AREA_URL)
    except Exception as ex:
        main_body.controls = [ft.Text(f"地域リストの取得に失敗しました: {ex}", color=ft.Colors.RED_700)]
        page.update()
        return

    centers.update(area["centers"])
    offices.update(area["offices"])
    center_dd.options = [
        ft.DropdownOption(key=code, text=c["name"]) for code, c in centers.items()
    ]

    # 起動時は DEFAULT_OFFICE(東京都)を選んで表示する
    default_center = next(
        (code for code, c in centers.items() if DEFAULT_OFFICE in c.get("children", [])),
        None,
    )
    if default_center:
        center_dd.value = default_center
        set_offices(default_center)
        office_dd.value = DEFAULT_OFFICE
        page.update()
        await show_forecast(DEFAULT_OFFICE)
    else:
        main_body.controls = [ft.Text("地域を選択してください", color=ft.Colors.GREY_700)]
        page.update()

if __name__ == "__main__":
   ft.run(main)
