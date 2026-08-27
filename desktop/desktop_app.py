import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import random
from datetime import datetime

try:
    import winsound
    HAS_SOUND = True
except Exception:
    HAS_SOUND = False

SCORE_FILE = "scoreboard.json"
HISTORY_FILE = "history.json"


class Theme:
    BG = "#FCE7F3"
    PANEL = "#FFF7FB"
    PANEL2 = "#FFFFFF"
    BORDER = "#F9A8D4"
    TEXT = "#374151"
    MUTED = "#6B7280"

    PINK = "#FB7185"
    YELLOW = "#FDE68A"
    GREEN = "#86EFAC"

    BTN = "#F472B6"
    BTN_HOVER = "#FB7185"
    SHADOW = "#FBCFE8"

    NEEDS = PINK
    WANTS = YELLOW
    SAVINGS = GREEN


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def round_rect(canvas, x1, y1, x2, y2, r=14, **kwargs):
    r = min(r, (x2 - x1) / 2, (y2 - y1) / 2)
    points = [
        x1 + r, y1,
        x2 - r, y1,
        x2, y1,
        x2, y1 + r,
        x2, y2 - r,
        x2, y2,
        x2 - r, y2,
        x1 + r, y2,
        x1, y2,
        x1, y2 - r,
        x1, y1 + r,
        x1, y1
    ]
    return canvas.create_polygon(points, smooth=True, **kwargs)


