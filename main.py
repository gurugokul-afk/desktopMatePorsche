import json
import math
import random
import tkinter as tk
from pathlib import Path

from PIL import Image, ImageTk


# ============================================================
# 🏎️ PORSCHE DESKTOP PET
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
IMAGE_PATH = BASE_DIR / "porsche.png"
SETTINGS_PATH = BASE_DIR / "settings.json"

# -----------------------------
# CAR SETTINGS
# -----------------------------

CAR_MAX_W = 180
CAR_MAX_H = 90

MAX_SPEED = 8.5
ACCELERATION = 0.22
BRAKING = 0.35

MOUSE_DISTANCE = 70

ENVIRONMENTS = [
    "Garage",
    "Highway",
    "Track",
    "Off"
]

DEFAULT_SETTINGS = {
    "environment": "Garage",

    "headlights": True,
    "smoke": True,
    "flame": True,
    "speed_effects": True,
    "ghost": True,

    "start_with_windows": False,

    "distance": 0,
    "edge_turns": 0,
    "launches": 0,

    "best_time": None,
    "best_run": None,
}


# ============================================================
# SETTINGS
# ============================================================

def load_settings():

    settings = DEFAULT_SETTINGS.copy()

    try:
        if SETTINGS_PATH.exists():
            saved = json.loads(
                SETTINGS_PATH.read_text(
                    encoding="utf-8"
                )
            )

            settings.update(saved)

    except Exception:
        pass

    return settings


settings = load_settings()


def save_settings():

    try:
        SETTINGS_PATH.write_text(
            json.dumps(
                settings,
                indent=2
            ),
            encoding="utf-8"
        )

    except Exception as error:
        print("Settings save error:", error)


# ============================================================
# WINDOWS STARTUP
# ============================================================

APP_NAME = "PorscheDesktopPet"


def set_startup(enabled):

    try:

        import winreg
        import sys

        startup_key = (
            r"Software\Microsoft\Windows"
            r"\CurrentVersion\Run"
        )

        pythonw = Path(
            sys.executable
        ).with_name("pythonw.exe")

        command = (
            f'"{pythonw}" '
            f'"{Path(__file__).resolve()}"'
        )

        with winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            startup_key,
            0,
            winreg.KEY_SET_VALUE
        ) as key:

            if enabled:

                winreg.SetValueEx(
                    key,
                    APP_NAME,
                    0,
                    winreg.REG_SZ,
                    command
                )

            else:

                try:

                    winreg.DeleteValue(
                        key,
                        APP_NAME
                    )

                except FileNotFoundError:
                    pass

        settings["start_with_windows"] = enabled
        save_settings()

        return True

    except Exception as error:

        print(
            "Windows startup error:",
            error
        )

        return False


# ============================================================
# WINDOW
# ============================================================

root = tk.Tk()

root.title(
    "Porsche Desktop Pet"
)

root.overrideredirect(True)

root.attributes(
    "-topmost",
    True
)

root.configure(
    bg="white"
)

try:

    root.wm_attributes(
        "-transparentcolor",
        "white"
    )

except tk.TclError:
    pass


screen_width = root.winfo_screenwidth()
screen_height = root.winfo_screenheight()


# ============================================================
# PORSCHE IMAGE
# ============================================================

if not IMAGE_PATH.exists():

    raise SystemExit(
        "\n❌ porsche.png not found!\n\n"
        "Put porsche.png next to main.py:\n\n"
        f"{BASE_DIR}\\porsche.png\n"
    )


base_image = Image.open(
    IMAGE_PATH
).convert("RGBA")

bbox = base_image.getbbox()
if bbox:
    base_image = base_image.crop(bbox)


base_image.thumbnail(
    (
        CAR_MAX_W,
        CAR_MAX_H
    ),
    Image.Resampling.LANCZOS
)

# Make the resized Porsche slightly wider without increasing its height.
new_width = int(base_image.width * 1.08)
base_image = base_image.resize(
    (new_width, base_image.height),
    Image.Resampling.LANCZOS
)

CAR_WIDTH = base_image.width
CAR_HEIGHT = base_image.height


