import math
import random

from pyscript import document, window, when
from pyscript.ffi import create_proxy

from galton import GaltonBoard

W = 720
H = 820
MARGIN = 30
TOP = 90
FLOOR = H - 20
DEFAULT_ROWS = 12
DEFAULT_SPEED = 5
DEFAULT_BIAS = 50

THEMES = {
    "light": {
        "peg": "#3d4451",
        "ball": "#e4572e",
        "bg": "#fbfaf7",
        "line": "#c9ccd3",
        "theory": "#22262e",
        "text": "#3d4451",
        "highlight": "#8e44ad",
        "outline": "#ffffff",
        "band_outer": "#dcebf2",
        "band_inner": "#b9d8e6",
        "grid": "#e4e1d9",
        "bar_low": (168, 210, 228),
        "bar_high": (20, 61, 89),
    },
    "dark": {
        "peg": "#aeb6c4",
        "ball": "#ff7a50",
        "bg": "#1a1e24",
        "line": "#3a414d",
        "theory": "#f1f3f6",
        "text": "#c9d0db",
        "highlight": "#c77dff",
        "outline": "#1a1e24",
        "band_outer": "#1d3341",
        "band_inner": "#285066",
        "grid": "#2c323c",
        "bar_low": (42, 82, 108),
        "bar_high": (128, 204, 238),
    },
}
C = dict(THEMES["light"])
THEME_KEY = "galton-theme"
WALK_W = 720
WALK_H = 380
WALK_PATHS = 20
WALK_START = 100.0
WALK_UP = 1.04
TRAIL_HOLD = 60

board = GaltonBoard(rows=DEFAULT_ROWS, p_right=DEFAULT_BIAS / 100)
canvas = document.getElementById("board")
ctx = canvas.getContext("2d")
walk_canvas = document.getElementById("walk")
wctx = walk_canvas.getContext("2d")
state = {"theme": "light", "running": False, "scheduled": False, "frame": 0, "speed": DEFAULT_SPEED, "featured": None, "trail": [], "hold": 0, "sound": True, "audio": None, "hits_seen": 0, "last_click": -99, "last_thunk": -99}


def setup_canvas():
    dpr = window.devicePixelRatio or 1
    canvas.width = int(W * dpr)
    canvas.height = int(H * dpr)
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
    walk_canvas.width = int(WALK_W * dpr)
    walk_canvas.height = int(WALK_H * dpr)
    wctx.setTransform(dpr, 0, 0, dpr, 0, 0)


def nice_step(span):
    raw = span / 5
    for step in (0.5, 1, 2, 2.5, 5, 10, 20, 25, 50, 100):
        if step >= raw:
            return step
    return 200


def new_paths():
    state["paths"] = board.walk_paths(WALK_PATHS, WALK_START, WALK_UP)


