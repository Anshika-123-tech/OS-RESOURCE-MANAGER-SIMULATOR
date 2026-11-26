
import json
import os
import pprint
import webbrowser
from pathlib import Path
from tkinter import messagebox

import customtkinter as ctk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from os_simulator.analytics import run_analysis, export_all
from os_simulator.scheduling import get_gantt_timeline

# ============================================================
# CONFIGURATION AND COLOUR THEME
# ============================================================

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "sample_dataset.json"
OUTPUT_DIR = ROOT / "outputs"

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

THEME = {
    "bg": "#F4F2FB",
    "sidebar": "#FFFFFF",
    "card": "#FFFFFF",
    "surface": "#F9F8FD",
    "border": "#E9E6F1",
    "text": "#28253B",
    "muted": "#89859A",

    "purple": "#7662E8",
    "purple_dark": "#5D49D0",
    "purple_soft": "#F0EDFF",

    "blue": "#4388F5",
    "teal": "#20BFA4",
    "orange": "#F39A43",
    "pink": "#E979A8",
    "green": "#28A879",

    "white": "#FFFFFF",
    "banner": "#5545BD"
}


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def find_section(report, *names):
    """Find a section in the analysis report."""

    if not isinstance(report, dict):
        return {}

    normalized = {
        str(key).lower().replace(" ", "_"): value
        for key, value in report.items()
    }

    for name in names:
        key = name.lower().replace(" ", "_")

        if key in normalized:
            return normalized[key]

    return {}


def numeric_items(obj, path=""):
    """Return numeric values and their nested key paths."""

    found = []

    if isinstance(obj, dict):
        for key, value in obj.items():
            new_path = f"{path}/{key}" if path else str(key)

            if isinstance(value, (int, float)) and not isinstance(value, bool):
                found.append((new_path, float(value)))

            elif isinstance(value, (dict, list, tuple)):
                found.extend(numeric_items(value, new_path))

    elif isinstance(obj, (list, tuple)):
        for index, value in enumerate(obj):
            new_path = f"{path}/{index + 1}"

            if isinstance(value, (int, float)) and not isinstance(value, bool):
                found.append((new_path, float(value)))

            elif isinstance(value, (dict, list, tuple)):
                found.extend(numeric_items(value, new_path))

    return found


def select_metrics(data, terms, exclude=()):
    """Select numerical metrics matching the requested terms."""

    result = []

    for path, value in numeric_items(data):
        key = path.split("/")[-1].lower().replace(" ", "_")

        if (
            any(term in key for term in terms)
            and not any(term in key for term in exclude)
        ):
            result.append((path, value))

    return result


def short_name(path):
    """Convert a nested metric path into an algorithm name."""

    parts = [part for part in path.split("/") if part]

    name = (
        parts[-2]
        if len(parts) > 1
        else (parts[-1] if parts else "Result")
    )

    return name.replace("_", " ").replace("-", " ").title()


def best(rows, high=False):
    """Return the best numerical metric."""

    if not rows:
        return None

    values = [value for _, value in rows]

    return max(values) if high else min(values)


def best_entry(rows, high=False):
    """Return the algorithm name and its best metric value."""

    if not rows:
        return None, None

    path, value = (
        max(rows, key=lambda item: item[1])
        if high
        else min(rows, key=lambda item: item[1])
    )

    return short_name(path), value


def display_num(value, suffix=""):
    if value is None:
        return "N/A"

    return f"{value:.2f}{suffix}"


def safe_status(data):
    """Find the Banker's Algorithm safety status."""

    if isinstance(data, dict):
        for key, value in data.items():

            if (
                key.lower() in ("is_safe", "safe_state", "safe")
                and isinstance(value, bool)
            ):
                return "SAFE" if value else "UNSAFE"

            if isinstance(value, str) and value.upper() in ("SAFE", "UNSAFE"):
                return value.upper()

            result = safe_status(value)

            if result != "View analysis":
                return result

    elif isinstance(data, (list, tuple)):
        for value in data:
            result = safe_status(value)

            if result != "View analysis":
                return result

    return "View analysis"


# ============================================================
# MAIN APPLICATION
# ============================================================