photo_right = ImageTk.PhotoImage(
    base_image
)


photo_left = ImageTk.PhotoImage(
    base_image.transpose(
        Image.Transpose.FLIP_LEFT_RIGHT
    )
)


# ============================================================
# GHOST IMAGE
# ============================================================

def make_ghost(image):

    ghost = image.copy()

    alpha = ghost.getchannel("A")

    alpha = alpha.point(
        lambda value:
        int(value * 0.20)
    )

    ghost.putalpha(alpha)

    return ghost


ghost_photo_right = ImageTk.PhotoImage(
    make_ghost(base_image)
)

ghost_photo_left = ImageTk.PhotoImage(
    make_ghost(
        base_image.transpose(
            Image.Transpose.FLIP_LEFT_RIGHT
        )
    )
)


# ============================================================
# DESKTOP POSITION
# ============================================================

TRAIL_WIDTH = 360

WINDOW_WIDTH = (
    CAR_WIDTH +
    TRAIL_WIDTH * 2
)

WINDOW_HEIGHT = (
    CAR_HEIGHT +
    105
)


car_x = max(
    0,
    (screen_width - CAR_WIDTH) // 2
)

car_y = (
    screen_height -
    CAR_HEIGHT -
    35
)


direction = 1

speed = 0

moving = False

was_near = False

suspension = 0

# Track markings scroll backward while the Porsche moves forward.
track_offset = 0.0


# ============================================================
# RUN / GHOST DATA
# ============================================================

run_frames = []

ghost_index = 0


# ============================================================
# EFFECT PARTICLES
# ============================================================

smoke_particles = []

flame_particles = []

spark_particles = []

skid_marks = []


# ============================================================
# CANVAS
# ============================================================

canvas = tk.Canvas(
    root,
    width=WINDOW_WIDTH,
    height=WINDOW_HEIGHT,
    bg="white",
    highlightthickness=0,
    bd=0
)

canvas.pack()


# ============================================================
# POSITION
# ============================================================

def position_window():

    root.geometry(
        f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}"
        f"+{int(car_x - TRAIL_WIDTH)}"
        f"+{int(car_y - 30)}"
    )


def road_y():

    return (
        32 +
        CAR_HEIGHT +
        10
    )


# ============================================================
# ENVIRONMENT
# ============================================================

def draw_environment():

    canvas.delete(
        "environment"
    )

    y = road_y()
    environment = settings["environment"]

    if environment == "Off":
        return

    # -------------------------
    # GARAGE
    # -------------------------

    if environment == "Garage":

        canvas.create_line(
            0,
            y,
            WINDOW_WIDTH,
            y,
            fill="#555555",
            width=2,
            tags="environment"
        )

        for x in range(
            0,
            WINDOW_WIDTH,
            90
        ):

            canvas.create_line(
                x,
                y + 7,
                x + 40,
                y + 7,
                fill="#888888",
                width=1,
                tags="environment"
            )

    # -------------------------
    # HIGHWAY
    # -------------------------

    elif environment == "Highway":

        canvas.create_line(
            0,
            y,
            WINDOW_WIDTH,
            y,
            fill="#555555",
            width=5,
            tags="environment"
        )

        for x in range(
            -20,
            WINDOW_WIDTH,
            65
        ):

            canvas.create_line(
                x,
                y + 10,
                x + 35,
                y + 10,
                fill="#AAAAAA",
                width=2,
                tags="environment"
            )

    # -------------------------
    # TRACK
    # -------------------------

    elif environment == "Track":

        canvas.create_line(
            0,
            y,
            WINDOW_WIDTH,
            y,
            fill="#444444",
            width=6,
            tags="environment"
        )

        # The road markings move opposite to the Porsche.
        spacing = 36
        offset = track_offset % spacing

        x = -spacing + offset

        while x < WINDOW_WIDTH + spacing:

            canvas.create_rectangle(
                x,
                y + 7,
                x + 18,
                y + 12,
                fill="#DDDDDD",
                outline="",
                tags="environment"
            )

            x += spacing

    canvas.create_text(
        WINDOW_WIDTH // 2,
        WINDOW_HEIGHT - 8,
        text=environment.upper(),
        fill="#777777",
        font=(
            "Segoe UI",
            7,
            "bold"
        ),
        tags="environment"
    )

    canvas.tag_lower(
        "environment"
    )