def draw_walk():
    n = board.rows
    paths = state["paths"]
    left, right, top, bottom = 64, 20, 20, 46
    plot_w = WALK_W - left - right
    plot_h = WALK_H - top - bottom
    bands = {z: [board.walk_band(t, z, WALK_START, WALK_UP) for t in range(n + 1)] for z in (-2, -1, 0, 1, 2)}
    low = min(min(bands[-2]), min(min(path) for path in paths))
    high = max(max(bands[2]), max(max(path) for path in paths))
    pad = (high - low) * 0.06
    low, high = low - pad, high + pad

    def px(t):
        return left + t / n * plot_w

    def py(price):
        return top + (high - price) / (high - low) * plot_h

    wctx.clearRect(0, 0, WALK_W, WALK_H)
    wctx.font = "13px system-ui, sans-serif"
    wctx.textBaseline = "middle"
    step = nice_step(high - low)
    tick = math.ceil(low / step) * step
    wctx.lineWidth = 1
    while tick <= high:
        y = py(tick)
        wctx.strokeStyle = C["grid"]
        wctx.beginPath()
        wctx.moveTo(left, y)
        wctx.lineTo(WALK_W - right, y)
        wctx.stroke()
        wctx.fillStyle = C["text"]
        wctx.textAlign = "right"
        label = f"${tick:.0f}" if step >= 1 else f"${tick:.1f}"
        wctx.fillText(label, left - 8, y)
        tick += step

    for outer, inner, color in ((-2, 2, C["band_outer"]), (-1, 1, C["band_inner"])):
        wctx.fillStyle = color
        wctx.beginPath()
        wctx.moveTo(px(0), py(bands[inner][0]))
        for t in range(1, n + 1):
            wctx.lineTo(px(t), py(bands[inner][t]))
        for t in range(n, -1, -1):
            wctx.lineTo(px(t), py(bands[outer][t]))
        wctx.closePath()
        wctx.fill()

    wctx.strokeStyle = C["ball"]
    wctx.lineWidth = 1.6
    wctx.globalAlpha = 0.75
    for path in paths:
        wctx.beginPath()
        wctx.moveTo(px(0), py(path[0]))
        for t in range(1, n + 1):
            wctx.lineTo(px(t), py(path[t]))
        wctx.stroke()
    wctx.globalAlpha = 1
    wctx.fillStyle = C["ball"]
    wctx.beginPath()
    for path in paths:
        x, y = px(n), py(path[-1])
        wctx.moveTo(x + 3, y)
        wctx.arc(x, y, 3, 0, 2 * math.pi)
    wctx.fill()

    wctx.strokeStyle = C["theory"]
    wctx.lineWidth = 2.5
    wctx.beginPath()
    wctx.moveTo(px(0), py(bands[0][0]))
    for t in range(1, n + 1):
        wctx.lineTo(px(t), py(bands[0][t]))
    wctx.stroke()

    wctx.fillStyle = C["text"]
    wctx.textAlign = "center"
    every = 1 if n <= 12 else 2
    for t in range(0, n + 1, every):
        wctx.fillText(str(t), px(t), WALK_H - bottom + 16)
    wctx.fillText("Step (each peg row is one price move)", left + plot_w / 2, WALK_H - 10)

    items = ((C["band_inner"], "within 1 standard deviation"), (C["band_outer"], "within 2 standard deviations"), (C["theory"], "center path"), (C["ball"], f"{WALK_PATHS} sample paths"))
    wctx.textAlign = "left"
    x, y = left + 10, top + 14
    wctx.fillStyle = C["bg"]
    wctx.globalAlpha = 0.88
    wctx.fillRect(x - 6, y - 12, 226, 20 * len(items) + 6)
    wctx.globalAlpha = 1
    for color, text in items:
        wctx.fillStyle = color
        wctx.fillRect(x, y - 5, 14, 10)
        wctx.fillStyle = C["text"]
        wctx.fillText(text, x + 20, y)
        y += 20


def layout():
    n = board.rows
    dx = (W - 2 * MARGIN) / (n + 1)
    dy = min(dx * 0.8, (H * 0.6 - TOP) / n)
    bins_top = TOP + n * dy
    return dx, dy, bins_top


def radii(dx):
    return min(4.0, dx * 0.1), min(6.0, dx * 0.17)


def step_size():
    return 0.03 + state["speed"] * 0.012


def spawn_every():
    return max(2, round(14 - state["speed"] * 1.4))


def peg_x(r, k, dx):
    return W / 2 + (k - r / 2) * dx


def peg_y(r, dy):
    return TOP + r * dy


def bar_unit(bins_top):
    peak = max(max(board.bins), max(board.expected_counts()))
    return min(4.0, (FLOOR - bins_top - 30) / max(peak, 1))


def ball_xy(ball, dx, dy, bins_top, unit):
    n = board.rows
    peg_r, ball_r = radii(dx)
    lift = peg_r + ball_r
    t = ball.t
    if ball.phase < 0:
        y0 = 20
        y1 = peg_y(0, dy) - lift
        return W / 2, y0 + (y1 - y0) * t * t
    if ball.phase < n:
        r = ball.phase
        k0 = ball.column(r)
        k1 = k0 + ball.choices[r]
        x0, x1 = peg_x(r, k0, dx), peg_x(r + 1, k1, dx)
        y0, y1 = peg_y(r, dy) - lift, peg_y(r + 1, dy) - lift
        hop = dy * 0.35 * 4 * t * (1 - t)
        return x0 + (x1 - x0) * t, y0 + (y1 - y0) * t - hop
    k = ball.bin
    x = peg_x(n, k, dx)
    y0 = bins_top - lift
    y1 = FLOOR - board.bins[k] * unit - ball_r
    return x, y0 + (y1 - y0) * t * t


def draw_funnel():
    ctx.strokeStyle = C["peg"]
    ctx.lineWidth = 3
    ctx.beginPath()
    ctx.moveTo(W / 2 - 45, 4)
    ctx.lineTo(W / 2 - 12, 34)
    ctx.moveTo(W / 2 + 45, 4)
    ctx.lineTo(W / 2 + 12, 34)
    ctx.stroke()


