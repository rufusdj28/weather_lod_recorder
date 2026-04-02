"""
Weather Log Recorder Application
Improved UI - Tkinter only, logic unchanged
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import requests
import mysql.connector
from mysql.connector import Error
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import threading

# ======================== DATABASE CONFIGURATION ========================

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'Rufus@mysql@200828',
    'database': 'weather_db'
}

API_KEY = 'cb9421df9141c4e36f862389eee61ab0'
API_URL = 'https://api.openweathermap.org/data/2.5/weather'

# ======================== DATABASE FUNCTIONS ========================

def create_database():
    try:
        connection = mysql.connector.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password']
        )
        cursor = connection.cursor()
        cursor.execute("CREATE DATABASE IF NOT EXISTS weather_db")
        connection.commit()
        cursor.close()
        connection.close()
        print("✓ Database created/verified successfully")
        return True
    except Error as e:
        messagebox.showerror("Database Error", f"Error creating database: {e}\n\nMake sure MySQL is running and password is correct!")
        return False


def create_table():
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        cursor = connection.cursor()
        create_table_query = """
        CREATE TABLE IF NOT EXISTS weather_logs (
            id INT AUTO_INCREMENT PRIMARY KEY,
            date DATE NOT NULL,
            city VARCHAR(100) NOT NULL,
            temperature FLOAT NOT NULL,
            humidity FLOAT NOT NULL,
            `condition` VARCHAR(100) NOT NULL
        )
        """
        cursor.execute(create_table_query)
        connection.commit()
        cursor.close()
        connection.close()
        print("✓ Table created/verified successfully")
        return True
    except Error as e:
        messagebox.showerror("Database Error", f"Error creating table: {e}\n\nMake sure MySQL is running and the weather_db database was created!")
        return False


def save_weather_to_db(date, city, temperature, humidity, condition):
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        cursor = connection.cursor()
        insert_query = """
        INSERT INTO weather_logs (date, city, temperature, humidity, `condition`)
        VALUES (%s, %s, %s, %s, %s)
        """
        values = (date, city, temperature, humidity, condition)
        cursor.execute(insert_query, values)
        connection.commit()
        cursor.close()
        connection.close()
        return True
    except Error as e:
        messagebox.showerror("Database Error", f"Error saving to database: {e}")
        return False


def get_all_records():
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM weather_logs ORDER BY date DESC")
        records = cursor.fetchall()
        cursor.close()
        connection.close()
        return records
    except Error as e:
        messagebox.showerror("Database Error", f"Error retrieving records: {e}")
        return []


def search_records(search_type, search_value):
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        cursor = connection.cursor(dictionary=True)
        if search_type == "city":
            query = "SELECT * FROM weather_logs WHERE city LIKE %s ORDER BY date DESC"
            cursor.execute(query, (f"%{search_value}%",))
        elif search_type == "date":
            query = "SELECT * FROM weather_logs WHERE date = %s ORDER BY date DESC"
            cursor.execute(query, (search_value,))
        else:
            return []
        records = cursor.fetchall()
        cursor.close()
        connection.close()
        return records
    except Error as e:
        messagebox.showerror("Database Error", f"Error searching records: {e}")
        return []


def delete_record(record_id):
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        cursor = connection.cursor()
        delete_query = "DELETE FROM weather_logs WHERE id = %s"
        cursor.execute(delete_query, (record_id,))
        connection.commit()
        cursor.close()
        connection.close()
        return True
    except Error as e:
        messagebox.showerror("Database Error", f"Error deleting record: {e}")
        return False


# ======================== API FUNCTIONS ========================

def fetch_weather(city_name):
    try:
        if not city_name.strip():
            messagebox.showwarning("Input Error", "Please enter a city name")
            return None
        if API_KEY == 'YOUR_API_KEY_HERE':
            messagebox.showerror("Configuration Error",
                "Please set your OpenWeatherMap API key in the script")
            return None
        params = {
            'q': city_name,
            'appid': API_KEY,
            'units': 'metric'
        }
        response = requests.get(API_URL, params=params, timeout=5)
        if response.status_code == 200:
            data = response.json()
            weather_info = {
                'city': data['name'],
                'temperature': data['main']['temp'],
                'humidity': data['main']['humidity'],
                'condition': data['weather'][0]['main'],
                'date': datetime.now().strftime('%d/%m/%y')
            }
            return weather_info
        elif response.status_code == 404:
            messagebox.showerror("API Error", f"City '{city_name}' not found")
            return None
        else:
            messagebox.showerror("API Error", f"Error: {response.status_code} - {response.text}")
            return None
    except requests.exceptions.Timeout:
        messagebox.showerror("API Error", "Request timeout. Please check your internet connection")
        return None
    except requests.exceptions.ConnectionError:
        messagebox.showerror("API Error", "Connection error. Please check your internet connection")
        return None
    except Exception as e:
        messagebox.showerror("API Error", f"Error fetching weather: {e}")
        return None


# ======================== UI HELPERS ========================

def make_hover_button(parent, text, command, bg, hover_bg, fg="#ffffff",
                      font=("Segoe UI", 10, "bold"), padx=18, pady=8, radius=0):
    """Create a flat button with hover color change."""
    btn = tk.Button(
        parent, text=text, command=command,
        bg=bg, fg=fg, activebackground=hover_bg, activeforeground=fg,
        font=font, padx=padx, pady=pady,
        relief=tk.FLAT, cursor="hand2", bd=0
    )
    btn.bind("<Enter>", lambda e: btn.config(bg=hover_bg))
    btn.bind("<Leave>", lambda e: btn.config(bg=bg))
    return btn


def make_card(parent, bg="#1c2333", pady=14, padx=16):
    """Create a card-like LabelFrame substitute."""
    frame = tk.Frame(parent, bg=bg, pady=pady, padx=padx,
                     highlightbackground="#2a3450", highlightthickness=1)
    return frame


# ======================== MAIN APPLICATION ========================

class WeatherLogRecorder:

    # ── Palette ──────────────────────────────────────────────────────────
    BG          = "#0f1523"   # deep navy
    CARD        = "#161e30"   # card surface
    CARD2       = "#1c2540"   # slightly lighter card
    BORDER      = "#243058"   # subtle border
    TEXT        = "#e8eaf6"   # near-white
    MUTED       = "#7986a8"   # muted label text
    ACCENT      = "#4fc3f7"   # sky blue accent
    ACCENT2     = "#81d4fa"   # lighter sky
    GREEN       = "#69f0ae"   # success green
    ORANGE      = "#ffb74d"   # warning/status
    RED         = "#ef5350"   # danger

    BTN_FETCH   = "#1565c0"
    BTN_FETCH_H = "#1e88e5"
    BTN_SAVE    = "#1b5e20"
    BTN_SAVE_H  = "#2e7d32"
    BTN_VIEW    = "#0d47a1"
    BTN_VIEW_H  = "#1565c0"
    BTN_GRAPH   = "#e65100"
    BTN_GRAPH_H = "#f57c00"

    FONT_TITLE  = ("Segoe UI", 22, "bold")
    FONT_LABEL  = ("Segoe UI", 9)
    FONT_LABEL_B= ("Segoe UI", 9, "bold")
    FONT_VALUE  = ("Segoe UI", 18, "bold")
    FONT_MED    = ("Segoe UI", 11, "bold")
    FONT_SMALL  = ("Segoe UI", 8)
    FONT_BTN    = ("Segoe UI", 10, "bold")
    FONT_ENTRY  = ("Segoe UI", 11)
    FONT_STATUS = ("Segoe UI", 9)

    def __init__(self, root):
        self.root = root
        self.root.title("Weather Log Recorder")
        self.root.geometry("860x560")
        self.root.minsize(760, 500)
        self.root.resizable(True, True)
        self.root.configure(bg=self.BG)

        self.current_weather = None

        create_database()
        create_table()

        self._setup_ttk_styles()
        self._build_ui()

    # ── TTK styles (for Treeview, Scrollbar) ─────────────────────────────
    def _setup_ttk_styles(self):
        s = ttk.Style()
        s.theme_use("clam")

        s.configure("App.TScrollbar",
                    troughcolor=self.CARD, background=self.BORDER,
                    arrowcolor=self.MUTED, bordercolor=self.BG)

        s.configure("Rec.Treeview",
                    background=self.CARD2, foreground=self.TEXT,
                    fieldbackground=self.CARD2, rowheight=28,
                    borderwidth=0, font=("Segoe UI", 9))
        s.configure("Rec.Treeview.Heading",
                    background=self.BORDER, foreground=self.ACCENT,
                    font=("Segoe UI", 9, "bold"), relief="flat")
        s.map("Rec.Treeview",
              background=[("selected", "#1a3a6b")],
              foreground=[("selected", self.TEXT)])
        s.map("Rec.Treeview.Heading",
              background=[("active", "#2a3a60")])

        # Radio buttons for search window
        s.configure("Dark.TRadiobutton",
                    background=self.CARD, foreground=self.TEXT,
                    font=("Segoe UI", 9),
                    indicatorcolor=self.BORDER,
                    selectcolor=self.ACCENT)
        s.map("Dark.TRadiobutton",
              background=[("active", self.CARD)],
              foreground=[("active", self.ACCENT)])

    # ── Main UI ──────────────────────────────────────────────────────────
    def _build_ui(self):
        # ── Sidebar (left strip with app name) ───────────────────────────
        sidebar = tk.Frame(self.root, bg="#0b1120", width=180)
        sidebar.pack(side=tk.LEFT, fill=tk.Y)
        sidebar.pack_propagate(False)

        # Logo / title area
        tk.Frame(sidebar, bg="#0b1120", height=30).pack()
        tk.Label(sidebar, text="🌤", bg="#0b1120", fg=self.ACCENT,
                 font=("Segoe UI Emoji", 32)).pack(pady=(20, 4))
        tk.Label(sidebar, text="Weather", bg="#0b1120", fg=self.TEXT,
                 font=("Segoe UI", 13, "bold")).pack()
        tk.Label(sidebar, text="Log Recorder", bg="#0b1120", fg=self.MUTED,
                 font=("Segoe UI", 9)).pack()

        tk.Frame(sidebar, bg=self.BORDER, height=1).pack(fill=tk.X, padx=18, pady=24)

        # Sidebar quick info labels (updated dynamically)
        tk.Label(sidebar, text="LAST FETCHED", bg="#0b1120", fg=self.MUTED,
                 font=("Segoe UI", 7, "bold")).pack(anchor="w", padx=20)
        self.sidebar_city_var = tk.StringVar(value="—")
        tk.Label(sidebar, textvariable=self.sidebar_city_var,
                 bg="#0b1120", fg=self.ACCENT2,
                 font=("Segoe UI", 11, "bold"), wraplength=150).pack(anchor="w", padx=20, pady=(2, 16))

        tk.Label(sidebar, text="TODAY", bg="#0b1120", fg=self.MUTED,
                 font=("Segoe UI", 7, "bold")).pack(anchor="w", padx=20)
        tk.Label(sidebar, text=datetime.now().strftime("%d %b %Y"),
                 bg="#0b1120", fg=self.TEXT,
                 font=("Segoe UI", 10)).pack(anchor="w", padx=20, pady=(2, 0))

        # push version to bottom
        tk.Frame(sidebar, bg="#0b1120").pack(fill=tk.BOTH, expand=True)
        tk.Label(sidebar, text="v1.0", bg="#0b1120", fg=self.BORDER,
                 font=("Segoe UI", 8)).pack(pady=12)

        # ── Main content area ────────────────────────────────────────────
        content = tk.Frame(self.root, bg=self.BG)
        content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=24, pady=20)

        # Page header
        header = tk.Frame(content, bg=self.BG)
        header.pack(fill=tk.X, pady=(0, 16))
        tk.Label(header, text="Live Weather Dashboard",
                 bg=self.BG, fg=self.TEXT,
                 font=("Segoe UI", 16, "bold")).pack(side=tk.LEFT)
        tk.Label(header, text=datetime.now().strftime("%A"),
                 bg=self.BG, fg=self.MUTED,
                 font=("Segoe UI", 10)).pack(side=tk.RIGHT, pady=6)

        # ── Search card ──────────────────────────────────────────────────
        search_card = make_card(content, bg=self.CARD)
        search_card.pack(fill=tk.X, pady=(0, 12))

        tk.Label(search_card, text="CITY", bg=self.CARD, fg=self.MUTED,
                 font=("Segoe UI", 7, "bold")).pack(anchor="w", pady=(0, 4))

        row = tk.Frame(search_card, bg=self.CARD)
        row.pack(fill=tk.X)

        # Styled entry wrapper
        entry_wrap = tk.Frame(row, bg=self.BORDER, padx=1, pady=1)
        entry_wrap.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        inner = tk.Frame(entry_wrap, bg=self.CARD2)
        inner.pack(fill=tk.BOTH)

        self.city_entry = tk.Entry(inner, bg=self.CARD2, fg=self.TEXT,
                                   insertbackground=self.ACCENT,
                                   font=self.FONT_ENTRY, bd=0,
                                   relief=tk.FLAT, highlightthickness=0)
        self.city_entry.pack(fill=tk.X, padx=10, pady=8, side=tk.LEFT, expand=True)
        self.city_entry.bind("<Return>", lambda e: self._fetch_wrapper())
        self.city_entry.bind("<FocusIn>",
            lambda e: entry_wrap.config(bg=self.ACCENT))
        self.city_entry.bind("<FocusOut>",
            lambda e: entry_wrap.config(bg=self.BORDER))

        # Placeholder text
        self.city_entry.insert(0, "Enter city name...")
        self.city_entry.config(fg=self.MUTED)
        self.city_entry.bind("<FocusIn>", lambda e: self._clear_placeholder(e, entry_wrap))
        self.city_entry.bind("<FocusOut>", lambda e: self._restore_placeholder(e, entry_wrap))

        fetch_btn = make_hover_button(
            row, "⟳  Fetch Weather", self._fetch_wrapper,
            self.BTN_FETCH, self.BTN_FETCH_H,
            font=self.FONT_BTN, padx=16, pady=7
        )
        fetch_btn.pack(side=tk.LEFT)

        # ── Weather data cards row ────────────────────────────────────────
        self.temp_var      = tk.StringVar(value="—")
        self.humidity_var  = tk.StringVar(value="—")
        self.condition_var = tk.StringVar(value="—")
        self.date_var      = tk.StringVar(value=datetime.now().strftime("%d/%m/%y"))

        cards_row = tk.Frame(content, bg=self.BG)
        cards_row.pack(fill=tk.X, pady=(0, 12))
        cards_row.columnconfigure((0,1,2,3), weight=1, uniform="col")

        def metric_card(parent, col, icon, label, var, color):
            card = tk.Frame(parent, bg=self.CARD, padx=14, pady=12,
                            highlightbackground=self.BORDER, highlightthickness=1)
            card.grid(row=0, column=col, padx=(0 if col == 0 else 8, 0), sticky="nsew")

            top = tk.Frame(card, bg=self.CARD)
            top.pack(fill=tk.X)
            tk.Label(top, text=icon, bg=self.CARD, fg=color,
                     font=("Segoe UI Emoji", 16)).pack(side=tk.LEFT)
            tk.Label(top, text=label, bg=self.CARD, fg=self.MUTED,
                     font=("Segoe UI", 8, "bold")).pack(side=tk.LEFT, padx=6)

            tk.Label(card, textvariable=var, bg=self.CARD, fg=color,
                     font=("Segoe UI", 20, "bold")).pack(anchor="w", pady=(6, 0))

        metric_card(cards_row, 0, "🌡", "TEMPERATURE", self.temp_var,      self.ACCENT)
        metric_card(cards_row, 1, "💧", "HUMIDITY",    self.humidity_var,  "#80deea")
        metric_card(cards_row, 2, "☁", "CONDITION",   self.condition_var, "#ce93d8")
        metric_card(cards_row, 3, "📅", "DATE",        self.date_var,      self.GREEN)

        # ── Action buttons ────────────────────────────────────────────────
        action_row = tk.Frame(content, bg=self.BG)
        action_row.pack(fill=tk.X, pady=(0, 12))

        make_hover_button(action_row, "💾  Save Record",
                          self._save_record,
                          self.BTN_SAVE, self.BTN_SAVE_H,
                          font=self.FONT_BTN).pack(side=tk.LEFT, padx=(0, 8))

        make_hover_button(action_row, "📋  View Records",
                          self._show_records,
                          self.BTN_VIEW, self.BTN_VIEW_H,
                          font=self.FONT_BTN).pack(side=tk.LEFT, padx=(0, 8))

        make_hover_button(action_row, "📈  Plot Graph",
                          self._show_graph,
                          self.BTN_GRAPH, self.BTN_GRAPH_H,
                          font=self.FONT_BTN).pack(side=tk.LEFT)

        # ── Status bar ───────────────────────────────────────────────────
        status_bar = tk.Frame(content, bg=self.CARD,
                              highlightbackground=self.BORDER, highlightthickness=1)
        status_bar.pack(fill=tk.X, side=tk.BOTTOM)

        self._status_dot = tk.Label(status_bar, text="●", bg=self.CARD, fg=self.GREEN,
                                    font=("Segoe UI", 8))
        self._status_dot.pack(side=tk.LEFT, padx=(10, 4), pady=6)

        self.status_var = tk.StringVar(value="Ready — enter a city and fetch weather")
        tk.Label(status_bar, textvariable=self.status_var,
                 bg=self.CARD, fg=self.MUTED,
                 font=self.FONT_STATUS).pack(side=tk.LEFT, pady=6)

    # ── Placeholder helpers ──────────────────────────────────────────────
    def _clear_placeholder(self, event, entry_wrap):
        entry_wrap.config(bg=self.ACCENT)
        if self.city_entry.get() == "Enter city name...":
            self.city_entry.delete(0, tk.END)
            self.city_entry.config(fg=self.TEXT)

    def _restore_placeholder(self, event, entry_wrap):
        entry_wrap.config(bg=self.BORDER)
        if not self.city_entry.get().strip():
            self.city_entry.insert(0, "Enter city name...")
            self.city_entry.config(fg=self.MUTED)

    # ── Logic wrappers (unchanged logic) ─────────────────────────────────
    def _fetch_wrapper(self):
        city = self.city_entry.get().strip()
        if not city or city == "Enter city name...":
            messagebox.showwarning("Input Error", "Please enter a city name")
            return
        self._set_status("Fetching weather data...", self.ORANGE)
        thread = threading.Thread(target=self._fetch_and_display, args=(city,))
        thread.daemon = True
        thread.start()

    def _fetch_and_display(self, city):
        weather_data = fetch_weather(city)
        if weather_data:
            self.current_weather = weather_data
            self.temp_var.set(f"{weather_data['temperature']}°C")
            self.humidity_var.set(f"{weather_data['humidity']}%")
            self.condition_var.set(weather_data['condition'])
            self.date_var.set(weather_data['date'])
            self.sidebar_city_var.set(weather_data['city'])
            self._set_status(f"✓  Weather loaded for {weather_data['city']}", self.GREEN)
        else:
            self.current_weather = None
            self._set_status("✗  Failed to fetch weather data", self.RED)

    def _set_status(self, msg, color):
        self.status_var.set(msg)
        self._status_dot.config(fg=color)

    def _save_record(self):
        if not self.current_weather:
            messagebox.showwarning("No Data", "Please fetch weather data first")
            return
        success = save_weather_to_db(
            self.current_weather['date'],
            self.current_weather['city'],
            self.current_weather['temperature'],
            self.current_weather['humidity'],
            self.current_weather['condition']
        )
        if success:
            messagebox.showinfo("Saved", f"Record for {self.current_weather['city']} saved!")
            self._set_status(f"✓  Record saved for {self.current_weather['city']}", self.GREEN)
        else:
            self._set_status("✗  Failed to save record", self.RED)

    # ── Records Window ────────────────────────────────────────────────────
    def _show_records(self):
        win = tk.Toplevel(self.root)
        self.records_win = win  # Store window reference
        win.title("Weather Records")
        win.geometry("900x560")
        win.configure(bg=self.BG)
        win.resizable(True, True)

        # Header
        hdr = tk.Frame(win, bg="#0b1120", pady=14, padx=20)
        hdr.pack(fill=tk.X)
        tk.Label(hdr, text="📋  Weather Records", bg="#0b1120", fg=self.TEXT,
                 font=("Segoe UI", 13, "bold")).pack(side=tk.LEFT)

        # Search bar
        sb = make_card(win, bg=self.CARD, pady=10, padx=16)
        sb.pack(fill=tk.X, padx=16, pady=(12, 0))

        search_row = tk.Frame(sb, bg=self.CARD)
        search_row.pack(fill=tk.X)

        tk.Label(search_row, text="Filter:", bg=self.CARD, fg=self.MUTED,
                 font=("Segoe UI", 9)).pack(side=tk.LEFT, padx=(0, 8))

        search_type = tk.StringVar(value="all")
        for val, lbl in [("all", "All"), ("city", "City"), ("date", "Date")]:
            rb = ttk.Radiobutton(search_row, text=lbl, variable=search_type,
                                 value=val, style="Dark.TRadiobutton")
            rb.pack(side=tk.LEFT, padx=4)

        self.search_entry = tk.Entry(search_row, bg=self.CARD2, fg=self.TEXT,
                                     insertbackground=self.ACCENT,
                                     font=("Segoe UI", 9), bd=0,
                                     highlightbackground=self.BORDER,
                                     highlightthickness=1, width=22)
        self.search_entry.pack(side=tk.LEFT, padx=8, ipady=4)

        make_hover_button(
            search_row, "Search",
            lambda: self._load_records(search_type.get()),
            self.BTN_FETCH, self.BTN_FETCH_H,
            font=("Segoe UI", 9, "bold"), padx=12, pady=4
        ).pack(side=tk.LEFT)

        # Treeview
        tree_frame = tk.Frame(win, bg=self.BG)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=16, pady=12)

        vsb = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL)
        hsb = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL)

        self.records_tree = ttk.Treeview(
            tree_frame,
            columns=('ID', 'Date', 'City', 'Temp', 'Humidity', 'Condition'),
            show='headings',
            yscrollcommand=vsb.set, xscrollcommand=hsb.set,
            style="Rec.Treeview"
        )
        vsb.configure(command=self.records_tree.yview)
        hsb.configure(command=self.records_tree.xview)

        col_defs = [
            ('ID', 50, tk.CENTER),
            ('Date', 110, tk.CENTER),
            ('City', 140, tk.W),
            ('Temp', 100, tk.CENTER),
            ('Humidity', 110, tk.CENTER),
            ('Condition', 120, tk.W),
        ]
        for col, width, anchor in col_defs:
            self.records_tree.column(col, width=width, anchor=anchor, stretch=False)
            self.records_tree.heading(col, text=col)

        self.records_tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        tree_frame.rowconfigure(0, weight=1)
        tree_frame.columnconfigure(0, weight=1)

        # Alternate row tags
        self.records_tree.tag_configure("odd",  background=self.CARD)
        self.records_tree.tag_configure("even", background=self.CARD2)

        self._load_records("all")

        # Bottom actions
        act = tk.Frame(win, bg=self.BG, pady=10, padx=16)
        act.pack(fill=tk.X)
        make_hover_button(act, "🗑  Delete Selected", self._delete_selected,
                          self.RED, "#c62828",
                          font=("Segoe UI", 9, "bold"), padx=12, pady=5
                          ).pack(side=tk.LEFT, padx=(0, 8))
        make_hover_button(act, "↺  Refresh", lambda: self._load_records("all"),
                          self.BTN_VIEW, self.BTN_VIEW_H,
                          font=("Segoe UI", 9, "bold"), padx=12, pady=5
                          ).pack(side=tk.LEFT)

    def _load_records(self, search_type):
        for item in self.records_tree.get_children():
            self.records_tree.delete(item)

        if search_type == "all":
            records = get_all_records()
        else:
            val = self.search_entry.get().strip()
            if not val:
                messagebox.showwarning("Input Error", f"Enter a {search_type} to search", parent=self.records_win)
                return
            records = search_records(search_type, val)

        if records:
            for i, rec in enumerate(records):
                tag = "odd" if i % 2 == 0 else "even"
                self.records_tree.insert("", "end", tags=(tag,), values=(
                    rec['id'], rec['date'], rec['city'],
                    f"{rec['temperature']}°C",
                    f"{rec['humidity']}%",
                    rec['condition']
                ))
        else:
            messagebox.showinfo("No Records", "No records found", parent=self.records_win)

    def _delete_selected(self):
        selected = self.records_tree.selection()
        if not selected:
            messagebox.showwarning("Selection Error", "Please select a record to delete", parent=self.records_win)
            return
        record_id = self.records_tree.item(selected[0])['values'][0]
        if messagebox.askyesno("Confirm Delete", "Delete this record permanently?", parent=self.records_win):
            if delete_record(record_id):
                messagebox.showinfo("Deleted", "Record deleted successfully", parent=self.records_win)
                self._load_records("all")
            else:
                messagebox.showerror("Error", "Failed to delete record", parent=self.records_win)

    # ── Graph Window ──────────────────────────────────────────────────────
    def _show_graph(self):
        records = get_all_records()
        if not records:
            messagebox.showwarning("No Data", "No records available to plot")
            return

        win = tk.Toplevel(self.root)
        win.title("Temperature Trend")
        win.geometry("900x560")
        win.configure(bg=self.BG)

        tk.Label(win, text="📈  Temperature Trend Over Time",
                 bg=self.BG, fg=self.TEXT,
                 font=("Segoe UI", 13, "bold")).pack(anchor="w", padx=20, pady=(16, 4))
        tk.Label(win, text=f"{len(records)} records",
                 bg=self.BG, fg=self.MUTED,
                 font=("Segoe UI", 9)).pack(anchor="w", padx=20)

        dates = [str(r['date']) for r in records][::-1]
        temps = [float(r['temperature']) for r in records][::-1]

        BG_FIG  = "#111827"
        BG_PLOT = "#161e30"

        fig = Figure(figsize=(9, 4.5), dpi=100, facecolor=BG_FIG)
        ax  = fig.add_subplot(111)
        ax.set_facecolor(BG_PLOT)
        fig.subplots_adjust(left=0.08, right=0.97, top=0.88, bottom=0.22)

        ax.plot(dates, temps, color=self.ACCENT, linewidth=2.2,
                marker="o", markersize=5, markerfacecolor=self.ACCENT2,
                markeredgewidth=0)
        ax.fill_between(range(len(dates)), temps, alpha=0.12, color=self.ACCENT)

        ax.set_xlabel("Date", color=self.MUTED, fontsize=9, labelpad=8)
        ax.set_ylabel("Temperature (°C)", color=self.MUTED, fontsize=9, labelpad=8)
        ax.set_title("Temperature Trend", color=self.TEXT, fontsize=11, fontweight="bold", pad=12)

        ax.tick_params(colors=self.MUTED, labelsize=8)
        ax.set_xticks(range(len(dates)))
        ax.set_xticklabels(dates, rotation=40, ha="right", fontsize=7, color=self.MUTED)

        for spine in ax.spines.values():
            spine.set_color(self.BORDER)
        ax.grid(axis="y", color=self.BORDER, linewidth=0.6, linestyle="--", alpha=0.5)

        canvas = FigureCanvasTkAgg(fig, master=win)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=16, pady=12)


# ======================== MAIN ========================

def main():
    root = tk.Tk()
    app = WeatherLogRecorder(root)
    root.mainloop()


if __name__ == "__main__":
    main()