# ============================================================
# START / FINISH
# ============================================================

def draw_markers():

    canvas.delete(
        "markers"
    )

    y = road_y() + 20

    canvas.create_text(
        20,
        y,
        text="START",
        fill="#777777",
        font=(
            "Segoe UI",
            7,
            "bold"
        ),
        tags="markers"
    )

    canvas.create_text(
        WINDOW_WIDTH - 20,
        y,
        text="FINISH",
        fill="#777777",
        font=(
            "Segoe UI",
            7,
            "bold"
        ),
        tags="markers"
    )


# ============================================================
# 🏎️ DRAW CAR
# ============================================================

def draw_car():

    canvas.delete(
        "car"
    )

    image = (
        photo_right
        if direction == 1
        else photo_left
    )

    # --------------------------------------------------------
    # NATURAL, DIM HEADLIGHT
    # --------------------------------------------------------
    # Small and subtle so the light stays visually inside
    # the Porsche PNG instead of looking like a yellow circle.
    # --------------------------------------------------------

    if settings["headlights"]:

        if direction == 1:

            headlight_x = (
                local_car_x +
                CAR_WIDTH -
                max(5, int(CAR_WIDTH * 0.055))
            )

        else:

            headlight_x = (
                local_car_x +
                max(5, int(CAR_WIDTH * 0.055))
            )

        headlight_y = (
            32 +
            CAR_HEIGHT * 0.76 +
            suspension
        )

        outer = max(
            4,
            int(CAR_WIDTH * 0.040)
        )

        inner = max(
            2,
            int(CAR_WIDTH * 0.018)
        )

        # Very faint warm halo.
        canvas.create_oval(
            headlight_x - outer,
            headlight_y - outer * 0.40,
            headlight_x + outer,
            headlight_y + outer * 0.40,
            fill="#FFF2B0",
            outline="",
            stipple="gray75",
            tags="car"
        )

        # Tiny soft lamp.
        canvas.create_oval(
            headlight_x - inner,
            headlight_y - inner * 0.40,
            headlight_x + inner,
            headlight_y + inner * 0.40,
            fill="#FFF8D0",
            outline="",
            stipple="gray50",
            tags="car"
        )

    # --------------------------------------------------------
    # CAR IMAGE
    # --------------------------------------------------------

    canvas.create_image(
        local_car_x + CAR_WIDTH / 2,
        32 +
        CAR_HEIGHT / 2 +
        suspension,
        image=image,
        tags="car"
    )

    # Very small warm point, positioned inside the lamp.
    if settings["headlights"]:

        if direction == 1:

            lamp_x = (
                local_car_x +
                CAR_WIDTH -
                max(6, int(CAR_WIDTH * 0.070))
            )

        else:

            lamp_x = (
                local_car_x +
                max(6, int(CAR_WIDTH * 0.070))
            )

        lamp_y = (
            32 +
            CAR_HEIGHT * 0.76 +
            suspension
        )

        lamp_size = max(
            1,
            int(CAR_WIDTH * 0.008)
        )

        canvas.create_oval(
            lamp_x - lamp_size,
            lamp_y - lamp_size * 0.40,
            lamp_x + lamp_size,
            lamp_y + lamp_size * 0.40,
            fill="#FFFBE6",
            outline="",
            tags="car"
        )

    canvas.tag_raise(
        "car"
    )


# ============================================================
# MENU
# ============================================================

menu_window = None
stats_window = None


def close_menu():

    global menu_window

    if (
        menu_window is not None
        and menu_window.winfo_exists()
    ):

        menu_window.destroy()

    menu_window = None