def draw_pegs(dx, dy):
    peg_r, _ = radii(dx)
    ctx.fillStyle = C["peg"]
    ctx.beginPath()
    for r in range(board.rows):
        y = peg_y(r, dy)
        for k in range(r + 1):
            x = peg_x(r, k, dx)
            ctx.moveTo(x + peg_r, y)
            ctx.arc(x, y, peg_r, 0, 2 * math.pi)
    ctx.fill()


def draw_bins(dx, bins_top, unit):
    n = board.rows
    ctx.strokeStyle = C["line"]
    ctx.lineWidth = 1.5
    ctx.beginPath()
    for k in range(n + 2):
        x = peg_x(n, k - 0.5, dx)
        ctx.moveTo(x, bins_top)
        ctx.lineTo(x, FLOOR)
    ctx.moveTo(peg_x(n, -0.5, dx), FLOOR)
    ctx.lineTo(peg_x(n, n + 0.5, dx), FLOOR)
    ctx.stroke()
    gap = min(3.0, dx * 0.08)
    peak = max(board.bins)
    for k, count in enumerate(board.bins):
        if count == 0:
            continue
        height = count * unit
        left = peg_x(n, k - 0.5, dx) + gap
        ctx.fillStyle = bar_color(count / peak)
        ctx.fillRect(left, FLOOR - height, dx - 2 * gap, height)


def bar_color(share):
    r, g, b = (round(lo + (hi - lo) * share) for lo, hi in zip(C["bar_low"], C["bar_high"]))
    return f"#{r:02x}{g:02x}{b:02x}"


def count_label(count, dx):
    if count >= 1000 and dx < 44:
        return f"{count / 1000:.1f}k"
    return f"{count:,}"


def draw_counts(dx, unit):
    n = board.rows
    size = max(9, min(12, round(dx * 0.34)))
    ctx.font = f"600 {size}px system-ui, sans-serif"
    ctx.textAlign = "center"
    ctx.textBaseline = "bottom"
    ctx.lineWidth = 3
    ctx.strokeStyle = C["bg"]
    ctx.fillStyle = C["text"]
    for k, count in enumerate(board.bins):
        if count == 0:
            continue
        x = peg_x(n, k, dx)
        y = FLOOR - count * unit - 4
        label = count_label(count, dx)
        ctx.strokeText(label, x, y)
        ctx.fillText(label, x, y)
    ctx.textAlign = "left"


def draw_theory(dx, unit):
    if board.landed == 0:
        return
    n = board.rows
    points = [(peg_x(n, k, dx), FLOOR - count * unit) for k, count in enumerate(board.expected_counts())]
    ctx.strokeStyle = C["theory"]
    ctx.lineWidth = 2.5
    ctx.beginPath()
    ctx.moveTo(*points[0])
    for x, y in points[1:]:
        ctx.lineTo(x, y)
    ctx.stroke()
    ctx.fillStyle = C["theory"]
    ctx.beginPath()
    for x, y in points:
        ctx.moveTo(x + 3.5, y)
        ctx.arc(x, y, 3.5, 0, 2 * math.pi)
    ctx.fill()


def draw_legend():
    x, y = MARGIN, 22
    ctx.font = "14px system-ui, sans-serif"
    ctx.textBaseline = "middle"
    ctx.textAlign = "left"
    ctx.fillStyle = bar_color(0.35)
    ctx.fillRect(x, y - 6, 7, 12)
    ctx.fillStyle = bar_color(1)
    ctx.fillRect(x + 7, y - 6, 7, 12)
    ctx.fillStyle = C["text"]
    ctx.fillText("Simulation", x + 22, y)
    ctx.strokeStyle = C["theory"]
    ctx.lineWidth = 2.5
    ctx.beginPath()
    ctx.moveTo(x, y + 24)
    ctx.lineTo(x + 14, y + 24)
    ctx.stroke()
    ctx.fillStyle = C["text"]
    ctx.fillText("Theory (binomial)", x + 22, y + 24)
    ctx.fillStyle = C["highlight"]
    ctx.beginPath()
    ctx.moveTo(x + 13, y + 48)
    ctx.arc(x + 7, y + 48, 6, 0, 2 * math.pi)
    ctx.fill()
    ctx.fillStyle = C["text"]
    ctx.fillText("Highlighted ball and its path", x + 22, y + 48)