class   PiggyBankApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🐷 PIGGY BANK - 50/30/20")
        self.root.geometry("1100x720")
        self.root.minsize(1100, 720)
        self.root.configure(bg=Theme.BG)

        self.lang = tk.StringVar(value="EN")

        self.goal = 500.0
        self.total = 0.0
        self.needs = 0.0
        self.wants = 0.0
        self.savings = 0.0

        self.locked = False
        self.parent_password = "1234"

        self.custom_amount = tk.StringVar(value="25")
        self.goal_var = tk.StringVar(value="500")

        self._setup_style()
        self._build_ui()
        self._load_score()
        self._refresh_all()

    def t(self, en, ro):
        return en if self.lang.get() == "EN" else ro

    def money(self, v):
        s = f"{v:,.2f}"
        s = s.replace(",", "X").replace(".", ",").replace("X", ".")
        return s + (" RON" if self.lang.get() == "RO" else "")

    def _setup_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass

        style.configure("TFrame", background=Theme.BG)
        style.configure("TLabel", background=Theme.BG, foreground=Theme.TEXT, font=("Segoe UI", 10))
        style.configure("Title.TLabel", background=Theme.BG, foreground=Theme.TEXT, font=("Segoe UI", 18, "bold"))
        style.configure("Small.TLabel", background=Theme.BG, foreground=Theme.MUTED, font=("Segoe UI", 9))

        style.configure("Panel.TLabelframe", background=Theme.PANEL, bordercolor=Theme.BORDER)
        style.configure("Panel.TLabelframe.Label", background=Theme.BG, foreground=Theme.TEXT, font=("Segoe UI", 10, "bold"))

        style.configure("TEntry", padding=6)

        style.configure(
            "Pink.TButton",
            background=Theme.BTN,
            foreground="#ecf887",
            font=("Segoe UI", 10, "bold"),
            padding=(12, 8),
            borderwidth=0
        )
        style.map("Pink.TButton", background=[("active", Theme.BTN_HOVER)])

        style.configure(
            "Soft.TButton",
            background="#FFF1F2",
            foreground=Theme.TEXT,
            font=("Segoe UI", 10, "bold"),
            padding=(12, 8),
            borderwidth=0
        )
        style.map("Soft.TButton", background=[("active", "#FFE4E6")])

    def _build_ui(self):
        header = tk.Frame(self.root, bg=Theme.BG)
        header.pack(fill="x", padx=14, pady=(10, 6))

        left = tk.Frame(header, bg=Theme.BG)
        left.pack(side="left", fill="x", expand=True)

        self.pig_icon = tk.Canvas(left, width=38, height=38, bg=Theme.BG, highlightthickness=0)
        self.pig_icon.pack(side="left", padx=(0, 8))
        self._draw_small_pig(self.pig_icon, 19, 20, 0.9)

        ttk.Label(left, text="PIGGY BANK - 50/30/20", style="Title.TLabel").pack(side="left")

        right = tk.Frame(header, bg=Theme.BG)
        right.pack(side="right")

        ttk.Label(right, text=self.t("Lang:", "Limbă:"), style="Small.TLabel").pack(side="left", padx=(0, 8))
        ttk.Radiobutton(right, text="EN", variable=self.lang, value="EN", command=self._refresh_all).pack(side="left")
        ttk.Radiobutton(right, text="RO", variable=self.lang, value="RO", command=self._refresh_all).pack(side="left")

        info = tk.Frame(self.root, bg=Theme.BG)
        info.pack(fill="x", padx=14)

        self.goal_label = ttk.Label(info, text="")
        self.goal_label.pack(anchor="w")

        row = tk.Frame(info, bg=Theme.BG)
        row.pack(fill="x", pady=(6, 8))

        self.total_label = ttk.Label(row, text="", font=("Segoe UI", 12, "bold"))
        self.total_label.pack(side="left", padx=(0, 14))

        self.progress = ttk.Progressbar(row, length=800, maximum=500)
        self.progress.pack(side="left", fill="x", expand=True)

        controls = ttk.Labelframe(self.root, text=self.t("Controls", "Controale"), style="Panel.TLabelframe")
        controls.pack(fill="x", padx=14, pady=(4, 10), ipady=6)

        self.btn_add10 = ttk.Button(controls, text=self.t("Add $10", "Adaugă 10"), style="Soft.TButton", command=lambda: self.add_money(10))
        self.btn_add20 = ttk.Button(controls, text=self.t("Add $20", "Adaugă 20"), style="Soft.TButton", command=lambda: self.add_money(20))
        self.btn_add50 = ttk.Button(controls, text=self.t("Add $50", "Adaugă 50"), style="Soft.TButton", command=lambda: self.add_money(50))

        self.btn_show = ttk.Button(controls, text=self.t("Show Charts", "Arată grafice"), style="Soft.TButton", command=self._refresh_all)
        self.btn_save = ttk.Button(controls, text=self.t("Save Scoreboard", "Salvează scor"), style="Soft.TButton", command=self.save_score)
        self.btn_reset = ttk.Button(controls, text=self.t("Reset", "Resetare"), style="Soft.TButton", command=self.reset)

        self.btn_parent = ttk.Button(controls, text=self.t("Parental Approval (Lock/Unlock)", "Aprobarea părintelui (Blocare/Deblocare)"),
                                     style="Soft.TButton", command=self.parental_approval)
        self.btn_history = ttk.Button(controls, text=self.t("View History", "Vezi istoric"), style="Soft.TButton", command=self.view_history)

        ttk.Label(controls, text=self.t("Custom:", "Personalizat:"), background=Theme.PANEL).grid(row=0, column=3, sticky="e", padx=(12, 6), pady=6)
        self.entry_custom = ttk.Entry(controls, textvariable=self.custom_amount, width=10)
        self.entry_custom.grid(row=0, column=4, sticky="w", padx=6, pady=6)
        self.btn_add_custom = ttk.Button(controls, text=self.t("Add", "Adaugă"), style="Pink.TButton", command=self.add_custom)
        self.btn_add_custom.grid(row=0, column=5, sticky="we", padx=6, pady=6)

        ttk.Label(controls, text=self.t("Goal:", "Obiectiv:"), background=Theme.PANEL).grid(row=1, column=3, sticky="e", padx=(12, 6), pady=6)
        self.entry_goal = ttk.Entry(controls, textvariable=self.goal_var, width=10)
        self.entry_goal.grid(row=1, column=4, sticky="w", padx=6, pady=6)
        self.btn_set_goal = ttk.Button(controls, text=self.t("Set Goal", "Setează"), style="Pink.TButton", command=self.set_goal)
        self.btn_set_goal.grid(row=1, column=5, sticky="we", padx=6, pady=6)

        self.lock_label = ttk.Label(controls, text="", background=Theme.PANEL, foreground=Theme.MUTED)
        self.lock_label.grid(row=2, column=2, columnspan=4, sticky="w", padx=6, pady=(6, 10))

        self.btn_add10.grid(row=0, column=0, sticky="we", padx=6, pady=6)
        self.btn_add20.grid(row=0, column=1, sticky="we", padx=6, pady=6)
        self.btn_add50.grid(row=0, column=2, sticky="we", padx=6, pady=6)

        self.btn_show.grid(row=1, column=0, sticky="we", padx=6, pady=6)
        self.btn_save.grid(row=1, column=1, sticky="we", padx=6, pady=6)
        self.btn_reset.grid(row=1, column=2, sticky="we", padx=6, pady=6)

        self.btn_parent.grid(row=2, column=0, sticky="we", padx=6, pady=6)
        self.btn_history.grid(row=2, column=1, sticky="we", padx=6, pady=6)

        for c in range(6):
            controls.columnconfigure(c, weight=1)

        dash = tk.Frame(self.root, bg=Theme.BG)
        dash.pack(fill="both", expand=True, padx=14, pady=(0, 10))

        top_dash = tk.Frame(dash, bg=Theme.BG)
        top_dash.pack(fill="x")

        ttk.Label(top_dash, text=self.t("Dashboard (Actual vs Target)", "Tablou (Real vs Țintă)"),
                  font=("Segoe UI", 11, "bold")).pack(anchor="w")
        ttk.Label(top_dash, text=self.t("Rule: 50% Needs, 30% Wants, 20% Savings",
                                        "Regulă: 50% Nevoi, 30% Dorințe, 20% Economii"),
                  style="Small.TLabel").pack(anchor="w")

        self.bar_canvas = tk.Canvas(dash, height=150, bg=Theme.PANEL2, highlightthickness=1, highlightbackground=Theme.BORDER)
        self.bar_canvas.pack(fill="x", pady=(8, 8))
        self.bar_canvas.bind("<Configure>", lambda e: self._draw_bar_and_legend())

        lower = tk.Frame(dash, bg=Theme.BG)
        lower.pack(fill="both", expand=True)

        self.actual_box = tk.Canvas(lower, bg=Theme.PANEL2, highlightthickness=1, highlightbackground=Theme.BORDER)
        self.target_box = tk.Canvas(lower, bg=Theme.PANEL2, highlightthickness=1, highlightbackground=Theme.BORDER)

        self.actual_box.pack(side="left", fill="both", expand=True, padx=(0, 6))
        self.target_box.pack(side="left", fill="both", expand=True, padx=(6, 0))

        self.actual_box.bind("<Configure>", lambda e: self._draw_pie_panel(self.actual_box, "ACTUAL", self.needs, self.wants, self.savings))
        self.target_box.bind("<Configure>", lambda e: self._draw_pie_panel(self.target_box, "TARGET",
                                                                           self.total * 0.50, self.total * 0.30, self.total * 0.20))

        self.dash_pig = tk.Canvas(dash, width=64, height=64, bg=Theme.BG, highlightthickness=0)
        self.dash_pig.place(relx=1.0, rely=0.0, x=-72, y=12)
        self._draw_small_pig(self.dash_pig, 32, 34, 1.2)

        self.tip = ttk.Label(self.root, text=self.t("Tip: password is 1234 (change it in code). Everything saves locally to JSON.",
                                                    "Tip: parola este 1234 (schimb-o în cod). Totul se salvează local în JSON."),
                             style="Small.TLabel")
        self.tip.pack(fill="x", padx=14, pady=(0, 10))

    def _draw_small_pig(self, c, cx, cy, scale=1.0):
        c.delete("all")
        s = 16 * scale
        c.create_oval(cx - s*1.25, cy - s*0.95, cx + s*1.25, cy + s*1.05, fill="#FFE4F1", outline=Theme.BORDER, width=2)
        c.create_oval(cx - s*1.05, cy - s*1.25, cx - s*0.55, cy - s*0.75, fill="#FFD1E8", outline=Theme.BORDER, width=2)
        c.create_oval(cx + s*0.55, cy - s*1.25, cx + s*1.05, cy - s*0.75, fill="#FFD1E8", outline=Theme.BORDER, width=2)
        c.create_oval(cx - s*0.45, cy - s*0.15, cx + s*0.45, cy + s*0.40, fill="#FFC1DC", outline=Theme.BORDER, width=2)
        c.create_oval(cx - s*0.20, cy + s*0.05, cx - s*0.08, cy + s*0.17, fill="#E11D48", outline="")
        c.create_oval(cx + s*0.08, cy + s*0.05, cx + s*0.20, cy + s*0.17, fill="#E11D48", outline="")
        c.create_oval(cx - s*0.55, cy - s*0.35, cx - s*0.42, cy - s*0.22, fill="#111827", outline="")
        c.create_oval(cx + s*0.42, cy - s*0.35, cx + s*0.55, cy - s*0.22, fill="#111827", outline="")
        c.create_oval(cx - s*0.95, cy - s*0.05, cx - s*0.70, cy + s*0.20, fill=Theme.GREEN, outline="")
        c.create_oval(cx + s*0.70, cy - s*0.05, cx + s*0.95, cy + s*0.20, fill=Theme.YELLOW, outline="")

    def _is_locked(self):
        if not self.locked:
            return False
        messagebox.showwarning(self.t("Locked", "Blocat"),
                               self.t("Parental lock is ON.", "Blocarea parentală este PORNITĂ."))
        return True

    def add_money(self, amount):
        if self._is_locked():
            return

        if HAS_SOUND:
            try:
                winsound.Beep(1200, 60)
                winsound.Beep(1800, 60)
            except Exception:
                pass

        self.total += amount
        self.needs += amount * 0.50
        self.wants += amount * 0.30
        self.savings += amount * 0.20

        self._log_history("ADD", amount, "")

        self._animate_coin_drop()
        self._refresh_all()

        if self.total >= self.goal:
            messagebox.showinfo(self.t("Goal reached!", "Țintă atinsă!"),
                                self.t("🎉 You reached your final goal!", "🎉 Ai atins obiectivul final!"))

    def add_custom(self):
        if self._is_locked():
            return
        try:
            amt = float(self.custom_amount.get().strip().replace(",", "."))
        except Exception:
            messagebox.showerror(self.t("Invalid amount", "Sumă invalidă"),
                                 self.t("Enter a number.", "Introdu un număr."))
            return
        if amt <= 0:
            messagebox.showerror(self.t("Invalid amount", "Sumă invalidă"),
                                 self.t("Amount must be > 0.", "Suma trebuie să fie > 0."))
            return
        self.add_money(amt)

    def set_goal(self):
        if self._is_locked():
            return
        try:
            g = float(self.goal_var.get().strip().replace(",", "."))
        except Exception:
            messagebox.showerror(self.t("Invalid goal", "Obiectiv invalid"),
                                 self.t("Enter a number.", "Introdu un număr."))
            return
        if g <= 0:
            messagebox.showerror(self.t("Invalid goal", "Obiectiv invalid"),
                                 self.t("Goal must be > 0.", "Obiectivul trebuie să fie > 0."))
            return

        self.goal = g
        self._log_history("SET_GOAL", g, "")
        self._refresh_all()

    def reset(self):
        if self._is_locked():
            return
        if not messagebox.askyesno(self.t("Reset", "Resetare"),
                                  self.t("Reset totals to 0?", "Resetezi totalurile la 0?")):
            return

        self.total = self.needs = self.wants = self.savings = 0.0
        self._log_history("RESET", 0, "")
        self._refresh_all()

    def parental_approval(self):
        win = tk.Toplevel(self.root)
        win.title(self.t("Parental Approval", "Aprobarea Părintelui"))
        win.geometry("360x180")
        win.configure(bg=Theme.BG)

        ttk.Label(win, text=self.t("Enter parent password:", "Introdu parola părintelui:")).pack(pady=(18, 8))
        entry = ttk.Entry(win, show="*")
        entry.pack(padx=20, fill="x")

        def submit():
            if entry.get() == self.parent_password:
                self.locked = not self.locked
                win.destroy()
                self._refresh_all()
            else:
                messagebox.showerror(self.t("Wrong password", "Parolă greșită"),
                                     self.t("Try again.", "Încearcă din nou."))

        ttk.Button(win, text=self.t("Submit", "Trimite"), style="Pink.TButton", command=submit).pack(pady=14, padx=20, fill="x")
        entry.focus()

    def save_score(self):
        data = {
            "goal": self.goal,
            "total": self.total,
            "needs": self.needs,
            "wants": self.wants,
            "savings": self.savings
        }
        with open(SCORE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        messagebox.showinfo(self.t("Saved", "Salvat"),
                            self.t("Saved locally to scoreboard.json", "Salvat local în scoreboard.json"))

    def _load_score(self):
        if not os.path.exists(SCORE_FILE):
            return
        try:
            with open(SCORE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.goal = float(data.get("goal", 500))
            self.total = float(data.get("total", 0))
            self.needs = float(data.get("needs", 0))
            self.wants = float(data.get("wants", 0))
            self.savings = float(data.get("savings", 0))
            self.goal_var.set(str(int(self.goal) if float(self.goal).is_integer() else self.goal))
        except Exception:
            pass

    def _log_history(self, action, value, desc):
        entry = {
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "action": action,
            "value": value,
            "desc": desc,
            "total": self.total,
            "goal": self.goal
        }
        hist = []
        try:
            if os.path.exists(HISTORY_FILE):
                with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                    hist = json.load(f)
                if not isinstance(hist, list):
                    hist = []
        except Exception:
            hist = []

        hist.append(entry)
        hist = hist[-200:]
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(hist, f, indent=2)

    def view_history(self):
        win = tk.Toplevel(self.root)
        win.title(self.t("History", "Istoric"))
        win.geometry("820x420")
        win.configure(bg=Theme.BG)

        txt = tk.Text(win, wrap="none")
        txt.pack(fill="both", expand=True, padx=12, pady=12)

        if not os.path.exists(HISTORY_FILE):
            txt.insert("end", self.t("No history yet.", "Nu există istoric încă."))
            return

        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            hist = json.load(f)

        for h in hist[-30:]:
            txt.insert("end", f"{h['time']} | {h['action']} | {h['value']} | {h.get('desc','')}\n")

    def _draw_bar_and_legend(self):
        c = self.bar_canvas
        c.delete("all")
        w = c.winfo_width()
        h = c.winfo_height()

        c.create_rectangle(0, 0, w, h, fill=Theme.PANEL2, outline="")

        c.create_text(
            14, 14, anchor="nw",
            text=f"{self.t('Total', 'Total')}: {self.money(self.total)}   |   {self.t('Goal', 'Obiectiv')}: {self.money(self.goal)}",
            fill=Theme.TEXT, font=("Segoe UI", 10, "bold")
        )

        bar_x1, bar_x2 = 14, w - 210
        bar_y1, bar_y2 = 44, 70
        round_rect(c, bar_x1, bar_y1, bar_x2, bar_y2, r=14, fill="#FFF1F2", outline=Theme.BORDER, width=1)

        self._draw_legend_block(c, w - 190, 36)

        if self.total <= 0:
            c.create_text(14, 92, anchor="nw",
                          text=self.t("Add money to see distribution.", "Adaugă bani ca să vezi distribuția."),
                          fill=Theme.MUTED, font=("Segoe UI", 10))
            return

        total_w = (bar_x2 - bar_x1)
        needs_w = (self.needs / self.total) * total_w
        wants_w = (self.wants / self.total) * total_w
        savings_w = (self.savings / self.total) * total_w

        x = bar_x1
        round_rect(c, x, bar_y1, x + needs_w, bar_y2, r=14, fill=Theme.NEEDS, outline="")
        x += needs_w
        c.create_rectangle(x, bar_y1, x + wants_w, bar_y2, fill=Theme.WANTS, outline="")
        x += wants_w
        round_rect(c, x, bar_y1, x + savings_w, bar_y2, r=14, fill=Theme.SAVINGS, outline="")

        y_base = 84
        line_gap = 20

        c.create_text(14, y_base, anchor="nw",
                      text=f"Needs: {self.money(self.needs)} ({(self.needs/self.total)*100:.1f}%)",
                      fill=Theme.TEXT, font=("Segoe UI", 10))
        c.create_text(14, y_base + line_gap, anchor="nw",
                      text=f"Wants: {self.money(self.wants)} ({(self.wants/self.total)*100:.1f}%)",
                      fill=Theme.TEXT, font=("Segoe UI", 10))
        c.create_text(14, y_base + 2*line_gap, anchor="nw",
                      text=f"Savings: {self.money(self.savings)} ({(self.savings/self.total)*100:.1f}%)",
                      fill=Theme.TEXT, font=("Segoe UI", 10))

    def _draw_legend_block(self, c, x, y):
        c.create_text(x, y, anchor="nw", text=self.t("Legend", "Legendă"),
                      fill=Theme.TEXT, font=("Segoe UI", 10, "bold"))

        items = [
            (self.t("Needs", "Neovi"), Theme.NEEDS),
            (self.t("Wants", "Dorințe"), Theme.WANTS),
            (self.t("Savings", "Economii"), Theme.SAVINGS),
        ]
        yy = y + 22
        for name, col in items:
            c.create_rectangle(x, yy, x + 14, yy + 14, fill=col, outline=Theme.BORDER)
            c.create_text(x + 22, yy - 1, anchor="nw", text=name, fill=Theme.TEXT, font=("Segoe UI", 10))
            yy += 22

    def _draw_pie_panel(self, canvas, title, needs_v, wants_v, savings_v):
        canvas.delete("all")
        w = canvas.winfo_width()
        h = canvas.winfo_height()

        canvas.create_rectangle(0, 0, w, h, fill=Theme.PANEL2, outline="")
        canvas.create_text(14, 12, anchor="nw", text=title, fill=Theme.TEXT, font=("Segoe UI", 10, "bold"))

        total = needs_v + wants_v + savings_v
        if total <= 0:
            canvas.create_text(w/2, h/2, text=self.t("No data", "Fără date"), fill=Theme.MUTED, font=("Segoe UI", 11))
            return

        size = min(w, h) * 0.52
        cx, cy = w / 2, h / 2 + 10
        x1, y1 = cx - size/2, cy - size/2
        x2, y2 = cx + size/2, cy + size/2

        start = 0.0
        for val, col in [(needs_v, Theme.NEEDS), (wants_v, Theme.WANTS), (savings_v, Theme.SAVINGS)]:
            extent = (val / total) * 360.0
            if extent > 0:
                canvas.create_arc(x1, y1, x2, y2, start=start, extent=extent, fill=col,
                                  outline=Theme.PANEL2, width=2)
            start += extent

        canvas.create_text(cx, cy, text=self.money(total), fill=Theme.TEXT, font=("Segoe UI", 10, "bold"))

    def _animate_coin_drop(self):
        c = self.bar_canvas
        w = c.winfo_width()
        x = random.randint(40, max(41, w - 260))
        coin = c.create_oval(x, 10, x + 16, 26, fill=Theme.YELLOW, outline="#F59E0B")

        def step():
            c.move(coin, 0, 6)
            _, _, _, y2 = c.coords(coin)
            if y2 < 70:
                self.root.after(16, step)
            else:
                c.delete(coin)

        step()

    def _refresh_all(self):
        self.goal_label.config(text=self.t(f"Final goal: ${self.goal:.2f}", f"Obiectiv final: {self.money(self.goal)}"))
        self.total_label.config(text=self.t(f"Total money: ${self.total:.2f}", f"Bani total: {self.money(self.total)}"))

        self.progress.configure(maximum=self.goal if self.goal > 0 else 1)
        self.progress["value"] = clamp(self.total, 0, self.goal if self.goal > 0 else 1)

        self.lock_label.config(text=("🔓 Unlocked" if not self.locked else "🔒 Locked"))

        self._draw_bar_and_legend()
        self._draw_pie_panel(self.actual_box, "ACTUAL", self.needs, self.wants, self.savings)
        self._draw_pie_panel(self.target_box, "TARGET", self.total * 0.50, self.total * 0.30, self.total * 0.20)


def main():
    root = tk.Tk()
    PiggyBankApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()