def menu_button(
    parent,
    text,
    command
):

    button = tk.Button(
        parent,
        text=text,
        command=command,
        anchor="w",
        relief="flat",
        bd=0,
        padx=12,
        pady=7,
        bg="#171717",
        fg="#F2F2F2",
        activebackground="#303030",
        activeforeground="#FFFFFF",
        font=(
            "Segoe UI",
            9
        ),
        cursor="hand2"
    )

    button.pack(
        fill="x",
        padx=8,
        pady=2
    )

    return button


# ============================================================
# MENU ACTIONS
# ============================================================

def choose_environment(name):

    settings["environment"] = name

    save_settings()

    draw_environment()

    close_menu()


def toggle_effect(
    key
):

    settings[key] = not settings[key]

    save_settings()

    draw_car()

    close_menu()


def toggle_startup():

    desired = not settings[
        "start_with_windows"
    ]

    if set_startup(desired):

        settings[
            "start_with_windows"
        ] = desired

        save_settings()

    close_menu()


def reset_statistics():

    settings["distance"] = 0
    settings["edge_turns"] = 0
    settings["launches"] = 0
    settings["best_time"] = None
    settings["best_run"] = None

    save_settings()

    close_menu()


# ============================================================
# STATISTICS
# ============================================================

def show_statistics():

    global stats_window

    close_menu()

    if (
        stats_window is not None
        and stats_window.winfo_exists()
    ):

        stats_window.lift()

        return

    stats_window = tk.Toplevel(
        root
    )

    stats_window.title(
        "Porsche Statistics"
    )

    stats_window.configure(
        bg="#111111"
    )

    stats_window.resizable(
        False,
        False
    )

    stats_window.attributes(
        "-topmost",
        True
    )

    distance_km = (
        settings["distance"] /
        100000
    )

    best = settings[
        "best_time"
    ]

    if best is None:

        best_text = (
            "No run yet"
        )

    else:

        best_text = (
            f"{best:.2f} seconds"
        )

    text = (
        "🏎️  PORSCHE STATISTICS\n\n"
        f"Distance: {distance_km:.3f} km\n"
        f"Edge turns: {settings['edge_turns']}\n"
        f"Launches: {settings['launches']}\n"
        f"Best run: {best_text}\n\n"
        "Hover near the Porsche to drive."
    )

    tk.Label(
        stats_window,
        text=text,
        justify="left",
        bg="#111111",
        fg="#EEEEEE",
        padx=25,
        pady=22,
        font=(
            "Segoe UI",
            10
        )
    ).pack()

    tk.Button(
        stats_window,
        text="Close",
        command=stats_window.destroy,
        relief="flat",
        bg="#222222",
        fg="white",
        activebackground="#333333",
        padx=25,
        pady=7
    ).pack(
        pady=(0, 18)
    )


# ============================================================
# RIGHT CLICK MENU
# ============================================================