class OSResourceManagerGUI(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("OS Resource Manager | Professional Edition")
        self.geometry("1250x800")
        self.minsize(900, 650)
        self.resizable(True, True)

        self.configure(fg_color=THEME["bg"])

        self.report = {}
        self.dataset = {}
        self.current_page = "Dashboard"
        self.nav = {}

        self._scroll_remainder = 0

        self.load_report()
        self.build_layout()
        self.show_dashboard()

    # ========================================================
    # LOAD DATA
    # ========================================================

    def load_report(self):

        try:
            if not DATA_FILE.exists():
                raise FileNotFoundError(
                    f"Dataset not found: {DATA_FILE}"
                )

            with DATA_FILE.open("r", encoding="utf-8") as file:
                self.dataset = json.load(file)

            self.report = run_analysis(self.dataset)

            if not isinstance(self.report, dict):
                raise TypeError(
                    "The analytics module did not return a dictionary."
                )

        except Exception as exc:
            self.report = {}

            messagebox.showerror(
                "Could not load simulation",
                str(exc)
            )

    def cpu_metrics(self):

        return select_metrics(
            find_section(
                self.report,
                "cpu",
                "scheduling",
                "cpu_scheduling"
            ),
            ("avg_wait", "average_wait", "waiting_time"),
            ("turnaround", "completion", "response")
        )

    def memory_metrics(self):

        rows = select_metrics(
            find_section(
                self.report,
                "memory",
                "memory_management"
            ),
            ("utilization",),
            ("unused", "fragmentation")
        )

        return [
            (path, value * 100 if 0 <= value <= 1 else value)
            for path, value in rows
        ]

    def disk_metrics(self):

        return select_metrics(
            find_section(
                self.report,
                "disk",
                "disk_scheduling"
            ),
            (
                "head_movement",
                "total_seek",
                "total_movement",
                "seek_count"
            ),
            ("average", "sequence")
        )

    # ========================================================
    # MAIN WINDOW LAYOUT
    # ========================================================

    def build_layout(self):

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # ---------------- SIDEBAR ----------------

        self.sidebar = ctk.CTkFrame(
            self,
            width=235,
            corner_radius=0,
            fg_color=THEME["sidebar"],
            border_width=1,
            border_color=THEME["border"]
        )

        self.sidebar.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        self.sidebar.grid_propagate(False)

        brand = ctk.CTkFrame(
            self.sidebar,
            fg_color="transparent"
        )

        brand.pack(
            fill="x",
            padx=20,
            pady=(28, 8)
        )

        ctk.CTkLabel(
            brand,
            text="◆",
            text_color=THEME["purple"],
            font=ctk.CTkFont(size=30, weight="bold")
        ).pack(
            side="left",
            padx=(0, 9)
        )

        brand_words = ctk.CTkFrame(
            brand,
            fg_color="transparent"
        )

        brand_words.pack(side="left")

        ctk.CTkLabel(
            brand_words,
            text="OS RESOURCE",
            text_color=THEME["text"],
            font=ctk.CTkFont(size=15, weight="bold")
        ).pack(anchor="w")

        ctk.CTkLabel(
            brand_words,
            text="MANAGER",
            text_color=THEME["text"],
            font=ctk.CTkFont(size=15, weight="bold")
        ).pack(anchor="w")

        ctk.CTkLabel(
            self.sidebar,
            text="PROFESSIONAL EDITION",
            text_color=THEME["muted"],
            font=ctk.CTkFont(size=10, weight="bold")
        ).pack(
            anchor="w",
            padx=24,
            pady=(0, 27)
        )

        # ---------------- NAVIGATION ----------------

        items = [
            ("Dashboard", "▦", self.show_dashboard),
            ("CPU Scheduling", "◷", self.show_cpu),
            ("Memory Management", "▤", self.show_memory),
            ("Deadlock Avoidance", "◇", self.show_deadlock),
            ("Disk Scheduling", "◉", self.show_disk),
            ("Reports & Export", "⇩", self.show_reports)
        ]

        for label, icon, action in items:

            button = ctk.CTkButton(
                self.sidebar,
                text=f"{icon}   {label}",
                height=44,
                corner_radius=10,
                anchor="w",
                font=ctk.CTkFont(size=13),
                fg_color="transparent",
                hover_color=THEME["purple_soft"],
                text_color=THEME["muted"],
                command=action
            )

            button.pack(
                fill="x",
                padx=13,
                pady=4
            )

            self.nav[label] = button

        ctk.CTkFrame(
            self.sidebar,
            fg_color="transparent"
        ).pack(
            fill="both",
            expand=True
        )

        # ---------------- SYSTEM STATUS ----------------

        status = ctk.CTkFrame(
            self.sidebar,
            fg_color="#E7F9F5",
            corner_radius=12
        )

        status.pack(
            fill="x",
            padx=14,
            pady=18
        )

        ctk.CTkLabel(
            status,
            text="●  SYSTEM READY",
            text_color=THEME["green"],
            font=ctk.CTkFont(size=11, weight="bold")
        ).pack(
            anchor="w",
            padx=13,
            pady=(12, 3)
        )

        ctk.CTkLabel(
            status,
            text="Simulation engine active",
            text_color=THEME["muted"],
            font=ctk.CTkFont(size=10)
        ).pack(
            anchor="w",
            padx=13,
            pady=(0, 12)
        )

        # ---------------- MAIN CONTENT ----------------

        self.main = ctk.CTkFrame(
            self,
            fg_color=THEME["bg"],
            corner_radius=0
        )

        self.main.grid(
            row=0,
            column=1,
            sticky="nsew"
        )

        self.main.grid_columnconfigure(0, weight=1)
        self.main.grid_rowconfigure(1, weight=1)

        # ---------------- TOP BAR ----------------

        top = ctk.CTkFrame(
            self.main,
            height=70,
            corner_radius=0,
            fg_color=THEME["card"],
            border_width=1,
            border_color=THEME["border"]
        )

        top.grid(
            row=0,
            column=0,
            sticky="ew"
        )

        top.grid_columnconfigure(0, weight=1)

        self.page_title = ctk.CTkLabel(
            top,
            text="Dashboard",
            text_color=THEME["text"],
            font=ctk.CTkFont(size=21, weight="bold")
        )

        self.page_title.grid(
            row=0,
            column=0,
            padx=26,
            pady=18,
            sticky="w"
        )

        ctk.CTkEntry(
            top,
            width=190,
            height=34,
            placeholder_text="⌕  Search modules...",
            fg_color=THEME["surface"],
            border_color=THEME["border"]
        ).grid(
            row=0,
            column=1,
            padx=10,
            pady=17
        )

        ctk.CTkButton(
            top,
            text="↻",
            width=40,
            height=35,
            fg_color=THEME["purple_soft"],
            hover_color="#E3DEFF",
            text_color=THEME["purple"],
            font=ctk.CTkFont(size=19, weight="bold"),
            command=self.refresh
        ).grid(
            row=0,
            column=2,
            padx=(0, 22),
            pady=17
        )

        # ---------------- SCROLLABLE CONTENT ----------------

        self.content = ctk.CTkScrollableFrame(
            self.main,
            fg_color=THEME["bg"],
            corner_radius=0,
            scrollbar_button_color="#C6BDFB",
            scrollbar_button_hover_color=THEME["purple"]
        )

        self.content.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=18,
            pady=16
        )

        self.content.grid_columnconfigure(0, weight=1)

        # Bind mouse wheel once. Do not duplicate Enter bindings.
        self.content.bind(
            "<Enter>",
            self.enable_mousewheel
        )

        self.content.bind(
            "<Leave>",
            self.disable_mousewheel
        )

    # ========================================================
    # SCROLLING
    # ========================================================

    def enable_mousewheel(self, event=None):

        self.bind_all(
            "<MouseWheel>",
            self.mousewheel_scroll
        )

    def disable_mousewheel(self, event=None):

        self.unbind_all("<MouseWheel>")
        self._scroll_remainder = 0

    def mousewheel_scroll(self, event):

        try:
            if event.delta == 0:
                return "break"

            self._scroll_remainder += event.delta

            units = int(self._scroll_remainder / 120)

            if units != 0:
                self._scroll_remainder -= units * 120

                self.content._parent_canvas.yview_scroll(
                    -units,
                    "units"
                )

            return "break"

        except Exception:
            return "break"

    # ========================================================
    # NAVIGATION
    # ========================================================

    def set_page(self, name, title):

        self.current_page = name

        self.page_title.configure(text=title)

        for label, button in self.nav.items():

            active = label == name

            button.configure(
                fg_color=(
                    THEME["purple"]
                    if active
                    else "transparent"
                ),
                text_color=(
                    THEME["white"]
                    if active
                    else THEME["muted"]
                ),
                hover_color=(
                    THEME["purple_dark"]
                    if active
                    else THEME["purple_soft"]
                )
            )

        self.content._parent_canvas.yview_moveto(0)

    def clear_content(self):

        for child in self.content.winfo_children():
            child.destroy()

    def page_heading(self, title, subtitle):

        area = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        area.pack(
            fill="x",
            padx=4,
            pady=(2, 15)
        )

        ctk.CTkLabel(
            area,
            text=title,
            text_color=THEME["text"],
            font=ctk.CTkFont(size=24, weight="bold")
        ).pack(anchor="w")

        ctk.CTkLabel(
            area,
            text=subtitle,
            text_color=THEME["muted"],
            font=ctk.CTkFont(size=12)
        ).pack(
            anchor="w",
            pady=(4, 0)
        )

    # ========================================================
    # REUSABLE DASHBOARD COMPONENTS
    # ========================================================

    def metric_card(self, parent, title, value, note, accent):

        card = ctk.CTkFrame(
            parent,
            fg_color=THEME["card"],
            corner_radius=13,
            border_width=1,
            border_color=THEME["border"]
        )

        card.grid_columnconfigure(0, weight=1)

        ctk.CTkFrame(
            card,
            height=4,
            fg_color=accent,
            corner_radius=4
        ).grid(
            row=0,
            column=0,
            sticky="ew",
            padx=13,
            pady=(12, 0)
        )

        ctk.CTkLabel(
            card,
            text=title.upper(),
            text_color=THEME["muted"],
            font=ctk.CTkFont(size=10, weight="bold")
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=16,
            pady=(12, 3)
        )

        ctk.CTkLabel(
            card,
            text=str(value),
            text_color=accent,
            font=ctk.CTkFont(size=25, weight="bold")
        ).grid(
            row=2,
            column=0,
            sticky="w",
            padx=16,
            pady=2
        )

        ctk.CTkLabel(
            card,
            text=note,
            text_color=THEME["muted"],
            font=ctk.CTkFont(size=10)
        ).grid(
            row=3,
            column=0,
            sticky="w",
            padx=16,
            pady=(2, 15)
        )

        return card

    def panel(self, parent, title, subtitle=None):

        box = ctk.CTkFrame(
            parent,
            fg_color=THEME["card"],
            corner_radius=13,
            border_width=1,
            border_color=THEME["border"]
        )

        ctk.CTkLabel(
            box,
            text=title,
            text_color=THEME["text"],
            font=ctk.CTkFont(size=15, weight="bold")
        ).pack(
            anchor="w",
            padx=17,
            pady=(15, 2)
        )

        if subtitle:

            ctk.CTkLabel(
                box,
                text=subtitle,
                text_color=THEME["muted"],
                font=ctk.CTkFont(size=10)
            ).pack(
                anchor="w",
                padx=17,
                pady=(0, 7)
            )

        return box

    # ========================================================
    # CHART COMPONENT
    # ========================================================

    def bar_chart(
        self,
        parent,
        rows,
        title,
        color,
        suffix=""
    ):

        box = self.panel(parent, title)

        box.pack(
            fill="both",
            expand=True,
            padx=6,
            pady=6
        )

        if not rows:

            ctk.CTkLabel(
                box,
                text="No matching metric values found.",
                text_color=THEME["muted"]
            ).pack(
                padx=15,
                pady=35
            )

            return

        labels = [
            short_name(path)
            for path, _ in rows
        ]

        values = [
            value
            for _, value in rows
        ]

        fig = Figure(
            figsize=(4.1, 2.6),
            dpi=90
        )

        fig.patch.set_facecolor(THEME["card"])

        ax = fig.add_subplot(111)
        ax.set_facecolor(THEME["card"])

        bars = ax.bar(
            range(len(values)),
            values,
            color=color,
            width=0.58
        )

        ax.set_xticks(range(len(labels)))

        ax.set_xticklabels(
            labels,
            rotation=22,
            ha="right",
            fontsize=8
        )

        ax.tick_params(
            axis="both",
            labelsize=8,
            colors=THEME["muted"]
        )

        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

        ax.spines["left"].set_color(THEME["border"])
        ax.spines["bottom"].set_color(THEME["border"])

        ax.grid(
            axis="y",
            linestyle="--",
            alpha=0.35,
            color=THEME["border"]
        )

        ax.set_axisbelow(True)

        for bar, value in zip(bars, values):

            ax.annotate(
                f"{value:g}{suffix}",
                (
                    bar.get_x() + bar.get_width() / 2,
                    bar.get_height()
                ),
                xytext=(0, 3),
                textcoords="offset points",
                ha="center",
                va="bottom",
                fontsize=7,
                color=THEME["muted"]
            )

        fig.tight_layout(pad=1.4)

        canvas = FigureCanvasTkAgg(
            fig,
            master=box
        )

        canvas.draw()

        canvas.get_tk_widget().pack(
            fill="both",
            expand=True,
            padx=8,
            pady=(0, 8)
        )

    # ========================================================
    # DASHBOARD PAGE
    # ========================================================

    def show_dashboard(self):

        self.set_page(
            "Dashboard",
            "Dashboard Overview"
        )

        self.clear_content()

        self.page_heading(
            "System Dashboard",
            "A colourful overview of operating-system resources and algorithm performance."
        )

        cpu = self.cpu_metrics()
        memory = self.memory_metrics()
        disk = self.disk_metrics()

        deadlock = safe_status(
            find_section(
                self.report,
                "deadlock",
                "deadlock_avoidance"
            )
        )

        # Find the best algorithm names and values.
        cpu_name, cpu_value = best_entry(cpu)

        memory_name, memory_value = best_entry(
            memory,
            high=True
        )

        disk_name, disk_value = best_entry(disk)

        # Disk algorithms can have tied results.
        disk_winners = [
            short_name(path)
            for path, value in disk
            if disk_value is not None and value == disk_value
        ]

        disk_name = (
            " / ".join(disk_winners)
            if disk_winners
            else "N/A"
        )

        # ---------------- KPI CARDS ----------------
        # ---------------- RESPONSIVE KPI CARDS ----------------

        cards = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )
        cards.pack(fill="x", pady=(0, 12))

        cards.grid_columnconfigure(0, weight=1, uniform="kpi")
        cards.grid_columnconfigure(1, weight=1, uniform="kpi")

        specs = [
            (
                "Best CPU Algorithm",
                display_num(best(cpu)),
                "Lowest average waiting time",
                THEME["purple"]
            ),
            (
                "Memory Utilization",
                display_num(best(memory, True), "%"),
                "Highest reported utilization",
                THEME["teal"]
            ),
            (
                "Deadlock Status",
                deadlock,
                "Banker's safety result",
                THEME["orange"]
            ),
            (
                "Best Disk Algorithm",
                display_num(best(disk)),
                "Lowest reported head movement",
                THEME["blue"]
            )
        ]

        for i, spec in enumerate(specs):
            row = i // 2
            column = i % 2

            self.metric_card(
                cards,
                *spec
            ).grid(
                row=row,
                column=column,
                sticky="nsew",
                padx=6,
                pady=5
            )
       
        # ---------------- PURPLE BANNER ----------------

        banner = ctk.CTkFrame(
            self.content,
            fg_color=THEME["banner"],
            corner_radius=14
        )

        banner.pack(
            fill="x",
            padx=6,
            pady=(2, 14)
        )

        banner.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            banner,
            text="RESOURCE MANAGEMENT ANALYTICS",
            text_color="#E7E2FF",
            font=ctk.CTkFont(size=10, weight="bold")
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=22,
            pady=(17, 4)
        )

        ctk.CTkLabel(
            banner,
            text="Measure. Compare. Optimise.",
            text_color="white",
            font=ctk.CTkFont(size=23, weight="bold")
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=22,
            pady=(0, 4)
        )

        ctk.CTkLabel(
            banner,
            text="Explore scheduling, memory allocation, deadlock avoidance and disk performance.",
            text_color="#E7E2FF",
            font=ctk.CTkFont(size=11)
        ).grid(
            row=2,
            column=0,
            sticky="w",
            padx=22,
            pady=(0, 17)
        )

        ctk.CTkLabel(
            banner,
            text="✦",
            text_color="#D6CEFF",
            font=ctk.CTkFont(size=44, weight="bold")
        ).grid(
            row=0,
            column=1,
            rowspan=3,
            padx=36
        )

        # ---------------- PERFORMANCE CHARTS ----------------

        charts = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        charts.pack(
            fill="both",
            expand=True,
            pady=2
        )

        self.bar_chart(
            charts,
            cpu,
            "CPU Waiting Time",
            THEME["purple"]
        )

        self.bar_chart(
            charts,
            memory,
            "Memory Utilization",
            THEME["teal"],
            "%"
        )

        self.bar_chart(
            charts,
            disk,
            "Disk Head Movement",
            THEME["orange"]
        )

        # ---------------- MODULE OVERVIEW ----------------

        modules = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        modules.pack(
            fill="x",
            pady=(10, 15)
        )

        for index in range(4):
            modules.grid_columnconfigure(index, weight=1)
            modules.grid_columnconfigure(0, weight=1, uniform="modules")
            modules.grid_columnconfigure(1, weight=1, uniform="modules")

        module_data = [
            (
                "CPU SCHEDULING",
                "4 algorithms",
                THEME["purple"]
            ),
            (
                "MEMORY MANAGEMENT",
                "3 allocation strategies",
                THEME["teal"]
            ),
            (
                "DEADLOCK AVOIDANCE",
                "Banker's Algorithm",
                THEME["orange"]
            ),
            (
                "DISK SCHEDULING",
                "4 algorithms",
                THEME["blue"]
            )
        ]

        for index, (name, subtitle, accent) in enumerate(module_data):

            tile = ctk.CTkFrame(
                modules,
                fg_color=THEME["card"],
                corner_radius=12,
                border_width=1,
                border_color=THEME["border"]
            )

            tile.grid(
                row=0,
                column=index,
                sticky="nsew",
                padx=6,
                pady=5
            )

            ctk.CTkLabel(
                tile,
                text="●",
                text_color=accent,
                font=ctk.CTkFont(size=19)
            ).pack(
                anchor="w",
                padx=14,
                pady=(12, 0)
            )

            ctk.CTkLabel(
                tile,
                text=name,
                text_color=THEME["text"],
                font=ctk.CTkFont(size=10, weight="bold")
            ).pack(
                anchor="w",
                padx=14,
                pady=(5, 2)
            )

            ctk.CTkLabel(
                tile,
                text=subtitle,
                text_color=THEME["muted"],
                font=ctk.CTkFont(size=10)
            ).pack(
                anchor="w",
                padx=14,
                pady=(0, 13)
            )

    # ========================================================
    # MODULE DETAIL PAGES
    # ========================================================

    def show_detail(
        self,
        nav_name,
        title,
        subtitle,
        data
    ):

        self.set_page(
            nav_name,
            title
        )

        self.clear_content()

        self.page_heading(
            title,
            subtitle
        )

        summary = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        summary.pack(
            fill="x",
            pady=(0, 12)
        )

        summary.grid_columnconfigure((0, 1), weight=1)

        count = (
            len(data)
            if isinstance(data, (dict, list, tuple))
            else 0
        )

        self.metric_card(
            summary,
            "Module",
            nav_name,
            "Simulation analysis section",
            THEME["purple"]
        ).grid(
            row=0,
            column=0,
            sticky="ew",
            padx=6
        )

        self.metric_card(
            summary,
            "Top-level entries",
            count,
            "Items in the returned result",
            THEME["teal"]
        ).grid(
            row=0,
            column=1,
            sticky="ew",
            padx=6
        )

        panel = self.panel(
            self.content,
            "Detailed Analysis",
            "Values returned by the simulation engine"
        )

        panel.pack(
            fill="both",
            expand=True,
            padx=5,
            pady=5
        )

        text = ctk.CTkTextbox(
            panel,
            height=480,
            wrap="word",
            fg_color=THEME["surface"],
            text_color=THEME["text"],
            border_width=1,
            border_color=THEME["border"],
            font=ctk.CTkFont(
                family="Consolas",
                size=12
            )
        )

        text.pack(
            fill="both",
            expand=True,
            padx=14,
            pady=(8, 15)
        )

        text.insert(
            "1.0",
            pprint.pformat(
                data or {"message": "No data available."},
                indent=2,
                width=100,
                sort_dicts=False
            )
        )

        text.configure(state="disabled")

    # ---------------- CPU ----------------

    
    def show_cpu(self):
        self.set_page(
            "CPU Scheduling",
            "CPU Scheduling Analysis"
        )
        self.clear_content()

        self.page_heading(
            "CPU Scheduling Visualizer",
            "Compare scheduling algorithms and visualize process execution."
        )

        controls = self.panel(
            self.content,
            "Simulation Controls",
            "Choose an algorithm and configure its time quantum."
        )
        controls.pack(fill="x", padx=5, pady=6)

        control_row = ctk.CTkFrame(
            controls,
            fg_color="transparent"
        )
        control_row.pack(
            fill="x",
            padx=15,
            pady=12
        )

        ctk.CTkLabel(
            control_row,
            text="Algorithm",
            text_color=THEME["text"]
        ).pack(side="left", padx=(0, 8))

        self.cpu_algorithm = ctk.CTkOptionMenu(
            control_row,
            values=["FCFS", "SJF", "Round Robin", "Priority"],
            width=160,
            fg_color=THEME["purple"],
            button_color=THEME["purple_dark"],
            command=lambda value: self.update_quantum_visibility()
        )
        self.cpu_algorithm.set("FCFS")
        self.cpu_algorithm.pack(side="left", padx=5)

        self.quantum_label = ctk.CTkLabel(
            control_row,
            text="Time Quantum",
            text_color=THEME["text"]
        )
        self.quantum_label.pack(side="left", padx=(15, 5))

        self.quantum_entry = ctk.CTkEntry(
            control_row,
            width=65,
            placeholder_text="2"
        )
        self.quantum_entry.insert(0, "2")
        self.quantum_entry.pack(side="left", padx=5)

        ctk.CTkButton(
            control_row,
            text="▶  Run Simulation",
            height=36,
            fg_color=THEME["purple"],
            hover_color=THEME["purple_dark"],
            command=self.run_cpu_gantt
        ).pack(side="left", padx=(15, 5))

        self.update_quantum_visibility()

        self.cpu_chart_panel = self.panel(
            self.content,
            "CPU Execution Gantt Chart",
            "Each coloured block represents a period of CPU execution."
        )
        self.cpu_chart_panel.pack(
            fill="both",
            expand=True,
            padx=5,
            pady=8
        )

        self.cpu_chart_area = ctk.CTkFrame(
            self.cpu_chart_panel,
            fg_color="transparent"
        )
        self.cpu_chart_area.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=12
        )

        self.cpu_result_label = ctk.CTkLabel(
            self.cpu_chart_panel,
            text="Select an algorithm and run the simulation.",
            text_color=THEME["muted"]
        )
        self.cpu_result_label.pack(
            anchor="w",
            padx=17,
            pady=(0, 14)
        )

        self.run_cpu_gantt()

    def update_quantum_visibility(self):
        if not hasattr(self, "quantum_entry"):
            return

        is_rr = self.cpu_algorithm.get() == "Round Robin"

        if is_rr:
            self.quantum_label.pack(side="left", padx=(15, 5))
            self.quantum_entry.pack(side="left", padx=5)
        else:
            self.quantum_label.pack_forget()
            self.quantum_entry.pack_forget()

    
    def run_cpu_gantt(self):
        try:
            processes = self.dataset.get("processes", [])

            if not processes:
                raise ValueError("No processes found in the dataset.")

            algorithm = self.cpu_algorithm.get()
            quantum = 2

            if algorithm == "Round Robin":
                quantum = int(self.quantum_entry.get())
                if quantum <= 0:
                    raise ValueError("Time quantum must be greater than zero.")

            timeline = get_gantt_timeline(processes, algorithm, quantum)

            if not timeline:
                raise ValueError("No execution timeline was generated.")

            for widget in self.cpu_chart_area.winfo_children():
                widget.destroy()

            # Soft pastel palette inspired by your reference image.
            palette = [
                "#78A9E8",  # Pastel blue
                "#CE63CF",  # Pastel purple-pink
                "#A183D9",  # Lavender
                "#EF789F",  # Soft pink
                "#FFD0CC",  # Light coral
                "#B1C9DF",  # Powder blue
                "#80CDBD",  # Mint
                "#F2B77D"   # Peach
            ]

            process_colors = {}
            color_index = 0

            for item in timeline:
                pid = item["pid"]
                if pid != "IDLE" and pid not in process_colors:
                    process_colors[pid] = palette[color_index % len(palette)]
                    color_index += 1

            # Calculate chart dimensions.
            end_time = max(item["end"] for item in timeline)
            boundaries = sorted(set(
                [item["start"] for item in timeline]
                + [item["end"] for item in timeline]
            ))

            fig = Figure(figsize=(11, 3.2), dpi=100)
            fig.patch.set_facecolor("#FFF7F7")

            ax = fig.add_subplot(111)
            ax.set_facecolor("#FFF7F7")

            # Timeline background.
            ax.barh(
                0, max(end_time, 1),
                left=0,
                height=0.54,
                color="#FFFFFF",
                edgecolor="none",
                zorder=1
            )

            # Draw individual execution blocks.
            for item in timeline:
                pid = item["pid"]
                start = item["start"]
                end = item["end"]
                duration = end - start

                color = (
                    "#E7E3EB" if pid == "IDLE"
                    else process_colors[pid]
                )

                ax.barh(
                    0,
                    duration,
                    left=start,
                    height=0.54,
                    color=color,
                    edgecolor="#FFFFFF",
                    linewidth=2.2,
                    zorder=3
                )

                # Process label inside each block.
                if duration >= max(end_time * 0.035, 0.25):
                    ax.text(
                        start + duration / 2,
                        0,
                        pid,
                        ha="center",
                        va="center",
                        fontsize=9,
                        fontweight="bold",
                        color="#FFFFFF" if pid != "IDLE" else "#514D5C",
                        zorder=4
                    )

            # Time boundaries.
            for boundary in boundaries:
                ax.axvline(
                    boundary,
                    color="#DCD7E2",
                    linewidth=0.8,
                    linestyle="--",
                    alpha=0.75,
                    zorder=0
                )

            ax.set_xlim(0, max(end_time, 1))
            ax.set_ylim(-0.75, 0.75)
            ax.set_yticks([])

            ax.set_xticks(boundaries)
            ax.set_xlabel(
                "EXECUTION TIME",
                fontsize=9,
                color="#89859A",
                labelpad=12
            )

            ax.set_title(
                f"{algorithm} — CPU EXECUTION TIMELINE",
                fontsize=13,
                fontweight="bold",
                color="#28253B",
                pad=20
            )

            ax.tick_params(
                axis="x",
                labelsize=8,
                colors="#777386",
                length=0,
                pad=9
            )

            # Remove unnecessary chart borders.
            for spine in ax.spines.values():
                spine.set_visible(False)

            ax.grid(False)
            fig.subplots_adjust(
                left=0.035,
                right=0.985,
                top=0.78,
                bottom=0.30
            )

            canvas = FigureCanvasTkAgg(
                fig,
                master=self.cpu_chart_area
            )
            canvas.draw()

            canvas.get_tk_widget().pack(
                fill="both",
                expand=True
            )

            # Execution summary.
            timeline_text = "   |   ".join(
                f'{item["pid"]}: {item["start"]}–{item["end"]}'
                for item in timeline
            )

            self.cpu_result_label.configure(
                text=f"Execution order: {timeline_text}"
            )

        except Exception as exc:
            messagebox.showerror(
                "CPU Simulation Error",
                str(exc)
            )


    # ---------------- MEMORY ----------------

    def show_memory(self):

        self.show_detail(
            "Memory Management",
            "Memory Management Analysis",
            "Compare First Fit, Best Fit and Worst Fit allocation.",
            find_section(
                self.report,
                "memory",
                "memory_management"
            )
        )

    # ---------------- DEADLOCK ----------------

    def show_deadlock(self):

        self.show_detail(
            "Deadlock Avoidance",
            "Deadlock Avoidance Analysis",
            "Inspect Banker's Algorithm safety and resource matrices.",
            find_section(
                self.report,
                "deadlock",
                "deadlock_avoidance"
            )
        )

    # ---------------- DISK ----------------

    def show_disk(self):

        self.show_detail(
            "Disk Scheduling",
            "Disk Scheduling Analysis",
            "Compare FCFS, SSTF, SCAN and C-SCAN disk scheduling.",
            find_section(
                self.report,
                "disk",
                "disk_scheduling"
            )
        )

    # ========================================================
    # REPORTS AND EXPORT
    # ========================================================

    def show_reports(self):

        self.set_page(
            "Reports & Export",
            "Reports & Export Center"
        )

        self.clear_content()

        self.page_heading(
            "Reports & Export",
            "Generate JSON, CSV, HTML and chart files for your project submission."
        )

        # ---------------- GENERATE REPORTS ----------------

        panel = self.panel(
            self.content,
            "Generate Complete Report",
            "All generated files will be saved in the project outputs folder."
        )

        panel.pack(
            fill="x",
            padx=5,
            pady=6
        )

        ctk.CTkButton(
            panel,
            text="✦  Generate All Reports",
            height=43,
            width=230,
            fg_color=THEME["purple"],
            hover_color=THEME["purple_dark"],
            command=self.generate_reports
        ).pack(
            anchor="w",
            padx=17,
            pady=(8, 17)
        )

        # ---------------- OUTPUT FILES ----------------

        files_panel = self.panel(
            self.content,
            "Output Files",
            "Current report files and their status"
        )

        files_panel.pack(
            fill="x",
            padx=5,
            pady=6
        )

        files = [
            "simulation_report.json",
            "algorithm_comparison.csv",
            "simulation_report.html",
            "cpu_waiting_time.png",
            "memory_utilization.png",
            "disk_head_movement.png"
        ]

        for filename in files:

            row = ctk.CTkFrame(
                files_panel,
                fg_color="transparent"
            )

            row.pack(
                fill="x",
                padx=17,
                pady=5
            )

            ready = (OUTPUT_DIR / filename).exists()

            ctk.CTkLabel(
                row,
                text=filename,
                text_color=THEME["text"],
                font=ctk.CTkFont(size=12)
            ).pack(side="left")

            ctk.CTkLabel(
                row,
                text="● Ready" if ready else "○ Not generated",
                text_color=(
                    THEME["green"]
                    if ready
                    else THEME["muted"]
                ),
                font=ctk.CTkFont(size=10)
            ).pack(side="right")

        actions = ctk.CTkFrame(
            files_panel,
            fg_color="transparent"
        )

        actions.pack(
            anchor="w",
            padx=13,
            pady=15
        )

        ctk.CTkButton(
            actions,
            text="Open Output Folder",
            width=170,
            fg_color=THEME["blue"],
            hover_color="#3274D8",
            command=self.open_output_folder
        ).pack(
            side="left",
            padx=4
        )

        ctk.CTkButton(
            actions,
            text="Open HTML Report",
            width=170,
            fg_color=THEME["teal"],
            hover_color="#159A85",
            command=self.open_html_report
        ).pack(
            side="left",
            padx=4
        )

    # ========================================================
    # REPORT GENERATION
    # ========================================================

    def generate_reports(self):

        try:
            OUTPUT_DIR.mkdir(
                parents=True,
                exist_ok=True
            )

            export_all(
                self.report,
                output_dir=OUTPUT_DIR
            )

            messagebox.showinfo(
                "Reports generated",
                f"All reports generated.\n\n{OUTPUT_DIR}"
            )

            self.show_reports()

        except Exception as exc:

            messagebox.showerror(
                "Export error",
                str(exc)
            )

    def open_output_folder(self):

        OUTPUT_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        try:
            os.startfile(str(OUTPUT_DIR))

        except Exception as exc:

            messagebox.showerror(
                "Folder error",
                str(exc)
            )

    def open_html_report(self):

        report_file = OUTPUT_DIR / "simulation_report.html"

        if not report_file.exists():

            messagebox.showwarning(
                "Report not found",
                "Generate the reports first."
            )

            return

        webbrowser.open(
            report_file.resolve().as_uri()
        )

    # ========================================================
    # REFRESH
    # ========================================================

    def refresh(self):

        self.load_report()

        page = self.current_page

        if page == "CPU Scheduling":
            self.show_cpu()

        elif page == "Memory Management":
            self.show_memory()

        elif page == "Deadlock Avoidance":
            self.show_deadlock()

        elif page == "Disk Scheduling":
            self.show_disk()

        elif page == "Reports & Export":
            self.show_reports()

        else:
            self.show_dashboard()


# ============================================================
# LAUNCH APPLICATION
# ============================================================

def launch_gui():

    app = OSResourceManagerGUI()
    app.mainloop()


if __name__ == "__main__":
    launch_gui()
