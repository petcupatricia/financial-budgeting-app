import json
import os
import platform
import random
from math import cos, sin, radians
from datetime import datetime, date
from ai_coach import AIFinancialCoach

from kivy.app import App
from kivy.clock import Clock
from kivy.core.text import Label as CoreLabel
from kivy.core.text import LabelBase
from kivy.core.window import Window
from kivy.graphics import Color, RoundedRectangle, Ellipse, Line, Rectangle
from kivy.metrics import dp
from kivy.properties import NumericProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget

BASE_DIR = os.path.dirname(__file__)
SCORE_FILE = os.path.join(BASE_DIR, "scoreboard.json")
HISTORY_FILE = os.path.join(BASE_DIR, "history.json")
SETTINGS_FILE = os.path.join(BASE_DIR, "settings.json")

EMOJI_FONT = None
if platform.system() == "Windows":
    for fp in [
        r"C:\Windows\Fonts\seguiemj.ttf",
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arial.ttf",
    ]:
        if os.path.exists(fp):
            EMOJI_FONT = fp
            break

if EMOJI_FONT:
    try:
        LabelBase.register(name="AppEmojiFont", fn_regular=EMOJI_FONT)
    except Exception:
        EMOJI_FONT = None


def label_kwargs():
    return {"font_name": "AppEmojiFont"} if EMOJI_FONT else {}


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def money_ro(v: float) -> str:
    s = f"{v:,.2f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


class Theme:
    BG = (248 / 255, 238 / 255, 245 / 255, 1)
    CARD = (1, 1, 1, 1)
    BORDER = (243 / 255, 182 / 255, 211 / 255, 1)
    TEXT = (47 / 255, 58 / 255, 74 / 255, 1)
    MUTED = (122 / 255, 133 / 255, 148 / 255, 1)

    PRIMARY = (233 / 255, 95 / 255, 158 / 255, 1)
    PRIMARY_DARK = (219 / 255, 78 / 255, 144 / 255, 1)
    SOFT = (252 / 255, 241 / 255, 247 / 255, 1)
    HERO = (1, 0.95, 0.98, 1)

    PINK = (245 / 255, 108 / 255, 141 / 255, 1)
    YELLOW = (242 / 255, 218 / 255, 123 / 255, 1)
    GREEN = (132 / 255, 221 / 255, 168 / 255, 1)

    ACH_PINK = (1.0, 0.89, 0.94, 1)
    ACH_YELLOW = (1.0, 0.96, 0.81, 1)
    ACH_GREEN = (0.88, 0.98, 0.91, 1)
    ACH_PURPLE = (0.95, 0.90, 1.0, 1)