def open_menu(event=None):

    global menu_window

    close_menu()

    menu_window = tk.Toplevel(
        root
    )

    menu_window.overrideredirect(
        True
    )

    menu_window.attributes(
        "-topmost",
        True
    )

    menu_window.configure(
        bg="#101010"
    )

    frame = tk.Frame(
        menu_window,
        bg="#101010",
        bd=1,
        relief="solid"
    )

    frame.pack()

    # -------------------------
    # TITLE
    # -------------------------

    tk.Label(
        frame,
        text="🏎️  PORSCHE MENU",
        bg="#101010",
        fg="white",
        font=(
            "Segoe UI",
            12,
            "bold"
        ),
        padx=14,
        pady=12
    ).pack(
        fill="x"
    )

    # -------------------------
    # ENVIRONMENT
    # -------------------------

    tk.Label(
        frame,
        text="🏁 ENVIRONMENT",
        bg="#101010",
        fg="#999999",
        font=(
            "Segoe UI",
            8,
            "bold"
        ),
        anchor="w",
        padx=12
    ).pack(
        fill="x"
    )

    for environment in ENVIRONMENTS:

        marker = (
            "●"
            if settings["environment"]
            == environment
            else "○"
        )

        menu_button(
            frame,
            f"{marker}  {environment}",
            lambda e=environment:
                choose_environment(e)
        )

    # -------------------------
    # EFFECTS
    # -------------------------

    tk.Frame(
        frame,
        height=5,
        bg="#101010"
    ).pack()

    tk.Label(
        frame,
        text="✨ EFFECTS",
        bg="#101010",
        fg="#999999",
        font=(
            "Segoe UI",
            8,
            "bold"
        ),
        anchor="w",
        padx=12
    ).pack(
        fill="x"
    )

    def effect_row(
        label,
        key
    ):

        state = (
            "ON "
            if settings[key]
            else "OFF"
        )

        menu_button(
            frame,
            f"{state}  {label}",
            lambda k=key:
                toggle_effect(k)
        )

    effect_row(
        "💡 Headlights",
        "headlights"
    )

    effect_row(
        "💨 Tire Smoke",
        "smoke"
    )

    effect_row(
        "🔥 Exhaust Flame",
        "flame"
    )

    effect_row(
        "✨ Speed Effects",
        "speed_effects"
    )

    effect_row(
        "👻 Ghost Porsche",
        "ghost"
    )

    # -------------------------
    # TOOLS
    # -------------------------

    tk.Frame(
        frame,
        height=5,
        bg="#101010"
    ).pack()

    menu_button(
        frame,
        "📊  Statistics",
        show_statistics
    )

    menu_button(
        frame,
        "🔄  Reset Statistics",
        reset_statistics
    )

    startup_text = (
        "ON   🚀 Start with Windows"
        if settings[
            "start_with_windows"
        ]
        else
        "OFF  🚀 Start with Windows"
    )

    menu_button(
        frame,
        startup_text,
        toggle_startup
    )

    menu_button(
        frame,
        "❌  Exit Porsche",
        root.destroy
    )

    # -------------------------
    # POSITION MENU
    # -------------------------

    x = root.winfo_pointerx()
    y = root.winfo_pointery()

    menu_window.update_idletasks()

    menu_width = (
        menu_window.winfo_width()
    )

    menu_height = (
        menu_window.winfo_height()
    )

    x = min(
        x,
        screen_width -
        menu_width -
        8
    )

    y = min(
        y,
        screen_height -
        menu_height -
        8
    )

    x = max(
        8,
        x
    )

    y = max(
        8,
        y
    )

    menu_window.geometry(
        f"+{x}+{y}"
    )


# ============================================================
# KEYBOARD
# ============================================================

def next_environment():

    current = settings[
        "environment"
    ]

    index = ENVIRONMENTS.index(
        current
    )

    index += 1

    if index >= len(
        ENVIRONMENTS
    ):

        index = 0

    settings[
        "environment"
    ] = ENVIRONMENTS[index]

    save_settings()

    draw_environment()


def toggle_ghost():

    settings["ghost"] = not settings[
        "ghost"
    ]

    save_settings()


canvas.bind(
    "<Button-3>",
    open_menu
)

root.bind(
    "<Escape>",
    lambda event:
    root.destroy()
)

root.bind(
    "<e>",
    lambda event:
    next_environment()
)

root.bind(
    "<E>",
    lambda event:
    next_environment()
)

root.bind(
    "<g>",
    lambda event:
    toggle_ghost()
)

root.bind(
    "<G>",
    lambda event:
    toggle_ghost()
)


# ============================================================
# MOUSE DETECTION
# ============================================================

def update_mouse_state():

    global moving
    global was_near

    mouse_x = (
        root.winfo_pointerx()
    )

    mouse_y = (
        root.winfo_pointery()
    )

    near_car = (
        car_x -
        MOUSE_DISTANCE
        <= mouse_x
        <= car_x +
        CAR_WIDTH +
        MOUSE_DISTANCE
        and
        car_y -
        MOUSE_DISTANCE
        <= mouse_y
        <= car_y +
        CAR_HEIGHT +
        MOUSE_DISTANCE
    )

    moving = near_car

    # New launch
    if (
        moving
        and not was_near
    ):

        settings[
            "launches"
        ] += 1

        save_settings()

        launch_burst()

    was_near = moving

    root.after(
        25,
        update_mouse_state
    )


# ============================================================
# 💨 SMOKE
# ============================================================