def clear_highlight():
    state["featured"] = None
    state["trail"] = []
    state["hold"] = 0


def record_trail(finished):
    ball = state["featured"]
    if ball is None:
        if state["hold"] > 0:
            state["hold"] -= 1
            if state["hold"] == 0:
                state["trail"] = []
        return
    dx, dy, bins_top = layout()
    unit = bar_unit(bins_top)
    if ball in finished:
        _, ball_r = radii(dx)
        k = ball.bin
        state["trail"].append((peg_x(board.rows, k, dx), FLOOR - (board.bins[k] - 1) * unit - ball_r))
        state["featured"] = None
        state["hold"] = TRAIL_HOLD
    else:
        state["trail"].append(ball_xy(ball, dx, dy, bins_top, unit))


def draw_trail():
    trail = state["trail"]
    if len(trail) < 2:
        return
    ctx.strokeStyle = C["highlight"]
    ctx.lineWidth = 2.5
    ctx.globalAlpha = 0.85
    ctx.beginPath()
    ctx.moveTo(*trail[0])
    for x, y in trail[1:]:
        ctx.lineTo(x, y)
    ctx.stroke()
    ctx.globalAlpha = 1


def draw_balls(dx, dy, bins_top, unit):
    _, ball_r = radii(dx)
    ctx.fillStyle = C["ball"]
    ctx.beginPath()
    for ball in board.balls:
        if ball is state["featured"]:
            continue
        x, y = ball_xy(ball, dx, dy, bins_top, unit)
        ctx.moveTo(x + ball_r, y)
        ctx.arc(x, y, ball_r, 0, 2 * math.pi)
    ctx.fill()
    featured = state["featured"]
    if featured is not None and featured in board.balls:
        x, y = ball_xy(featured, dx, dy, bins_top, unit)
        r = ball_r * 1.3
        ctx.fillStyle = C["highlight"]
        ctx.strokeStyle = C["outline"]
        ctx.lineWidth = 2
        ctx.beginPath()
        ctx.moveTo(x + r, y)
        ctx.arc(x, y, r, 0, 2 * math.pi)
        ctx.fill()
        ctx.stroke()


def draw():
    dx, dy, bins_top = layout()
    unit = bar_unit(bins_top)
    ctx.clearRect(0, 0, W, H)
    draw_funnel()
    draw_pegs(dx, dy)
    draw_bins(dx, bins_top, unit)
    draw_theory(dx, unit)
    draw_counts(dx, unit)
    draw_trail()
    draw_balls(dx, dy, bins_top, unit)
    draw_legend()
    update_stats()


def fmt(value):
    return "–" if value is None else f"{value:.2f}"


def update_stats():
    document.getElementById("stat-dropped").innerText = f"{board.dropped:,}"
    document.getElementById("stat-landed").innerText = f"{board.landed:,} landed, {len(board.balls)} in the air"
    document.getElementById("stat-mean").innerText = fmt(board.sample_mean())
    document.getElementById("theory-mean").innerText = f"theory {fmt(board.theory_mean())}"
    document.getElementById("stat-sd").innerText = fmt(board.sample_sd())
    document.getElementById("theory-sd").innerText = f"theory {fmt(board.theory_sd())}"


def sync_buttons():
    document.getElementById("start").disabled = state["running"]
    document.getElementById("pause").disabled = not state["running"]


def sync_settings():
    document.getElementById("rows").value = str(board.rows)
    document.getElementById("rows-value").innerText = str(board.rows)
    document.getElementById("speed").value = str(state["speed"])
    document.getElementById("speed-value").innerText = str(state["speed"])
    bias = round(board.p_right * 100)
    document.getElementById("bias").value = str(bias)
    document.getElementById("bias-value").innerText = f"{bias}% right"


def ensure_audio():
    if state["audio"] is None:
        try:
            state["audio"] = window.AudioContext.new()
        except Exception:
            state["sound"] = False
            sync_sound()
            return None
    if state["audio"].state == "suspended":
        state["audio"].resume()
    return state["audio"]