class Card(BoxLayout):
    def __init__(self, bg_color=None, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "vertical"
        self.padding = dp(14)
        self.spacing = dp(8)
        self.bg_color = bg_color or Theme.CARD

        with self.canvas.before:
            Color(*self.bg_color)
            self._bg = RoundedRectangle(radius=[dp(24)], pos=self.pos, size=self.size)
            Color(*Theme.BORDER)
            # FIX: Use pos/size directly; _update will correct it after layout
            self._border = Line(
                rounded_rectangle=[self.x, self.y, self.width, self.height, dp(24)],
                width=1.1,
            )

        self.bind(pos=self._update, size=self._update)

    def _update(self, *_):
        self._bg.pos = self.pos
        self._bg.size = self.size
        self._border.rounded_rectangle = [self.x, self.y, self.width, self.height, dp(24)]


class PigIcon(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.bind(pos=self._draw, size=self._draw)

    def _draw(self, *_):
        self.canvas.clear()
        x, y = self.x, self.y
        w, h = self.width, self.height
        cx, cy = x + w / 2, y + h / 2
        s = min(w, h) * 0.42

        with self.canvas:
            Color(1, 0.89, 0.95, 1)
            Ellipse(pos=(cx - s * 1.4, cy - s * 1.4), size=(s * 2.8, s * 2.8))

            Color(1, 0.91, 0.96, 1)
            Ellipse(pos=(cx - s * 1.1, cy - s * 0.9), size=(s * 2.2, s * 1.9))
            Color(*Theme.BORDER)
            Line(ellipse=(cx - s * 1.1, cy - s * 0.9, s * 2.2, s * 1.9), width=1.2)

            Color(1, 0.84, 0.91, 1)
            Ellipse(pos=(cx - s * 1.2, cy + s * 0.5), size=(s * 0.7, s * 0.6))
            Ellipse(pos=(cx + s * 0.5, cy + s * 0.5), size=(s * 0.7, s * 0.6))
            Color(*Theme.BORDER)
            Line(ellipse=(cx - s * 1.2, cy + s * 0.5, s * 0.7, s * 0.6), width=1.0)
            Line(ellipse=(cx + s * 0.5, cy + s * 0.5, s * 0.7, s * 0.6), width=1.0)

            Color(1, 0.77, 0.86, 1)
            Ellipse(pos=(cx - s * 0.45, cy - s * 0.25), size=(s * 0.9, s * 0.6))
            Color(*Theme.BORDER)
            Line(ellipse=(cx - s * 0.45, cy - s * 0.25, s * 0.9, s * 0.6), width=1.0)

            Color(0.84, 0.12, 0.41, 1)
            Ellipse(pos=(cx - s * 0.18, cy - s * 0.05), size=(s * 0.12, s * 0.12))
            Ellipse(pos=(cx + s * 0.06, cy - s * 0.05), size=(s * 0.12, s * 0.12))

            Color(0.07, 0.09, 0.12, 1)
            Ellipse(pos=(cx - s * 0.55, cy + s * 0.2), size=(s * 0.12, s * 0.12))
            Ellipse(pos=(cx + s * 0.43, cy + s * 0.2), size=(s * 0.12, s * 0.12))

            Color(*Theme.GREEN)
            Ellipse(pos=(cx - s * 0.95, cy + s * 0.02), size=(s * 0.22, s * 0.22))
            Color(*Theme.YELLOW)
            Ellipse(pos=(cx + s * 0.73, cy + s * 0.02), size=(s * 0.22, s * 0.22))


class AnimatedPieChart(Widget):
    display_needs = NumericProperty(0.0)
    display_wants = NumericProperty(0.0)
    display_savings = NumericProperty(0.0)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._anim_event = None
        self.bind(
            pos=self._draw,
            size=self._draw,
            display_needs=self._draw,
            display_wants=self._draw,
            display_savings=self._draw,
        )

    def set_values(self, needs, wants, savings):
        if self._anim_event:
            self._anim_event.cancel()

        steps = 16
        dn = (needs - self.display_needs) / steps
        dw = (wants - self.display_wants) / steps
        ds = (savings - self.display_savings) / steps
        counter = {"step": 0}

        def animate(_dt):
            if counter["step"] >= steps:
                self.display_needs = needs
                self.display_wants = wants
                self.display_savings = savings
                # FIX: Don't call self._draw() manually here — property bindings
                # already trigger it automatically when display_* values change.
                return False
            self.display_needs += dn
            self.display_wants += dw
            self.display_savings += ds
            counter["step"] += 1
            # FIX: Removed manual self._draw() call — property bindings handle it.
            return True

        self._anim_event = Clock.schedule_interval(animate, 1 / 60)

    def _draw(self, *_):
        self.canvas.clear()
        total = max(0.0, self.display_needs) + max(0.0, self.display_wants) + max(0.0, self.display_savings)
        if total <= 0:
            return

        cx, cy = self.center_x, self.center_y
        r = min(self.width, self.height) * 0.27
        x = cx - r
        y = cy - r

        parts = [
            (self.display_needs, Theme.PINK),
            (self.display_wants, Theme.YELLOW),
            (self.display_savings, Theme.GREEN),
        ]

        with self.canvas:
            start = 0
            mids = []

            for value, color in parts:
                value = max(0.0, value)
                if value <= 0:
                    continue
                sweep = (value / total) * 360
                Color(*color)
                Ellipse(pos=(x, y), size=(2 * r, 2 * r), angle_start=start, angle_end=start + sweep)
                mids.append((start + sweep / 2, value / total * 100))
                start += sweep

            Color(*Theme.CARD)
            inner_r = r * 0.50
            Ellipse(pos=(cx - inner_r, cy - inner_r), size=(2 * inner_r, 2 * inner_r))

        self._draw_text(f"{int(round(total))}", cx, cy, dp(12), True, Theme.TEXT)

        for angle_deg, pct in mids:
            angle = radians(angle_deg)
            lx = cx + cos(angle) * (r + dp(18))
            ly = cy + sin(angle) * (r + dp(18))
            self._draw_text(f"{pct:.0f}%", lx, ly, dp(11), True, Theme.TEXT)

    def _draw_text(self, text, x, y, font_size, bold, color):
        label = CoreLabel(text=text, font_size=font_size, bold=bold, color=color)
        label.refresh()
        texture = label.texture
        with self.canvas:
            Color(*color)
            Rectangle(texture=texture, pos=(x - texture.size[0] / 2, y - texture.size[1] / 2), size=texture.size)


class StackedBar(Widget):
    needs = NumericProperty(0.0)
    wants = NumericProperty(0.0)
    savings = NumericProperty(0.0)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.bind(pos=self._draw, size=self._draw, needs=self._draw, wants=self._draw, savings=self._draw)

    def _draw(self, *_):
        self.canvas.clear()
        total = max(0.0, self.needs) + max(0.0, self.wants) + max(0.0, self.savings)
        x, y = self.x, self.y
        w, h = self.width, self.height

        with self.canvas:
            Color(*Theme.SOFT)
            RoundedRectangle(pos=(x, y), size=(w, h), radius=[dp(14)])

            if total <= 0:
                return

            nw = (self.needs / total) * w
            ww = (self.wants / total) * w
            sw = (self.savings / total) * w

            Color(*Theme.PINK)
            RoundedRectangle(pos=(x, y), size=(nw, h), radius=[dp(14)])
            Color(*Theme.YELLOW)
            RoundedRectangle(pos=(x + nw, y), size=(ww, h), radius=[0])
            Color(*Theme.GREEN)
            RoundedRectangle(pos=(x + nw + ww, y), size=(sw, h), radius=[dp(14)])


class PiggyModel:
    def __init__(self):
        self.goal = 500.0
        self.total = 0.0
        self.needs = 0.0
        self.wants = 0.0
        self.savings = 0.0
        self.lang = "EN"
        self.locked = False
        self.parent_password = "1234"
        self.streak = 0
        self.last_save_date = ""
        self.daily_challenge = 20.0
        self.last_method = "standard"

    def add_amount(self, amount, method="standard"):
        self.total += amount
        self.needs += amount * 0.50
        self.wants += amount * 0.30
        self.savings += amount * 0.20
        self.last_method = method
        # FIX: update_streak before save so all data is consistent when saved
        self.update_streak()
        self.save()

    def update_streak(self):
        today = date.today().isoformat()
        if self.last_save_date == "":
            self.streak = 1
            self.last_save_date = today
            return

        last = datetime.fromisoformat(self.last_save_date).date()
        diff = (date.today() - last).days

        if diff == 0:
            return
        if diff == 1:
            self.streak += 1
        else:
            self.streak = 1
        self.last_save_date = today

    def save(self):
        with open(SCORE_FILE, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "goal": self.goal,
                    "total": self.total,
                    "needs": self.needs,
                    "wants": self.wants,
                    "savings": self.savings,
                    "lang": self.lang,
                    "locked": self.locked,
                    "streak": self.streak,
                    "last_save_date": self.last_save_date,
                    "daily_challenge": self.daily_challenge,
                    "last_method": self.last_method,
                },
                f,
                indent=2,
            )

    def load(self):
        if not os.path.exists(SCORE_FILE):
            return
        try:
            with open(SCORE_FILE, "r", encoding="utf-8") as f:
                d = json.load(f)
            self.goal = float(d.get("goal", 500))
            self.total = float(d.get("total", 0))
            self.needs = float(d.get("needs", 0))
            self.wants = float(d.get("wants", 0))
            self.savings = float(d.get("savings", 0))
            self.lang = d.get("lang", "EN")
            self.locked = bool(d.get("locked", False))
            self.streak = int(d.get("streak", 0))
            self.last_save_date = d.get("last_save_date", "")
            self.daily_challenge = float(d.get("daily_challenge", 20))
            self.last_method = d.get("last_method", "standard")
        except Exception:
            pass

    def save_settings(self):
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump({"locked": self.locked, "lang": self.lang}, f, indent=2)

    def load_settings(self):
        if not os.path.exists(SETTINGS_FILE):
            return
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                d = json.load(f)
            self.locked = bool(d.get("locked", False))
            self.lang = d.get("lang", "EN")
        except Exception:
            pass

    def log_history(self, action, value, desc):
        history = []
        if os.path.exists(HISTORY_FILE):
            try:
                with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                    history = json.load(f)
                if not isinstance(history, list):
                    history = []
            except Exception:
                history = []

        history.append(
            {
                "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "action": action,
                "value": value,
                "desc": desc,
            }
        )

        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(history[-300:], f, indent=2)


class BottomNav(BoxLayout):
    def __init__(self, manager, active="home", **kwargs):
        super().__init__(**kwargs)
        self.orientation = "horizontal"
        self.size_hint = (1, None)
        self.height = dp(58)
        self.spacing = dp(10)
        self.manager_ref = manager
        self.active = active
        # FIX: Don't call rebuild() here — manager_ref may be None at this point.
        # rebuild() is called in on_pre_enter() once the screen is active.

    def rebuild(self):
        self.clear_widgets()
        self.add_widget(self.make_btn("Home", "home"))
        self.add_widget(self.make_btn("History", "history"))
        self.add_widget(self.make_btn("Settings", "settings"))

    def make_btn(self, text, screen_name):
        bg = Theme.PRIMARY if screen_name == self.active else Theme.SOFT
        fg = (1, 1, 1, 1) if screen_name == self.active else Theme.TEXT
        btn = Button(text=text, background_normal="", background_color=bg, color=fg, bold=True)
        btn.bind(on_release=lambda *_, sn=screen_name: setattr(self.manager_ref, "current", sn))
        return btn


class HomeScreen(Screen):
    def __init__(self, model, ai, **kwargs):
        super().__init__(**kwargs)

        self.model = model
        self.ai = ai
        outer = FloatLayout()
        self.add_widget(outer)

        root = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(10))
        outer.add_widget(root)

        scroll = ScrollView(do_scroll_x=False, bar_width=dp(4))
        root.add_widget(scroll)

        content = BoxLayout(
            orientation="vertical",
            padding=(0, dp(4), 0, dp(90)),
            spacing=dp(10),
            size_hint_y=None,
        )
        content.bind(minimum_height=content.setter("height"))
        scroll.add_widget(content)

        hero = Card(bg_color=Theme.HERO, size_hint=(1, None), height=dp(118))
        hero_row = BoxLayout(orientation="horizontal", spacing=dp(10))
        hero_row.add_widget(PigIcon(size_hint=(None, None), size=(dp(58), dp(58))))
        hero_text = BoxLayout(orientation="vertical", spacing=dp(2))
        self.hero_title = Label(text="[b]Piggy Bank Pro[/b]", markup=True, color=Theme.TEXT, font_size="20sp", **label_kwargs())
        self.hero_sub = Label(text="Clean fintech-style 50/30/20 budgeting", color=Theme.MUTED, font_size="11sp", **label_kwargs())
        hero_text.add_widget(self.hero_title)
        hero_text.add_widget(self.hero_sub)
        hero_row.add_widget(hero_text)
        hero.add_widget(hero_row)
        content.add_widget(hero)

        summary = GridLayout(cols=2, spacing=dp(8), size_hint=(1, None), height=dp(118))

        total_card = Card()
        total_card.add_widget(Label(text="TOTAL SAVED", color=Theme.MUTED, font_size="11sp", **label_kwargs()))
        self.total_value = Label(text="", color=Theme.TEXT, font_size="28sp", bold=True, **label_kwargs())
        total_card.add_widget(self.total_value)

        method_card = Card()
        method_card.add_widget(Label(text="LAST DEPOSIT", color=Theme.MUTED, font_size="11sp", **label_kwargs()))
        self.method_value = Label(text="", color=Theme.TEXT, font_size="22sp", bold=True, **label_kwargs())
        method_card.add_widget(self.method_value)

        summary.add_widget(total_card)
        summary.add_widget(method_card)
        content.add_widget(summary)

        stats = GridLayout(cols=2, spacing=dp(8), size_hint=(1, None), height=dp(118))

        streak = Card(bg_color=Theme.ACH_YELLOW)
        streak.add_widget(Label(text="[b]Daily Streak[/b]  🔥", markup=True, color=Theme.TEXT, font_size="12sp", **label_kwargs()))
        self.streak_value = Label(text="", color=Theme.TEXT, font_size="22sp", bold=True, **label_kwargs())
        streak.add_widget(self.streak_value)

        challenge = Card(bg_color=Theme.ACH_GREEN)
        challenge.add_widget(Label(text="[b]Daily Challenge[/b]  🎯", markup=True, color=Theme.TEXT, font_size="12sp", **label_kwargs()))
        self.challenge_value = Label(text="", color=Theme.TEXT, font_size="16sp", bold=True, **label_kwargs())
        challenge.add_widget(self.challenge_value)

        stats.add_widget(streak)
        stats.add_widget(challenge)
        content.add_widget(stats)

        goal_card = Card(size_hint=(1, None), height=dp(150))
        goal_card.add_widget(Label(text="[b]Goal[/b]", markup=True, color=Theme.TEXT, font_size="13sp", **label_kwargs()))

        row_goal = BoxLayout(orientation="horizontal", size_hint=(1, None), height=dp(46), spacing=dp(8))
        self.goal_in = TextInput(text=str(int(self.model.goal)), multiline=False)
        set_goal = Button(text="Set Goal", background_normal="", background_color=Theme.PRIMARY, color=(1, 1, 1, 1), bold=True)
        set_goal.bind(on_release=lambda *_: self.set_goal())
        row_goal.add_widget(self.goal_in)
        row_goal.add_widget(set_goal)
        goal_card.add_widget(row_goal)

        self.progress_text = Label(text="", color=Theme.TEXT, font_size="11sp", **label_kwargs())
        goal_card.add_widget(self.progress_text)
        content.add_widget(goal_card)

        add_card = Card(size_hint=(1, None), height=dp(286))
        add_card.add_widget(Label(text="[b]Add money[/b]", markup=True, color=Theme.TEXT, font_size="13sp", **label_kwargs()))
        self.amount_in = TextInput(hint_text="Amount", multiline=False, size_hint=(1, None), height=dp(44))
        self.desc_in = TextInput(hint_text="Description (optional)", multiline=False, size_hint=(1, None), height=dp(44))
        add_card.add_widget(self.amount_in)
        add_card.add_widget(self.desc_in)

        primary = Button(text="Save to piggy", background_normal="", background_color=Theme.PRIMARY, color=(1, 1, 1, 1), bold=True, size_hint=(1, None), height=dp(46))
        primary.bind(on_release=lambda *_: self.add_custom_method("standard"))
        add_card.add_widget(primary)
        withdraw_btn = Button(
        text="Withdraw Money",
        background_normal="",
        background_color=(0.85, 0.25, 0.25, 1),   # red
        color=(1, 1, 1, 1),
        bold=True,
        size_hint=(1, None),
        height=dp(46)
)

        withdraw_btn.bind(on_release=lambda *_: self.withdraw_money())
        add_card.add_widget(withdraw_btn)
        deposits = GridLayout(cols=2, size_hint=(1, None), height=dp(100), spacing=dp(8))

        # FIX: Capture loop variables explicitly to avoid late-binding closure bug.
        # Previously all lambdas would reference the last value of the loop variable.
        quick_buttons = [
            ("+10", 10, "standard"),
            ("+20", 20, "standard"),
            ("Cash Deposit", None, "cash"),
            ("Card Deposit", None, "card"),
        ]
        for text, amt, method in quick_buttons:
            b = Button(text=text, background_normal="", background_color=Theme.SOFT, color=Theme.TEXT, bold=True)
            if amt is not None:
                b.bind(on_release=lambda _, a=amt, m=method: self.add_amount(a, m))
            else:
                b.bind(on_release=lambda _, m=method: self.add_custom_method(m))
            deposits.add_widget(b)

        add_card.add_widget(deposits)
        content.add_widget(add_card)
        # ---------------- AI Financial Coach ----------------

        ai_card = Card(size_hint=(1, None), height=dp(180))

        title = Label(
            text="[b]🤖 AI Financial Coach[/b]",
            markup=True,
            color=Theme.TEXT,
            font_size="13sp",
            **label_kwargs()
        )
        ai_card.add_widget(title)

        self.ai_label = Label(
            text="Analyzing your budget...",
            color=Theme.TEXT,
            font_size="12sp",
            halign="left",
            valign="top",
            **label_kwargs()
        )
        self.ai_label.bind(
            width=lambda instance, value: setattr(instance, "text_size", (value - dp(20), None))
        )

        ai_card.add_widget(self.ai_label)
        content.add_widget(ai_card)

        dash = Card(size_hint=(1, None), height=dp(470))
        dash.add_widget(Label(text="[b]Dashboard[/b]", markup=True, color=Theme.TEXT, font_size="13sp", **label_kwargs()))
        dash.add_widget(Label(text="50% Needs • 30% Wants • 20% Savings", color=Theme.MUTED, font_size="11sp", **label_kwargs()))

        self.bar_info = Label(text="", color=Theme.TEXT, font_size="11sp", **label_kwargs())
        dash.add_widget(self.bar_info)

        self.stacked = StackedBar(size_hint=(1, None), height=dp(20))
        dash.add_widget(self.stacked)

        legend = GridLayout(cols=3, size_hint=(1, None), height=dp(28), spacing=dp(8))
        legend.add_widget(self.legend_item("Needs", Theme.PINK))
        legend.add_widget(self.legend_item("Wants", Theme.YELLOW))
        legend.add_widget(self.legend_item("Savings", Theme.GREEN))
        dash.add_widget(legend)

        pies = GridLayout(cols=2, spacing=dp(8), size_hint=(1, None), height=dp(290))

        actual = Card()
        actual.add_widget(Label(text="[b]ACTUAL[/b]", markup=True, color=Theme.TEXT, font_size="11sp", **label_kwargs()))
        self.pie_actual = AnimatedPieChart(size_hint=(1, None), height=dp(180))
        actual.add_widget(self.pie_actual)
        self.actual_pct = Label(text="", color=Theme.TEXT, font_size="12sp", bold=True, **label_kwargs())
        actual.add_widget(self.actual_pct)

        target = Card()
        target.add_widget(Label(text="[b]TARGET[/b]", markup=True, color=Theme.TEXT, font_size="11sp", **label_kwargs()))
        self.pie_target = AnimatedPieChart(size_hint=(1, None), height=dp(180))
        target.add_widget(self.pie_target)
        self.target_pct = Label(text="", color=Theme.TEXT, font_size="12sp", bold=True, **label_kwargs())
        target.add_widget(self.target_pct)

        pies.add_widget(actual)
        pies.add_widget(target)
        dash.add_widget(pies)
        content.add_widget(dash)

        ach_card = Card(size_hint=(1, None), height=dp(220))
        ach_card.add_widget(Label(text="[b]Achievements[/b]  🏆", markup=True, color=Theme.TEXT, font_size="13sp", **label_kwargs()))
        self.ach_grid = GridLayout(cols=2, spacing=dp(8), size_hint_y=None)
        self.ach_grid.bind(minimum_height=self.ach_grid.setter("height"))
        ach_card.add_widget(self.ach_grid)
        content.add_widget(ach_card)

        self.nav = BottomNav(None, active="home")
        root.add_widget(self.nav)

        self.refresh()

    def on_pre_enter(self, *args):
        self.nav.manager_ref = self.manager
        self.nav.active = "home"
        self.nav.rebuild()
        self.refresh()

    def legend_item(self, text, color):
        row = BoxLayout(orientation="horizontal", spacing=dp(5))
        sw = Widget(size_hint=(None, None), size=(dp(12), dp(12)))
        with sw.canvas:
            Color(*color)
            RoundedRectangle(pos=sw.pos, size=sw.size, radius=[dp(3)])
        sw.bind(pos=lambda *_, w=sw, c=color: self._redraw_sw(w, c), size=lambda *_, w=sw, c=color: self._redraw_sw(w, c))
        row.add_widget(sw)
        row.add_widget(Label(text=text, color=Theme.TEXT, font_size="10sp", **label_kwargs()))
        return row

    def _redraw_sw(self, sw, color):
        sw.canvas.clear()
        with sw.canvas:
            Color(*color)
            RoundedRectangle(pos=sw.pos, size=sw.size, radius=[dp(3)])

    def popup(self, title, msg):
        box = BoxLayout(orientation="vertical", padding=dp(14), spacing=dp(10))
        box.add_widget(Label(text=msg, color=Theme.TEXT, **label_kwargs()))
        btn = Button(text="OK", size_hint=(1, None), height=dp(42), background_normal="", background_color=Theme.PRIMARY, color=(1, 1, 1, 1), bold=True)
        pop = Popup(title=title, content=box, size_hint=(0.85, None), height=dp(220))
        btn.bind(on_release=pop.dismiss)
        box.add_widget(btn)
        pop.open()

    def add_amount(self, amount, method):
        if self.model.locked:
            self.popup("Locked", "Parental lock is enabled.")
            return
        self.model.add_amount(amount, method)
        self.model.log_history("ADD", amount, method)
        self.refresh()

    def add_custom_method(self, method):
        if self.model.locked:
            self.popup("Locked", "Parental lock is enabled.")
            return
        raw = self.amount_in.text.strip().replace(",", ".")
        try:
            amount = float(raw)
        except Exception:
            self.popup("Invalid", "Enter a valid amount.")
            return
        if amount <= 0:
            self.popup("Invalid", "Amount must be greater than 0.")
            return

        desc = self.desc_in.text.strip()
        history_desc = method if not desc else f"{method} | {desc}"

        self.model.add_amount(amount, method)
        self.model.log_history("ADD", amount, history_desc)
        self.amount_in.text = ""
        self.desc_in.text = ""
        self.refresh()

    def withdraw_money(self):
        if self.model.locked:
            self.popup("Locked", "Parental lock is enabled.")
            return

        raw = self.amount_in.text.strip().replace(",", ".")

        try:
            amount = float(raw)
        except ValueError:
            self.popup("Invalid", "Enter a valid amount.")
            return

        if amount <= 0:
            self.popup("Invalid", "Amount must be greater than 0.")
            return

        if amount > self.model.total:
            self.popup("Error", "Insufficient balance.")
            return

        # Update totals
        self.model.total -= amount
        self.model.needs -= amount * 0.50
        self.model.wants -= amount * 0.30
        self.model.savings -= amount * 0.20

        # Prevent negative values
        self.model.needs = max(0, self.model.needs)
        self.model.wants = max(0, self.model.wants)
        self.model.savings = max(0, self.model.savings)

        self.model.log_history("WITHDRAW", amount, "Withdrawal")

        self.amount_in.text = ""
        self.desc_in.text = ""

        self.refresh()

    def set_goal(self):
        if self.model.locked:
            self.popup("Locked", "Parental lock is enabled.")
            return
        raw = self.goal_in.text.strip().replace(",", ".")
        try:
            goal = float(raw)
        except Exception:
            self.popup("Invalid", "Enter a valid goal.")
            return
        if goal <= 0:
            self.popup("Invalid", "Goal must be greater than 0.")
            return
        self.model.goal = goal
        self.model.log_history("SET_GOAL", goal, "")
        self.refresh()

    def get_achievements(self):
        t = self.model.total
        g = self.model.goal if self.model.goal > 0 else 1
        pct = (t / g) * 100
        return [
            ("💗 First Save", t >= 1, Theme.ACH_PINK),
            ("⭐ Saved 100", t >= 100, Theme.ACH_YELLOW),
            ("🎯 Halfway", pct >= 50, Theme.ACH_GREEN),
            ("🏆 Goal Reached", t >= g, Theme.ACH_PURPLE),
        ]

    def badge(self, text, unlocked, bg):
        if not unlocked:
            c = Card(size_hint=(1, None), height=dp(66))
            c.add_widget(Label(text=f"🔒  {text}", color=Theme.MUTED, font_size="11sp", **label_kwargs()))
            return c
        c = Card(size_hint=(1, None), height=dp(66), bg_color=bg)
        c.add_widget(Label(text=text, color=Theme.TEXT, font_size="11sp", bold=True, **label_kwargs()))
        return c

    def refresh(self):
        self.total_value.text = money_ro(self.model.total) + " RON"
        self.method_value.text = self.model.last_method.title()

        pct = (self.model.total / self.model.goal * 100) if self.model.goal > 0 else 0
        self.progress_text.text = (
            f"Progress: {pct:.1f}%   •   "
            f"{money_ro(self.model.total)} / {money_ro(self.model.goal)} RON"
        )

        self.streak_value.text = f"{self.model.streak} days"

        challenge_pct = clamp(
            (self.model.savings / max(self.model.daily_challenge, 1)) * 100,
            0,
            999
        )

        self.challenge_value.text = (
            f"{money_ro(self.model.savings)} / "
            f"{money_ro(self.model.daily_challenge)}\n"
            f"{challenge_pct:.0f}%"
        )

        self.bar_info.text = (
            f"Needs: {money_ro(self.model.needs)} RON   •   "
            f"Wants: {money_ro(self.model.wants)} RON   •   "
            f"Savings: {money_ro(self.model.savings)} RON"
        )

        self.stacked.needs = self.model.needs
        self.stacked.wants = self.model.wants
        self.stacked.savings = self.model.savings

        self.pie_actual.set_values(
            self.model.needs,
            self.model.wants,
            self.model.savings
        )

        self.pie_target.set_values(
            self.model.total * 0.50,
            self.model.total * 0.30,
            self.model.total * 0.20
        )

        actual_total = max(self.model.total, 1)

        self.actual_pct.text = (
            f"Needs {self.model.needs / actual_total * 100:.0f}%   |   "
            f"Wants {self.model.wants / actual_total * 100:.0f}%   |   "
            f"Savings {self.model.savings / actual_total * 100:.0f}%"
        )

        self.target_pct.text = (
            "Needs 50%   |   Wants 30%   |   Savings 20%"
        )

        self.ach_grid.clear_widgets()

        for text, unlocked, bg in self.get_achievements():
            self.ach_grid.add_widget(
                self.badge(text, unlocked, bg)
            )

        # ====================================================
        # AI FINANCIAL COACH
        # ====================================================
        advice = self.ai.analyze(
            self.model.total,
            self.model.needs,
            self.model.wants,
            self.model.savings,
            self.model.goal
        )

        self.ai_label.text = advice
        # ====================================================

        self.model.save()