def create_smoke():

    if not settings["smoke"]:
        return

    if not moving:
        return

    if speed < 0.8:
        return

    # Rear wheel position
    # RIGHT direction = left wheel
    # LEFT direction = right wheel

    if direction == 1:

        wheel_x = (
            local_car_x +
            CAR_WIDTH * 0.195
        )

        smoke_direction = -1

    else:

        wheel_x = (
            local_car_x +
            CAR_WIDTH -
            CAR_WIDTH * 0.195
        )

        smoke_direction = 1

    wheel_y = (
        32 +
        CAR_HEIGHT -
        CAR_HEIGHT * 0.25 +
        suspension
    )

    amount = (
        2
        if speed > 5.5
        else 1
    )

    for _ in range(
        amount
    ):

        smoke_particles.append({

            "x":
                wheel_x +
                random.uniform(
                    -5,
                    5
                ),

            "y":
                wheel_y +
                random.uniform(
                    -3,
                    3
                ),

            "vx":
                random.uniform(
                    0.5,
                    2.1
                )
                * smoke_direction,

            "vy":
                random.uniform(
                    -1.0,
                    -0.2
                ),

            "size":
                random.uniform(
                    3.5,
                    6.5
                ),

            "life":
                random.randint(
                    30,
                    48
                ),

            "max_life":
                48
        })


def update_smoke():

    canvas.delete(
        "smoke"
    )

    for particle in smoke_particles[:]:

        particle["x"] += (
            particle["vx"]
        )

        particle["y"] += (
            particle["vy"]
        )

        particle["vx"] *= 0.985

        particle["vy"] -= 0.008

        particle["size"] += 0.30

        particle["life"] -= 1

        if particle["life"] <= 0:

            smoke_particles.remove(
                particle
            )

            continue

        life_ratio = (
            particle["life"] /
            particle["max_life"]
        )

        gray = int(
            105 +
            (1 - life_ratio) *
            120
        )

        size = (
            particle["size"]
        )

        canvas.create_oval(
            particle["x"] - size,
            particle["y"] - size,
            particle["x"] + size,
            particle["y"] + size,
            fill=(
                f"#{gray:02x}"
                f"{gray:02x}"
                f"{gray:02x}"
            ),
            outline="",
            tags="smoke"
        )

    create_smoke()

    canvas.tag_lower(
        "smoke"
    )

    canvas.tag_raise(
        "car"
    )

    root.after(
        30,
        update_smoke
    )


# ============================================================
# 🔥 EXHAUST FIRE
# ============================================================

def create_flame():

    if not settings["flame"]:
        return

    if not moving:
        return

    if speed < 1.8:
        return

    # Rear bumper

    if direction == 1:

        x = (
            local_car_x +
            max(2, CAR_WIDTH * 0.015)
        )

        flame_direction = -1

    else:

        x = (
            local_car_x +
            CAR_WIDTH -
            max(2, CAR_WIDTH * 0.015)
        )

        flame_direction = 1

    y = (
        32 +
        CAR_HEIGHT * 0.70 +
        suspension
    )

    for _ in range(2):

        flame_particles.append({

            "x":
                x +
                random.uniform(
                    -2,
                    2
                ),

            "y":
                y +
                random.uniform(
                    -3,
                    3
                ),

            "size":
                random.uniform(
                    4,
                    8
                ),

            "life":
                random.randint(
                    5,
                    10
                ),

            "direction":
                flame_direction
        })

    if random.random() < 0.55:

        spark_particles.append({

            "x": x,

            "y": y,

            "vx":
                random.uniform(
                    1.5,
                    4.0
                )
                * flame_direction,

            "vy":
                random.uniform(
                    -1.2,
                    1.2
                ),

            "life":
                random.randint(
                    6,
                    12
                )
        })