def blip(freq, volume, length, wave):
    audio = state["audio"]
    if audio is None or not state["sound"]:
        return
    t = audio.currentTime
    osc = audio.createOscillator()
    gain = audio.createGain()
    osc.type = wave
    osc.frequency.value = freq
    gain.gain.setValueAtTime(volume, t)
    gain.gain.exponentialRampToValueAtTime(0.0001, t + length)
    osc.connect(gain)
    gain.connect(audio.destination)
    osc.start(t)
    osc.stop(t + length + 0.02)


def play_sounds(finished):
    hits = board.peg_hits - state["hits_seen"]
    state["hits_seen"] = board.peg_hits
    if not state["sound"]:
        return
    frame = state["frame"]
    if hits > 0 and frame - state["last_click"] >= 3:
        blip(random.uniform(900, 1500), 0.05, 0.04, "triangle")
        state["last_click"] = frame
    if finished and frame - state["last_thunk"] >= 6:
        blip(random.uniform(150, 190), 0.09, 0.12, "sine")
        state["last_thunk"] = frame


def sync_sound():
    document.getElementById("sound").innerText = "Sound: On" if state["sound"] else "Sound: Off"


def load_theme():
    try:
        saved = window.localStorage.getItem(THEME_KEY)
    except Exception:
        saved = None
    if saved in THEMES:
        return saved
    try:
        if window.matchMedia("(prefers-color-scheme: dark)").matches:
            return "dark"
    except Exception:
        pass
    return "light"


def apply_theme(name, save=False):
    state["theme"] = name
    C.update(THEMES[name])
    if name == "dark":
        document.body.classList.add("dark")
    else:
        document.body.classList.remove("dark")
    document.getElementById("theme").innerText = "Light mode" if name == "dark" else "Dark mode"
    if save:
        try:
            window.localStorage.setItem(THEME_KEY, name)
        except Exception:
            pass


def tick(timestamp):
    if not state["running"]:
        state["scheduled"] = False
        return
    state["frame"] += 1
    if (state["frame"] - 1) % spawn_every() == 0:
        ball = board.spawn()
        if state["featured"] is None and state["hold"] == 0:
            state["featured"] = ball
            state["trail"] = []
    finished = board.update(step_size())
    record_trail(finished)
    play_sounds(finished)
    draw()
    window.requestAnimationFrame(tick_proxy)


tick_proxy = create_proxy(tick)


@when("click", "#start")
def on_start(event):
    state["running"] = True
    if state["sound"]:
        ensure_audio()
    sync_buttons()
    if not state["scheduled"]:
        state["scheduled"] = True
        window.requestAnimationFrame(tick_proxy)


@when("click", "#pause")
def on_pause(event):
    state["running"] = False
    sync_buttons()


@when("click", "#reset")
def on_reset(event):
    state["running"] = False
    state["frame"] = 0
    board.reset()
    clear_highlight()
    state.update(hits_seen=0, last_click=-99, last_thunk=-99)
    sync_buttons()
    draw()


@when("click", "#theme")
def on_theme(event):
    apply_theme("light" if state["theme"] == "dark" else "dark", save=True)
    draw()
    draw_walk()


@when("click", "#sound")
def on_sound(event):
    state["sound"] = not state["sound"]
    if state["sound"]:
        ensure_audio()
    sync_sound()


@when("click", "#new-paths")
def on_new_paths(event):
    new_paths()
    draw_walk()


@when("click", "#instant")
def on_instant(event):
    board.drop_instantly(1000)
    draw()


@when("input", "#rows")
def on_rows(event):
    rows = int(document.getElementById("rows").value)
    if rows != board.rows:
        board.rows = rows
        board.reset()
        clear_highlight()
        state.update(hits_seen=0, last_click=-99, last_thunk=-99)
        state["frame"] = 0
        new_paths()
        draw_walk()
    sync_settings()
    draw()


@when("input", "#speed")
def on_speed(event):
    state["speed"] = int(document.getElementById("speed").value)
    sync_settings()


@when("input", "#bias")
def on_bias(event):
    board.p_right = int(document.getElementById("bias").value) / 100
    sync_settings()
    draw()
    new_paths()
    draw_walk()


setup_canvas()
apply_theme(load_theme())
sync_buttons()
sync_sound()
sync_settings()
draw()
new_paths()
draw_walk()
document.getElementById("loading").classList.add("hidden")
document.getElementById("controls").classList.remove("hidden")
document.getElementById("theme").classList.remove("hidden")
document.getElementById("settings").classList.remove("hidden")
document.getElementById("stats").classList.remove("hidden")
document.getElementById("walk-panel").classList.remove("hidden")