class HistoryScreen(Screen):
    def __init__(self, model, **kwargs):
        super().__init__(**kwargs)
        self.model = model

        root = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(10))
        self.add_widget(root)

        scroll = ScrollView(do_scroll_x=False, bar_width=dp(4))
        root.add_widget(scroll)

        content = BoxLayout(orientation="vertical", spacing=dp(10), size_hint_y=None)
        content.bind(minimum_height=content.setter("height"))
        scroll.add_widget(content)

        content.add_widget(Label(text="[b]History[/b]  📜", markup=True, color=Theme.TEXT, font_size="18sp", size_hint=(1, None), height=dp(34), **label_kwargs()))
        self.list_box = BoxLayout(orientation="vertical", spacing=dp(8), size_hint_y=None)
        self.list_box.bind(minimum_height=self.list_box.setter("height"))
        content.add_widget(self.list_box)

        self.nav = BottomNav(None, active="history")
        root.add_widget(self.nav)

    def on_pre_enter(self, *args):
        self.nav.manager_ref = self.manager
        self.nav.active = "history"
        self.nav.rebuild()
        self.refresh()

    def refresh(self):
        self.list_box.clear_widgets()

        history = []
        if os.path.exists(HISTORY_FILE):
            try:
                with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                    history = json.load(f)
            except Exception:
                history = []

        if not history:
            self.list_box.add_widget(Label(text="No history yet.", color=Theme.MUTED, size_hint=(1, None), height=dp(30), **label_kwargs()))
            return

        for h in reversed(history[-60:]):
            card = Card(size_hint=(1, None), height=dp(78))
            card.add_widget(Label(text=h.get("time", ""), color=Theme.MUTED, font_size="10sp", **label_kwargs()))
            card.add_widget(Label(text=f"{h.get('action', '')} • {h.get('value', '')}", color=Theme.TEXT, font_size="12sp", bold=True, **label_kwargs()))
            card.add_widget(Label(text=h.get("desc", ""), color=Theme.MUTED, font_size="10sp", **label_kwargs()))
            self.list_box.add_widget(card)