def update_fire():

    canvas.delete(
        "fire"
    )

    for flame in flame_particles[:]:

        flame["life"] -= 1

        flame["size"] *= 0.96

        if flame["life"] <= 0:

            flame_particles.remove(
                flame
            )

            continue

        size = max(
            2,
            flame["size"]
        )

        x = flame["x"]
        y = flame["y"]

        # Outer red
        canvas.create_oval(
            x - size,
            y - size * 0.5,
            x + size,
            y + size * 0.5,
            fill="#FF2600",
            outline="",
            tags="fire"
        )

        # Orange
        canvas.create_oval(
            x - size * 0.65,
            y - size * 0.33,
            x + size * 0.65,
            y + size * 0.33,
            fill="#FF8A00",
            outline="",
            tags="fire"
        )

        # Hot center
        canvas.create_oval(
            x - size * 0.28,
            y - size * 0.16,
            x + size * 0.28,
            y + size * 0.16,
            fill="#FFF18A",
            outline="",
            tags="fire"
        )

    # Sparks

    for spark in spark_particles[:]:

        spark["x"] += (
            spark["vx"]
        )

        spark["y"] += (
            spark["vy"]
        )

        spark["vy"] += 0.08

        spark["life"] -= 1

        if spark["life"] <= 0:

            spark_particles.remove(
                spark
            )

            continue

        canvas.create_oval(
            spark["x"] - 2,
            spark["y"] - 2,
            spark["x"] + 2,
            spark["y"] + 2,
            fill="#FF5500",
            outline="",
            tags="fire"
        )

    create_flame()

    canvas.tag_lower(
        "fire"
    )

    canvas.tag_raise(
        "car"
    )

    root.after(
        25,
        update_fire
    )


# ============================================================
# ✨ SPEED EFFECTS
# ============================================================

def update_speed_effects():

    canvas.delete(
        "speed"
    )

    if (
        settings["speed_effects"]
        and moving
        and speed > 4
    ):

        for _ in range(3):

            y = (
                32 +
                random.randint(
                    int(CAR_HEIGHT * 0.25),
                    int(CAR_HEIGHT * 0.90)
                )
            )

            if direction == 1:

                x1 = (
                    local_car_x -
                    random.randint(
                        25,
                        130
                    )
                )

                x2 = (
                    x1 +
                    random.randint(
                        15,
                        55
                    )
                )

            else:

                x1 = (
                    local_car_x +
                    CAR_WIDTH +
                    random.randint(
                        25,
                        130
                    )
                )

                x2 = (
                    x1 -
                    random.randint(
                        15,
                        55
                    )
                )

            canvas.create_line(
                x1,
                y,
                x2,
                y,
                fill="#AAAAAA",
                width=1,
                tags="speed"
            )

    canvas.tag_lower(
        "speed"
    )

    root.after(
        65,
        update_speed_effects
    )


# ============================================================
# 🛞 SKID MARKS
# ============================================================

def create_skid():

    y = (
        32 +
        CAR_HEIGHT -
        CAR_HEIGHT * 0.12
    )

    x = (
        local_car_x +
        CAR_WIDTH / 2
    )

    skid_marks.append({

        "x": x,

        "y": y,

        "life": 75
    })


def update_skids():

    canvas.delete(
        "skid"
    )

    for skid in skid_marks[:]:

        skid["life"] -= 1

        if skid["life"] <= 0:

            skid_marks.remove(
                skid
            )

            continue

        canvas.create_line(
            skid["x"] - CAR_WIDTH * 0.10,
            skid["y"],
            skid["x"] + CAR_WIDTH * 0.10,
            skid["y"],
            fill="#555555",
            width=2,
            tags="skid"
        )

    canvas.tag_lower(
        "skid"
    )

    root.after(
        50,
        update_skids
    )


# ============================================================
# 🚀 LAUNCH BURST
# ============================================================

def launch_burst():

    for _ in range(18):

        angle = random.uniform(
            0,
            math.tau
        )

        velocity = random.uniform(
            1,
            4
        )

        spark_particles.append({

            "x":
                local_car_x +
                CAR_WIDTH / 2,

            "y":
                32 +
                CAR_HEIGHT -
                CAR_HEIGHT * 0.18,

            "vx":
                math.cos(angle) *
                velocity,

            "vy":
                math.sin(angle) *
                velocity,

            "life":
                random.randint(
                    7,
                    16
                )
        })


# ============================================================
# 👻 GHOST PORSCHE
# ============================================================

