import threading
import time
import requests
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput

# ডার্ক থিম ব্যাকগ্রাউন্ড
Window.clearcolor = (0.06, 0.08, 0.12, 1)


API_ENDPOINTS = [
    {"name": "API-1", "url": "https://httpbin.org/post"},
    {"name": "API-2", "url": "https://postman-echo.com/post"},
    {"name": "API-3", "url": "https://httpbin.org/anything"},
]


class CardBox(BoxLayout):
    def __init__(self, bg_color=(0.11, 0.14, 0.20, 1), radius=16, **kwargs):
        super().__init__(**kwargs)
        self.bg_color = bg_color
        self.radius = radius
        with self.canvas.before:
            self._color = Color(*self.bg_color)
            self._rect = RoundedRectangle(
                pos=self.pos, size=self.size, radius=[dp(self.radius)]
            )
        self.bind(pos=self._update_rect, size=self._update_rect)

    def _update_rect(self, *_args):
        self._rect.pos = self.pos
        self._rect.size = self.size


class HayatoBomberUI(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(
            orientation="vertical",
            padding=dp(16),
            spacing=dp(12),
            **kwargs,
        )

        self.is_running = False
        self.stop_event = threading.Event()
        self.sent_count = 0
        self.active_apis = 0

        # হেডার কার্ড: হায়াতো বোম্বার
        header_card = CardBox(
            orientation="vertical",
            bg_color=(0.13, 0.16, 0.24, 1),
            radius=18,
            padding=dp(16),
            spacing=dp(4),
            size_hint_y=None,
            height=dp(92),
        )
        title_label = Label(
            text="হায়াতো বোম্বার",
            font_size=dp(26),
            bold=True,
            color=(0.98, 0.99, 1, 1),
            halign="center",
            valign="middle",
        )
        title_label.bind(size=title_label.setter("text_size"))

        sub_label = Label(
            text="Python Kivy Control Panel",
            font_size=dp(12),
            color=(0.58, 0.66, 0.80, 1),
            halign="center",
            valign="middle",
        )
        sub_label.bind(size=sub_label.setter("text_size"))

        header_card.add_widget(title_label)
        header_card.add_widget(sub_label)
        self.add_widget(header_card)

        # ইনপুট কার্ড: এন্টার টার্গেট & এন্টার অ্যামাউন্ট টু রান
        input_card = CardBox(
            orientation="vertical",
            bg_color=(0.10, 0.13, 0.19, 1),
            radius=16,
            padding=dp(14),
            spacing=dp(10),
            size_hint_y=None,
            height=dp(195),
        )

        target_title = Label(
            text="এন্টার টার্গেট",
            font_size=dp(14),
            bold=True,
            color=(0.88, 0.92, 0.98, 1),
            halign="left",
            valign="middle",
            size_hint_y=None,
            height=dp(22),
        )
        target_title.bind(size=target_title.setter("text_size"))

        self.target_input = TextInput(
            hint_text="টার্গেট নম্বর বা আইডি লিখুন...",
            multiline=False,
            font_size=dp(15),
            padding=[dp(12), dp(10)],
            background_normal="",
            background_active="",
            background_color=(0.16, 0.20, 0.28, 1),
            foreground_color=(1, 1, 1, 1),
            hint_text_color=(0.55, 0.62, 0.75, 1),
            size_hint_y=None,
            height=dp(44),
        )

        amount_title = Label(
            text="এন্টার অ্যামাউন্ট টু রান",
            font_size=dp(14),
            bold=True,
            color=(0.88, 0.92, 0.98, 1),
            halign="left",
            valign="middle",
            size_hint_y=None,
            height=dp(22),
        )
        amount_title.bind(size=amount_title.setter("text_size"))

        self.amount_input = TextInput(
            hint_text="কতবার চালাতে চান (যেমন: 10)",
            multiline=False,
            input_filter="int",
            font_size=dp(15),
            padding=[dp(12), dp(10)],
            background_normal="",
            background_active="",
            background_color=(0.16, 0.20, 0.28, 1),
            foreground_color=(1, 1, 1, 1),
            hint_text_color=(0.55, 0.62, 0.75, 1),
            size_hint_y=None,
            height=dp(44),
        )

        input_card.add_widget(target_title)
        input_card.add_widget(self.target_input)
        input_card.add_widget(amount_title)
        input_card.add_widget(self.amount_input)
        self.add_widget(input_card)

        # রান ও স্টপ বাটন
        btn_row = BoxLayout(
            orientation="horizontal",
            spacing=dp(12),
            size_hint_y=None,
            height=dp(52),
        )

        self.run_btn = Button(
            text="রান",
            font_size=dp(17),
            bold=True,
            background_normal="",
            background_color=(0.11, 0.68, 0.38, 1),
            color=(1, 1, 1, 1),
        )
        self.run_btn.bind(on_press=self.start_process)

        self.stop_btn = Button(
            text="স্টপ",
            font_size=dp(17),
            bold=True,
            background_normal="",
            background_color=(0.82, 0.22, 0.26, 1),
            color=(1, 1, 1, 1),
            disabled=True,
        )
        self.stop_btn.bind(on_press=self.stop_process)

        btn_row.add_widget(self.run_btn)
        btn_row.add_widget(self.stop_btn)
        self.add_widget(btn_row)

        # লাইভ স্ট্যাটাস কার্ড: API Working & পাঠানো সংখ্যা
        status_card = CardBox(
            orientation="vertical",
            bg_color=(0.10, 0.13, 0.19, 1),
            radius=16,
            padding=dp(14),
            spacing=dp(8),
            size_hint_y=None,
            height=dp(140),
        )

        self.api_status_label = Label(
            text="API Status: Idle (0 API Working)",
            font_size=dp(15),
            bold=True,
            color=(0.95, 0.78, 0.25, 1),
            halign="left",
            valign="middle",
        )
        self.api_status_label.bind(size=self.api_status_label.setter("text_size"))

        self.count_label = Label(
            text="পাঠানো হয়েছে: 0",
            font_size=dp(18),
            bold=True,
            color=(0.35, 0.90, 0.60, 1),
            halign="left",
            valign="middle",
        )
        self.count_label.bind(size=self.count_label.setter("text_size"))

        self.info_label = Label(
            text="স্ট্যাটাস: প্রস্তুত",
            font_size=dp(13),
            color=(0.72, 0.78, 0.90, 1),
            halign="left",
            valign="middle",
        )
        self.info_label.bind(size=self.info_label.setter("text_size"))

        status_card.add_widget(self.api_status_label)
        status_card.add_widget(self.count_label)
        status_card.add_widget(self.info_label)
        self.add_widget(status_card)

        self.add_widget(Label())

    def start_process(self, _instance):
        if self.is_running:
            return

        target = self.target_input.text.strip()
        amount_text = self.amount_input.text.strip()

        if not target:
            self.info_label.text = "স্ট্যাটাস: অনুগ্রহ করে টার্গেট লিখুন!"
            self.info_label.color = (1, 0.45, 0.45, 1)
            return

        try:
            amount = int(amount_text)
            if amount <= 0:
                raise ValueError
        except ValueError:
            self.info_label.text = "স্ট্যাটাস: সঠিক অ্যামাউন্ট লিখুন (যেমন 10)!"
            self.info_label.color = (1, 0.45, 0.45, 1)
            return

        self.is_running = True
        self.stop_event.clear()
        self.sent_count = 0
        self.active_apis = len(API_ENDPOINTS)

        self.run_btn.disabled = True
        self.stop_btn.disabled = False
        self.info_label.color = (0.72, 0.78, 0.90, 1)
        self._refresh_ui(running=True, note="স্ট্যাটাস: রান চলছে...")

        threading.Thread(
            target=self._worker_loop, args=(target, amount), daemon=True
        ).start()

    def stop_process(self, _instance):
        if not self.is_running:
            return
        self.stop_event.set()
        self.active_apis = 0
        self.info_label.text = "স্ট্যাটাস: স্টপ করা হচ্ছে..."

    def _worker_loop(self, target, amount):
        total_apis = len(API_ENDPOINTS)
        for i in range(1, amount + 1):
            if self.stop_event.is_set():
                break

            api = API_ENDPOINTS[(i - 1) % total_apis]
            try:
                requests.post(
                    api["url"],
                    json={"target": target, "index": i},
                    timeout=5,
                )
            except Exception:
                pass

            if self.stop_event.is_set():
                break

            self.sent_count = i
            self.active_apis = total_apis
            Clock.schedule_once(
                lambda _dt, idx=i, total=amount, api_name=api["name"]: self._refresh_ui(
                    running=True,
                    note=f"স্ট্যাটাস: {api_name} দিয়ে পাঠানো হচ্ছে ({idx}/{total})",
                ),
                0,
            )
            time.sleep(0.35)

        stopped = self.stop_event.is_set()
        self.is_running = False
        self.active_apis = 0

        final_note = (
            f"স্ট্যাটাস: স্টপ হয়েছে। মোট {self.sent_count} টি পাঠানো হয়েছে।"
            if stopped
            else f"স্ট্যাটাস: সম্পন্ন হয়েছে। মোট {self.sent_count} টি পাঠানো হয়েছে।"
        )
        Clock.schedule_once(
            lambda _dt, msg=final_note: self._finish_ui(msg),
            0,
        )

    def _refresh_ui(self, running=True, note=""):
        if running:
            self.api_status_label.text = (
                f"API Running: {self.active_apis} টি API Working"
            )
            self.api_status_label.color = (0.25, 0.92, 0.58, 1)
        else:
            self.api_status_label.text = "API Status: Stopped (0 API Working)"
            self.api_status_label.color = (0.98, 0.45, 0.45, 1)

        self.count_label.text = f"পাঠানো হয়েছে: {self.sent_count}"
        if note:
            self.info_label.text = note

    def _finish_ui(self, final_note):
        self.run_btn.disabled = False
        self.stop_btn.disabled = True
        self._refresh_ui(running=False, note=final_note)


class HayatoBomberApp(App):
    def build(self):
        self.title = "হায়াতো বোম্বার"
        return HayatoBomberUI()


if __name__ == "__main__":
    HayatoBomberApp().run()