class SettingsScreen(Screen):
    def __init__(self, model, **kwargs):
        super().__init__(**kwargs)
        self.model = model

        root = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(10))
        self.add_widget(root)

        scroll = ScrollView(do_scroll_x=False, bar_width=dp(4))
        root.add_widget(scroll)

        content = BoxLayout(orientation="vertical", spacing=dp(10), size_hint_y=None)
        content.bind(minimum_height=content.setter("height"))
        scroll.add_widget(content)

        content.add_widget(Label(text="[b]Settings[/b]  ⚙️", markup=True, color=Theme.TEXT, font_size="18sp", size_hint=(1, None), height=dp(34), **label_kwargs()))

        lock_card = Card(size_hint=(1, None), height=dp(180))
        lock_card.add_widget(Label(text="[b]Parental Lock[/b]", markup=True, color=Theme.TEXT, font_size="13sp", **label_kwargs()))
        self.lock_label = Label(text="", color=Theme.MUTED, font_size="11sp", **label_kwargs())
        lock_card.add_widget(self.lock_label)
        self.pass_in = TextInput(hint_text="Password (default 1234)", multiline=False, password=True, size_hint=(1, None), height=dp(44))
        lock_card.add_widget(self.pass_in)
        btn = Button(text="Toggle Lock", background_normal="", background_color=Theme.PRIMARY, color=(1, 1, 1, 1), bold=True, size_hint=(1, None), height=dp(44))
        btn.bind(on_release=lambda *_: self.toggle_lock())
        lock_card.add_widget(btn)
        content.add_widget(lock_card)

        actions = Card(size_hint=(1, None), height=dp(190))
        actions.add_widget(Label(text="[b]Actions[/b]", markup=True, color=Theme.TEXT, font_size="13sp", **label_kwargs()))

        b_save = Button(text="Save Now", background_normal="", background_color=Theme.SOFT, color=Theme.TEXT, bold=True, size_hint=(1, None), height=dp(42))
        b_reset = Button(text="Reset Totals", background_normal="", background_color=Theme.SOFT, color=Theme.TEXT, bold=True, size_hint=(1, None), height=dp(42))
        b_challenge = Button(text="New Daily Challenge", background_normal="", background_color=Theme.SOFT, color=Theme.TEXT, bold=True, size_hint=(1, None), height=dp(42))

        b_save.bind(on_release=lambda *_: self.save_now())
        b_reset.bind(on_release=lambda *_: self.reset_now())
        b_challenge.bind(on_release=lambda *_: self.new_challenge())

        actions.add_widget(b_save)
        actions.add_widget(b_reset)
        actions.add_widget(b_challenge)
        content.add_widget(actions)

        self.nav = BottomNav(None, active="settings")
        root.add_widget(self.nav)

    def on_pre_enter(self, *args):
        self.nav.manager_ref = self.manager
        self.nav.active = "settings"
        self.nav.rebuild()
        self.refresh()

    def popup(self, title, msg):
        box = BoxLayout(orientation="vertical", padding=dp(14), spacing=dp(10))
        box.add_widget(Label(text=msg, color=Theme.TEXT, **label_kwargs()))
        btn = Button(text="OK", size_hint=(1, None), height=dp(42), background_normal="", background_color=Theme.PRIMARY, color=(1, 1, 1, 1), bold=True)
        pop = Popup(title=title, content=box, size_hint=(0.85, None), height=dp(220))
        btn.bind(on_release=pop.dismiss)
        box.add_widget(btn)
        pop.open()

    def refresh(self):
        self.lock_label.text = "Locked: YES" if self.model.locked else "Locked: NO"

    def toggle_lock(self):
        pwd = self.pass_in.text.strip()
        if pwd != self.model.parent_password:
            self.popup("Wrong", "Wrong password.")
            return
        self.model.locked = not self.model.locked
        self.model.save_settings()
        self.pass_in.text = ""
        self.refresh()

    def save_now(self):
        self.model.save()
        self.popup("Saved", "Saved successfully.")

    def reset_now(self):
        if self.model.locked:
            self.popup("Locked", "Parental lock is enabled.")
            return
        self.model.total = 0
        self.model.needs = 0
        self.model.wants = 0
        self.model.savings = 0
        self.model.streak = 0
        self.model.last_save_date = ""
        self.model.last_method = "standard"
        self.model.save()
        self.manager.get_screen("home").refresh()
        self.popup("Reset", "Totals reset.")

    def new_challenge(self):
        # FIX: Generate a random new challenge amount instead of blindly
        # incrementing by 10 every press (which would grow forever).
        self.model.daily_challenge = float(random.randint(1, 10) * 10)
        self.model.save()
        self.manager.get_screen("home").refresh()
        self.popup("Challenge", f"New daily challenge: {money_ro(self.model.daily_challenge)} RON")


class PiggyBankMobileApp(App):
    def build(self):
        Window.clearcolor = Theme.BG

        model = PiggyModel()
        model.load_settings()
        model.load()

        ai = AIFinancialCoach()      # <-- ADD THIS

        sm = ScreenManager()
        sm.add_widget(HomeScreen(model, ai, name="home"))   # <-- CHANGE THIS
        sm.add_widget(HistoryScreen(model, name="history"))
        sm.add_widget(SettingsScreen(model, name="settings"))

        return sm
    def on_stop(self):
        try:
            model = self.root.get_screen("home").model
            model.save()
            model.save_settings()
        except Exception:
            pass


if __name__ == "__main__":
    PiggyBankMobileApp().run()