def update_ghost():

    global ghost_index

    canvas.delete(
        "ghost"
    )

    best_run = settings.get(
        "best_run"
    )

    if (
        settings["ghost"]
        and best_run
    ):

        if ghost_index < len(
            best_run
        ):

            ghost_x, ghost_direction = (
                best_run[
                    ghost_index
                ]
            )

            ghost_index += 1

            local_x = (
                ghost_x -
                car_x +
                local_car_x
            )

            image = (
                ghost_photo_right
                if ghost_direction == 1
                else ghost_photo_left
            )

            canvas.create_image(
                local_x +
                CAR_WIDTH / 2,

                32 +
                CAR_HEIGHT / 2,

                image=image,

                tags="ghost"
            )

            canvas.tag_lower(
                "ghost"
            )

        else:

            ghost_index = 0

    root.after(
        20,
        update_ghost
    )


# ============================================================
# EDGE RUN
# ============================================================

def finish_run():

    global run_frames
    global ghost_index

    if len(run_frames) < 15:

        run_frames = []

        return

    elapsed = (
        len(run_frames) /
        50.0
    )

    best = settings[
        "best_time"
    ]

    if (
        best is None
        or elapsed < best
    ):

        settings[
            "best_time"
        ] = elapsed

        settings[
            "best_run"
        ] = run_frames.copy()

        ghost_index = 0

        save_settings()

        print(
            f"🏆 NEW BEST: "
            f"{elapsed:.2f} seconds"
        )

    run_frames = []


# ============================================================
# EDGE TURN
# ============================================================

def hit_edge():

    global direction
    global speed

    create_skid()

    settings[
        "edge_turns"
    ] += 1

    save_settings()

    finish_run()

    speed = 0

    direction *= -1

    draw_car()


# ============================================================
# 🏎️ MOVEMENT
# ============================================================

def move_car():

    global car_x
    global speed
    global suspension

    if moving:

        speed = min(
            MAX_SPEED,
            speed +
            ACCELERATION
        )

    else:

        speed = max(
            0,
            speed -
            BRAKING
        )

    if speed > 0:

        movement = (
            speed *
            direction
        )

        car_x += movement

        settings[
            "distance"
        ] += abs(movement)

        run_frames.append(
            (
                car_x,
                direction
            )
        )

        # The desktop-pet window follows the car. Therefore
        # the track markings must move the opposite way to
        # create a convincing forward-driving illusion.
        if settings["environment"] == "Track":

            global track_offset

            track_offset -= movement

            track_offset %= 36

            draw_environment()

    # --------------------------------
    # RIGHT EDGE
    # --------------------------------

    if (
        direction == 1
        and car_x +
        CAR_WIDTH >=
        screen_width
    ):

        car_x = (
            screen_width -
            CAR_WIDTH
        )

        hit_edge()

    # --------------------------------
    # LEFT EDGE
    # --------------------------------

    elif (
        direction == -1
        and car_x <= 0
    ):

        car_x = 0

        hit_edge()

    # --------------------------------
    # LITTLE SUSPENSION
    # --------------------------------

    target_suspension = (
        -2
        if speed > 5
        else 0
    )

    suspension += (
        target_suspension -
        suspension
    ) * 0.16

    position_window()

    # Save occasionally,
    # not every frame.
    if random.random() < 0.025:

        save_settings()

    root.after(
        20,
        move_car
    )


# ============================================================
# CLOSE
# ============================================================

def close_program():

    save_settings()

    root.destroy()


root.protocol(
    "WM_DELETE_WINDOW",
    close_program
)


# ============================================================
# INITIALIZE
# ============================================================

if settings[
    "start_with_windows"
]:

    set_startup(
        True
    )


local_car_x = TRAIL_WIDTH

local_car_y = 32


draw_environment()

draw_markers()

draw_car()

position_window()


# ============================================================
# START ALL SYSTEMS
# ============================================================

update_mouse_state()

update_smoke()

update_fire()

update_speed_effects()

update_skids()

update_ghost()

move_car()


# ============================================================
# START PORSCHE
# ============================================================

root.mainloop();