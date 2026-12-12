import math

from pyscript import document, window, when
from pyscript.ffi import create_proxy

from galton import GaltonBoard

W = 720
H = 820
MARGIN = 30
TOP = 90
FLOOR = H - 20
PEG_R = 4
BALL_R = 6
SPAWN_EVERY = 7
DT = 0.09

PEG_COLOR = "#3d4451"
BALL_COLOR = "#e4572e"
BAR_COLOR = "#2e86ab"
LINE_COLOR = "#c9ccd3"

board = GaltonBoard(rows=12)
canvas = document.getElementById("board")
ctx = canvas.getContext("2d")
state = {"running": False, "scheduled": False, "frame": 0}


def setup_canvas():
    dpr = window.devicePixelRatio or 1
    canvas.width = int(W * dpr)
    canvas.height = int(H * dpr)
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0)


def layout():
    n = board.rows
    dx = (W - 2 * MARGIN) / (n + 1)
    dy = min(dx * 0.8, (H * 0.6 - TOP) / n)
    bins_top = TOP + n * dy
    return dx, dy, bins_top


def peg_x(r, k, dx):
    return W / 2 + (k - r / 2) * dx


def peg_y(r, dy):
    return TOP + r * dy


def bar_unit(bins_top):
    peak = max(board.bins)
    return min(4.0, (FLOOR - bins_top - 30) / max(peak, 1))


def ball_xy(ball, dx, dy, bins_top, unit):
    n = board.rows
    lift = PEG_R + BALL_R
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
    y1 = FLOOR - board.bins[k] * unit - BALL_R
    return x, y0 + (y1 - y0) * t * t


def draw_funnel():
    ctx.strokeStyle = PEG_COLOR
    ctx.lineWidth = 3
    ctx.beginPath()
    ctx.moveTo(W / 2 - 45, 4)
    ctx.lineTo(W / 2 - 12, 34)
    ctx.moveTo(W / 2 + 45, 4)
    ctx.lineTo(W / 2 + 12, 34)
    ctx.stroke()


def draw_pegs(dx, dy):
    ctx.fillStyle = PEG_COLOR
    ctx.beginPath()
    for r in range(board.rows):
        y = peg_y(r, dy)
        for k in range(r + 1):
            x = peg_x(r, k, dx)
            ctx.moveTo(x + PEG_R, y)
            ctx.arc(x, y, PEG_R, 0, 2 * math.pi)
    ctx.fill()


def draw_bins(dx, bins_top, unit):
    n = board.rows
    ctx.strokeStyle = LINE_COLOR
    ctx.lineWidth = 1.5
    ctx.beginPath()
    for k in range(n + 2):
        x = peg_x(n, k - 0.5, dx)
        ctx.moveTo(x, bins_top)
        ctx.lineTo(x, FLOOR)
    ctx.moveTo(peg_x(n, -0.5, dx), FLOOR)
    ctx.lineTo(peg_x(n, n + 0.5, dx), FLOOR)
    ctx.stroke()
    ctx.fillStyle = BAR_COLOR
    for k, count in enumerate(board.bins):
        if count == 0:
            continue
        height = count * unit
        left = peg_x(n, k - 0.5, dx) + 3
        ctx.fillRect(left, FLOOR - height, dx - 6, height)


def draw_balls(dx, dy, bins_top, unit):
    ctx.fillStyle = BALL_COLOR
    ctx.beginPath()
    for ball in board.balls:
        x, y = ball_xy(ball, dx, dy, bins_top, unit)
        ctx.moveTo(x + BALL_R, y)
        ctx.arc(x, y, BALL_R, 0, 2 * math.pi)
    ctx.fill()


def draw():
    dx, dy, bins_top = layout()
    unit = bar_unit(bins_top)
    ctx.clearRect(0, 0, W, H)
    draw_funnel()
    draw_pegs(dx, dy)
    draw_bins(dx, bins_top, unit)
    draw_balls(dx, dy, bins_top, unit)
    document.getElementById("count").innerText = f"Balls dropped: {board.dropped}   Landed: {board.landed}"


def sync_buttons():
    document.getElementById("start").disabled = state["running"]
    document.getElementById("pause").disabled = not state["running"]


def tick(timestamp):
    if not state["running"]:
        state["scheduled"] = False
        return
    state["frame"] += 1
    if state["frame"] % SPAWN_EVERY == 1:
        board.spawn()
    board.update(DT)
    draw()
    window.requestAnimationFrame(tick_proxy)


tick_proxy = create_proxy(tick)


@when("click", "#start")
def on_start(event):
    state["running"] = True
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
    sync_buttons()
    draw()


setup_canvas()
sync_buttons()
draw()
document.getElementById("loading").classList.add("hidden")
document.getElementById("controls").classList.remove("hidden")
