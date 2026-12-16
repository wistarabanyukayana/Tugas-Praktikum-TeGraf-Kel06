"""
Knight's Tour GUI (pygame) - menggunakan solver dari TKT_Backtrack.py

Kontrol (tombol di kanan papan atau keyboard):
  Klik kotak : pilih kotak awal
  Play       : SPACE  (cari rute lalu animasikan / lanjutkan)
  Pause      : P
  Step       : S      (maju 1 langkah saat dijeda)
  Reset      : R
  Ganti mode : M      (open / closed)
  Tampilan   : V      (Result = animasi hasil akhir, Backtrack = proses pencarian langsung)
  Ukuran     : - / + atau klik kotak Size untuk ketik ukuran (5..20)
  Kecepatan  : geser slider Speed (berlaku untuk Result maupun Backtrack)
  Acak awal  : G      (pilih kotak awal acak)
  Simpan     : E      (ekspor rute ke file .txt)
  Bantuan    : H / ?  (tampilkan daftar fungsi tombol)
  Log        : scroll mouse di atas panel log untuk melihat riwayat
"""
import argparse
import os
import random
import sys

from TKT_Backtrack import (
    is_closed_impossible,
    tour_steps,
)
from TKT_Utility import (
    DEFAULT_N,
    export_tour,
    parse_square,
    run_cli,
    sq,
)

# ---------------------------------------------------------------- konfigurasi UI
MIN_UI_N = 5
MAX_UI_N = 20
DEFAULT_WIN_W = 880
DEFAULT_WIN_H = 810
PANEL_W = 240
FPS = 60
VIEW_BUDGET = 300
MAX_LOG = 3000
MIN_SPEED = 1
MAX_SPEED = 60
DEFAULT_SPEED = 10

COLOR_LIGHT = (240, 217, 181)
COLOR_DARK = (181, 136, 99)
COLOR_LINE = (200, 30, 30)
COLOR_START = (90, 160, 90)
COLOR_FORWARD = (90, 140, 220)
COLOR_BACK = (235, 150, 50)
COLOR_TEXT = (20, 20, 20)
LOG_COLORS = {"forward": (170, 200, 255), "back": (255, 170, 90),
              "restart": (150, 150, 160), "done": (120, 220, 120)}
COLOR_PANEL = (35, 35, 40)
COLOR_BUTTON = (70, 75, 90)
COLOR_BUTTON_HOVER = (95, 100, 120)
COLOR_BUTTON_OFF = (50, 52, 60)


class Button:

    def __init__(self, rect, label, pygame_mod):
        self.pg = pygame_mod
        self.rect = self.pg.Rect(rect)
        self.label = label
        self.enabled = True

    def clicked(self, pos):
        return self.enabled and self.rect.collidepoint(pos)

    def draw(self, screen, font):
        if not self.enabled:
            color = COLOR_BUTTON_OFF
        elif self.rect.collidepoint(self.pg.mouse.get_pos()):
            color = COLOR_BUTTON_HOVER
        else:
            color = COLOR_BUTTON
        self.pg.draw.rect(screen, color, self.rect, border_radius=6)
        text_color = (230, 230, 230) if self.enabled else (110, 110, 120)
        text = font.render(self.label, True, text_color)
        screen.blit(text, text.get_rect(center=self.rect.center))


class Slider:
    """Slider horizontal untuk mengatur kecepatan animasi (langkah per detik)."""

    def __init__(self, rect, min_val, max_val, value, pygame_mod):
        self.pg = pygame_mod
        self.rect = self.pg.Rect(rect)
        self.min_val = min_val
        self.max_val = max_val
        self.value = value
        self.dragging = False

    def _set_from_x(self, mx):
        ratio = (mx - self.rect.left) / max(1, self.rect.width)
        ratio = max(0.0, min(1.0, ratio))
        self.value = round(self.min_val + ratio * (self.max_val - self.min_val))

    def handle_event(self, e):
        if e.type == self.pg.MOUSEBUTTONDOWN and e.button == 1:
            if self.rect.inflate(10, 14).collidepoint(e.pos):
                self.dragging = True
                self._set_from_x(e.pos[0])
                return True
        elif e.type == self.pg.MOUSEBUTTONUP and e.button == 1:
            if self.dragging:
                self.dragging = False
                return True
        elif e.type == self.pg.MOUSEMOTION and self.dragging:
            self._set_from_x(e.pos[0])
            return True
        return False

    def draw(self, screen, font):
        label = font.render(f"Speed: {self.value} steps/s", True, (220, 220, 225))
        screen.blit(label, (self.rect.left, self.rect.top - 20))
        track_y = self.rect.centery
        self.pg.draw.rect(screen, (65, 68, 82), (self.rect.left, track_y - 3, self.rect.width, 6), border_radius=3)
        ratio = (self.value - self.min_val) / max(1, self.max_val - self.min_val)
        fill_w = int(ratio * self.rect.width)
        self.pg.draw.rect(screen, (95, 155, 235), (self.rect.left, track_y - 3, fill_w, 6), border_radius=3)
        knob_x = self.rect.left + fill_w
        self.pg.draw.circle(screen, (240, 240, 245), (knob_x, track_y), 8)
        self.pg.draw.circle(screen, (40, 45, 55), (knob_x, track_y), 8, 2)


def calc_layout(win_w, win_h, n):
    lw = max(560, win_w)
    lh = max(520, win_h)
    log_h = max(120, min(220, int(lh * 0.22)))
    board_area_w = lw - PANEL_W
    board_area_h = lh - log_h
    board_area = min(board_area_w, board_area_h)
    cell = max(12, board_area // n)
    board_px = n * cell
    ox = (board_area_w - board_px) // 2
    oy = (board_area_h - board_px) // 2
    log_rows = max(3, (log_h - 34) // 17)
    return cell, board_px, ox, oy, board_area_w, board_area_h, log_h, log_rows


def fit_text(font, text, max_w):
    """Potong teks dengan '...' agar tidak pernah melebihi max_w piksel."""
    if max_w <= 20:
        return ""
    if font.size(text)[0] <= max_w:
        return text
    lo, hi = 0, len(text)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if font.size(text[:mid] + "...")[0] <= max_w:
            lo = mid
        else:
            hi = mid - 1
    return text[:lo] + "..."


def center(pos, cell, ox=0, oy=0):
    r, c = pos
    return (ox + c * cell + cell // 2, oy + r * cell + cell // 2)


def draw_square(screen, pg, pos, color, cell, ox=0, oy=0):
    r, c = pos
    pg.draw.rect(screen, color, (ox + c * cell, oy + r * cell, cell, cell))


def draw_board(screen, pg, start, n, cell, ox, oy, area_w, area_h):
    pg.draw.rect(screen, (20, 20, 24), (0, 0, area_w, area_h))
    for r in range(n):
        for c in range(n):
            color = COLOR_LIGHT if (r + c) % 2 == 0 else COLOR_DARK
            draw_square(screen, pg, (r, c), color, cell, ox, oy)
    draw_square(screen, pg, start, COLOR_START, cell, ox, oy)


def draw_knight(screen, pg, pos, cell, ox, oy):
    """Gambar siluet bidak kuda di kotak pos."""
    cx, cy = center(pos, cell, ox, oy)
    s = max(5, int(cell * 0.40))
    poly_norm = [
        (-0.55, 0.78), (0.55, 0.78), (0.50, 0.56), (0.36, 0.42),
        (0.45, -0.05), (0.35, -0.45), (0.12, -0.75), (-0.08, -0.92),
        (-0.18, -0.68), (-0.34, -0.82), (-0.36, -0.52), (-0.70, -0.22),
        (-0.62, 0.04), (-0.28, -0.02), (-0.12, -0.14), (-0.08, 0.14),
        (-0.34, 0.42), (-0.48, 0.56),
    ]
    pts = [(cx + int(px * s), cy + int(py * s)) for px, py in poly_norm]
    pg.draw.polygon(screen, (28, 30, 36), pts)
    pg.draw.polygon(screen, (245, 245, 248), pts, max(1, cell // 32))
    eye = (cx - int(0.32 * s), cy - int(0.34 * s))
    pg.draw.circle(screen, (245, 245, 248), eye, max(1, cell // 28))


def draw_path(screen, pg, path, count, font, cell, ox, oy):
    points = [center(p, cell, ox, oy) for p in path[:count]]
    if len(points) > 1:
        pg.draw.lines(screen, COLOR_LINE, False, points, max(1, min(3, cell // 14)))
    show_nums = cell >= 26
    for i, p in enumerate(points):
        pg.draw.circle(screen, COLOR_LINE, p, max(2, min(4, cell // 16)))
        if show_nums:
            text = font.render(str(i + 1), True, COLOR_TEXT)
            screen.blit(text, (p[0] - cell // 2 + 3, p[1] - cell // 2 + 2))


def draw_status(screen, font, status, panel_x, y, max_y):
    lines, current = [], ""
    for word in status.split():
        test = (current + " " + word).strip()
        if font.size(test)[0] > PANEL_W - 30:
            lines.append(current)
            current = word
        else:
            current = test
    lines.append(current)
    for i, line in enumerate(lines[:3]):
        if y + i * 19 + 18 > max_y:
            break
        screen.blit(font.render(line, True, (255, 220, 120)), (panel_x, y + i * 19))


def draw_shortcuts(screen, section_font, small_font, panel_x, start_y, max_y):
    """Tampilkan daftar fungsi tombol & shortcut secara jelas di panel kanan."""
    if start_y + 34 > max_y:
        return
    screen.blit(section_font.render("SHORTCUTS", True, (135, 140, 155)), (panel_x, start_y))
    shortcuts = [
        ("SPACE", "Play / Pause / Replay"),
        ("P", "Pause"),
        ("S", "Step 1 move"),
        ("R", "Reset board & log"),
        ("M", "Open / Closed mode"),
        ("- / +", "Board size (5..20)"),
        ("G", "Random start square"),
        ("V", "Result / Backtrack view"),
        ("E", "Export .txt"),
        ("H / ?", "Full guide overlay"),
    ]
    y = start_y + 18
    max_desc_w = PANEL_W - 30 - 52
    for key, desc in shortcuts:
        if y + 15 > max_y:
            break
        screen.blit(small_font.render(key, True, (130, 195, 255)), (panel_x, y))
        screen.blit(small_font.render(fit_text(small_font, f": {desc}", max_desc_w), True, (205, 208, 215)),
                    (panel_x + 48, y))
        y += 17


def draw_help_overlay(screen, pg, title_font, font, small_font, area_w, area_h):
    """Tampilkan daftar fungsi setiap tombol dan shortcut di atas area papan."""
    dim = pg.Surface((area_w, area_h), pg.SRCALPHA)
    dim.fill((15, 16, 22, 215))
    screen.blit(dim, (0, 0))

    card_w = min(area_w - 32, 540)
    card_h = min(area_h - 32, 430)
    cx = (area_w - card_w) // 2
    cy = (area_h - card_h) // 2
    card = pg.Rect(cx, cy, card_w, card_h)
    pg.draw.rect(screen, (36, 38, 46), card, border_radius=10)
    pg.draw.rect(screen, (95, 140, 220), card, 2, border_radius=10)

    screen.set_clip(card.inflate(-16, -16))
    screen.blit(title_font.render("Controls & Button Guide", True, (240, 240, 245)), (cx + 18, cy + 14))
    items = [
        ("Click Board", "Pick the starting square"),
        ("Play (SPACE)", "Solve & animate, resume, or replay"),
        ("Pause (P)", "Pause animation or live search"),
        ("Step (S)", "Advance 1 move while paused"),
        ("Reset (R)", "Clear path and log to start fresh"),
        ("Mode (M)", "Open (end anywhere) vs Closed (loop to start)"),
        ("- / Size / +", "Set board size (5..20) or click Size to type"),
        ("Random Start (G)", "Pick a random starting square"),
        ("View (V)", "Result (final path) vs Backtrack (live search)"),
        ("Speed Slider", "Set animation speed (1-60 steps/s) in both views"),
        ("Export .txt (E)", "Save board grid & notation path to .txt"),
        ("Help (H / ?)", "Toggle this guide (ESC or click to close)"),
    ]
    y = cy + 52
    desc_x = cx + min(170, card_w // 2)
    max_desc_w = (cx + card_w - 14) - desc_x
    for name, desc in items:
        if y + 22 > cy + card_h - 10:
            break
        screen.blit(font.render(fit_text(font, name, desc_x - cx - 24), True, (130, 195, 255)), (cx + 18, y))
        screen.blit(small_font.render(fit_text(small_font, desc, max_desc_w), True, (220, 222, 228)), (desc_x, y + 2))
        y += 29
    screen.set_clip(None)


def draw_log(screen, pg, font, log, scroll, show_search, area_w, top, log_h, log_rows):
    clip_rect = pg.Rect(0, top, area_w, log_h)
    screen.set_clip(clip_rect)
    pg.draw.rect(screen, (25, 25, 30), clip_rect)
    max_text_w = area_w - 20
    title = fit_text(font, f"Log ({len(log)} entries) - mouse wheel to scroll", max_text_w)
    screen.blit(font.render(title, True, (200, 200, 205)), (10, top + 6))
    if not log:
        hint_raw = ("Empty - press Play to trace live backtracking"
                    if show_search else
                    "Empty - press Play to step and log the tour")
        hint = fit_text(font, hint_raw, max_text_w)
        screen.blit(font.render(hint, True, (130, 130, 140)), (10, top + 30))
        screen.set_clip(None)
        return
    end = len(log) - scroll
    for i, (event, text) in enumerate(log[max(0, end - log_rows):end]):
        line = fit_text(font, text, max_text_w)
        screen.blit(font.render(line, True, LOG_COLORS[event]), (10, top + 30 + i * 17))
    screen.set_clip(None)


def init_display(pg, win_w, win_h, title):
    """Inisialisasi display pygame lintas OS (Windows HiDPI, macOS, Linux Wayland/X11)."""
    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass

    auto_wayland = False
    if sys.platform.startswith("linux") and os.environ.get("WAYLAND_DISPLAY") and "SDL_VIDEODRIVER" not in os.environ:
        os.environ["SDL_VIDEODRIVER"] = "wayland"
        auto_wayland = True

    try:
        pg.init()
        screen = pg.display.set_mode((win_w, win_h), pg.RESIZABLE)
    except pg.error:
        if not auto_wayland:
            raise
        os.environ.pop("SDL_VIDEODRIVER", None)
        pg.quit()
        pg.init()
        screen = pg.display.set_mode((win_w, win_h), pg.RESIZABLE)

    pg.display.set_caption(title)
    return screen


def run_gui(n, start, closed, show_search, initial_speed):
    try:
        import pygame as pg
    except ModuleNotFoundError:
        print("pygame is not installed. Install pygame or run TKT_Backtrack.py for CLI.", file=sys.stderr)
        return 1

    win_w, win_h = DEFAULT_WIN_W, DEFAULT_WIN_H
    screen = init_display(pg, win_w, win_h, f"Knight's Tour ({n}x{n})")
    ui_fonts = "segoeui,sfpro,helvetica,dejavusans,notosans,liberationsans,ubuntu,arial,sans"
    mono_fonts = "consolas,menlo,monaco,dejavusansmono,notosansmono,liberationmono,couriernew,monospace"
    font = pg.font.SysFont(ui_fonts, 15)
    small_font = pg.font.SysFont(ui_fonts, 12)
    section_font = pg.font.SysFont(ui_fonts, 11, bold=True)
    title_font = pg.font.SysFont(ui_fonts, 20, bold=True)
    log_font = pg.font.SysFont(mono_fonts, 13)
    clock = pg.time.Clock()

    cell, board_px, ox, oy, area_w, area_h, log_h, log_rows = calc_layout(win_w, win_h, n)

    btn_play = Button((0, 0, 10, 34), "Play", pg)
    btn_pause = Button((0, 0, 10, 34), "Pause", pg)
    btn_step = Button((0, 0, 10, 34), "Step", pg)
    btn_reset = Button((0, 0, 10, 34), "Reset", pg)
    btn_mode = Button((0, 0, 10, 34), "Mode: Open", pg)
    btn_size_dec = Button((0, 0, 10, 34), "-", pg)
    btn_size_box = Button((0, 0, 10, 34), f"Size: {n}x{n}", pg)
    btn_size_inc = Button((0, 0, 10, 34), "+", pg)
    btn_rand = Button((0, 0, 10, 34), "Random Start", pg)
    btn_view = Button((0, 0, 10, 34), "View: Result (Path)", pg)
    speed_slider = Slider((0, 0, 10, 16), MIN_SPEED, MAX_SPEED, initial_speed, pg)
    btn_export = Button((0, 0, 10, 34), "Export .txt", pg)
    btn_help = Button((0, 0, 10, 34), "Help (?)", pg)

    all_buttons = [btn_play, btn_pause, btn_step, btn_reset,
                   btn_mode, btn_size_dec, btn_size_box, btn_size_inc, btn_rand,
                   btn_view, btn_export, btn_help]

    def layout_controls():
        nonlocal cell, board_px, ox, oy, area_w, area_h, log_h, log_rows
        cell, board_px, ox, oy, area_w, area_h, log_h, log_rows = calc_layout(win_w, win_h, n)
        px = area_w + 15
        w = PANEL_W - 30
        half = (w - 8) // 2
        btn_play.rect = pg.Rect(px, 64, half, 34)
        btn_pause.rect = pg.Rect(px + half + 8, 64, half, 34)
        btn_step.rect = pg.Rect(px, 104, half, 34)
        btn_reset.rect = pg.Rect(px + half + 8, 104, half, 34)
        btn_mode.rect = pg.Rect(px, 166, w, 34)
        sbw = 38
        sbox_w = w - sbw * 2 - 12
        btn_size_dec.rect = pg.Rect(px, 206, sbw, 34)
        btn_size_box.rect = pg.Rect(px + sbw + 6, 206, sbox_w, 34)
        btn_size_inc.rect = pg.Rect(px + sbw + 6 + sbox_w + 6, 206, sbw, 34)
        btn_rand.rect = pg.Rect(px, 246, w, 34)
        btn_view.rect = pg.Rect(px, 308, w, 34)
        speed_slider.rect = pg.Rect(px + 6, 372, w - 12, 16)
        help_w = 72
        btn_export.rect = pg.Rect(px, 418, w - help_w - 8, 34)
        btn_help.rect = pg.Rect(px + w - help_w, 418, help_w, 34)

    layout_controls()

    size_editing = False
    size_buffer = ""
    path = []
    solved = False
    shown_count = 0
    steps = None
    bg_search = None
    last_event = ""
    log = []
    log_count = 0
    log_scroll = 0
    running = False
    show_help = False
    status = "Click a start square, then press Play"
    step_accum = 0.0

    button_tips = [
        (btn_play, "SPACE: solve & animate, resume, or replay"),
        (btn_pause, "P: pause animation or live search"),
        (btn_step, "S: advance 1 move while paused"),
        (btn_reset, "R: clear path and log to start fresh"),
        (btn_mode, "M: Open (any end) vs Closed (loop to start)"),
        (btn_size_dec, "-: decrease board size (min 5)"),
        (btn_size_box, "Click to type board size (5-20) + Enter"),
        (btn_size_inc, "+: increase board size (max 20)"),
        (btn_rand, "G: pick a random starting square"),
        (btn_view, "V: Result (final path) vs Backtrack (live)"),
        (btn_export, "E: save board & notation path to .txt"),
        (btn_help, "H / ?: toggle Controls & Button Guide"),
    ]

    def append_log(event, message):
        nonlocal log_count, log_scroll
        log_count += 1
        log.append((event, f"{log_count:>5}  {message}"))
        if len(log) > MAX_LOG:
            del log[0]
        if log_scroll > 0:
            log_scroll = min(log_scroll + 1, max(0, len(log) - log_rows))

    def log_result_step(step_idx):
        if step_idx == 1:
            append_log("forward", f"start at {sq(path[0], n)}  step 1/{n * n}")
            return
        prev = sq(path[step_idx - 2], n)
        curr = sq(path[step_idx - 1], n)
        if step_idx == len(path):
            msg = f"{prev} -> {curr}  step {step_idx}/{n * n}  tour complete"
            if closed:
                msg += f" (closed: {curr} -> {sq(path[0], n)})"
            append_log("done", msg)
        else:
            append_log("forward", f"{prev} -> {curr}  step {step_idx}/{n * n}")

    def action_reset(msg="Reset. Click a start square, then Play"):
        nonlocal path, shown_count, running, status, steps, bg_search, solved, last_event
        nonlocal log_count, log_scroll, step_accum
        path, shown_count, running = [], 0, False
        steps, bg_search, solved, last_event = None, None, False, ""
        log.clear()
        log_count, log_scroll = 0, 0
        step_accum = 0.0
        status = msg

    def set_board_size(new_n):
        nonlocal n, start, size_editing, size_buffer, status
        clamped = max(MIN_UI_N, min(MAX_UI_N, new_n))
        size_editing = False
        size_buffer = ""
        if clamped == n:
            status = f"Board {n}x{n}"
            return
        n = clamped
        layout_controls()
        start = (min(start[0], n - 1), min(start[1], n - 1))
        pg.display.set_caption(f"Knight's Tour ({n}x{n})")
        action_reset(f"Board {n}x{n}. Click start, then Play")

    def commit_size_edit():
        nonlocal size_editing, size_buffer
        if not size_editing:
            return
        if size_buffer.isdigit():
            set_board_size(int(size_buffer))
        else:
            size_editing = False
            size_buffer = ""

    def action_play():
        nonlocal path, shown_count, running, status, steps, bg_search, step_accum
        nonlocal log_count, log_scroll
        commit_size_edit()
        step_accum = 0.0
        if is_closed_impossible(n, closed):
            status = f"Closed tour impossible on odd {n}x{n} board"
            return
        if steps is not None or bg_search is not None:
            running = True
            status = "Searching for a tour..." if bg_search is not None else "Live backtracking..."
        elif not path and show_search:
            steps = tour_steps(start, closed, backtrack_budget=VIEW_BUDGET, n=n)
            running = True
            status = "Live backtracking..."
        elif not path:
            bg_search = tour_steps(start, closed, max_attempts=500, backtrack_budget=30, n=n)
            running = True
            status = "Searching for a tour..."
        else:
            if shown_count >= len(path):
                shown_count = 1
                log.clear()
                log_count, log_scroll = 0, 0
                log_result_step(1)
            running = True
            status = "Animating final path..."

    def action_pause():
        nonlocal running, status
        if running:
            running = False
            status = f"Paused at step {shown_count}/{n * n}"

    def action_step():
        nonlocal shown_count, status
        if running:
            return
        if steps is not None:
            advance_search()
        elif path and shown_count < len(path):
            shown_count += 1
            log_result_step(shown_count)
            status = f"Step {shown_count}/{n * n}"
            if shown_count >= len(path):
                status = "Done - " + ("closed tour" if closed else "open tour")

    def action_random_start():
        nonlocal start
        commit_size_edit()
        start = (random.randrange(n), random.randrange(n))
        action_reset(f"Random start: {sq(start, n)}. Press Play")

    def action_mode():
        nonlocal closed
        commit_size_edit()
        closed = not closed
        action_reset(f"{'Closed' if closed else 'Open'} mode. Press Play")

    def action_view():
        nonlocal show_search
        commit_size_edit()
        show_search = not show_search
        desc = "Backtrack (live search)" if show_search else "Result (final path)"
        action_reset(f"View: {desc}")

    def action_export():
        nonlocal status
        if not (solved and path):
            status = "Solve a tour before exporting"
            return
        saved = export_tour(path, n, closed)
        status = f"Saved: {os.path.basename(saved)}"

    def action_pick_start(pos):
        nonlocal start
        commit_size_edit()
        c = (pos[0] - ox) // cell
        r = (pos[1] - oy) // cell
        if 0 <= r < n and 0 <= c < n:
            start = (r, c)
            action_reset(f"Start square: {sq(start, n)}. Press Play")

    def advance_search():
        """Maju satu langkah gerak kuda pada generator pencarian (skip tick kosong pada restart)."""
        nonlocal path, shown_count, running, status, steps, solved, last_event
        while True:
            try:
                p, event, attempt, message = next(steps)
            except StopIteration:
                steps, running, path, shown_count = None, False, [], 0
                status = "No tour found, try again"
                return
            path, shown_count, last_event = p, len(p), event
            append_log(event, message)
            if event == "done":
                path = list(p)
                steps, running, solved = None, False, True
                status = "Done - " + ("closed tour" if closed else "open tour")
                return
            if event != "restart":
                status = f"Attempt {attempt} - step {len(p)}/{n * n} - {event}"
                return

    while True:
        dt = min(0.1, clock.tick(FPS) / 1000.0)
        for e in pg.event.get():
            if e.type == pg.QUIT:
                pg.quit()
                return 0

            if e.type == pg.VIDEORESIZE:
                win_w, win_h = e.w, e.h
                layout_controls()
                continue

            if speed_slider.handle_event(e):
                continue

            if e.type == pg.MOUSEBUTTONDOWN and e.button == 1:
                if show_help and not btn_help.clicked(e.pos):
                    show_help = False
                    continue
                if btn_size_box.clicked(e.pos):
                    size_editing = True
                    size_buffer = ""
                    status = f"Type board size ({MIN_UI_N}-{MAX_UI_N}) + Enter"
                    continue
                commit_size_edit()

                if ox <= e.pos[0] < ox + board_px and oy <= e.pos[1] < oy + board_px:
                    action_pick_start(e.pos)
                elif btn_play.clicked(e.pos):
                    action_play()
                elif btn_pause.clicked(e.pos):
                    action_pause()
                elif btn_step.clicked(e.pos):
                    action_step()
                elif btn_reset.clicked(e.pos):
                    action_reset()
                elif btn_rand.clicked(e.pos):
                    action_random_start()
                elif btn_size_dec.clicked(e.pos):
                    set_board_size(n - 1)
                elif btn_size_inc.clicked(e.pos):
                    set_board_size(n + 1)
                elif btn_mode.clicked(e.pos):
                    action_mode()
                elif btn_view.clicked(e.pos):
                    action_view()
                elif btn_export.clicked(e.pos):
                    action_export()
                elif btn_help.clicked(e.pos):
                    show_help = not show_help

            elif e.type == pg.MOUSEWHEEL:
                mx, my = pg.mouse.get_pos()
                if mx < area_w and my >= area_h:
                    log_scroll = max(0, min(max(0, len(log) - log_rows), log_scroll + e.y * 3))

            elif e.type == pg.KEYDOWN:
                if size_editing:
                    if e.key in (pg.K_RETURN, pg.K_KP_ENTER):
                        commit_size_edit()
                    elif e.key == pg.K_ESCAPE:
                        size_editing = False
                        size_buffer = ""
                    elif e.key == pg.K_BACKSPACE:
                        size_buffer = size_buffer[:-1]
                    elif e.unicode.isdigit() and len(size_buffer) < 2:
                        size_buffer += e.unicode
                    continue

                if e.key == pg.K_SPACE:
                    action_pause() if running else action_play()
                elif e.key == pg.K_p:
                    action_pause()
                elif e.key == pg.K_s:
                    action_step()
                elif e.key == pg.K_r:
                    action_reset()
                elif e.key == pg.K_g:
                    action_random_start()
                elif e.key in (pg.K_MINUS, pg.K_KP_MINUS):
                    set_board_size(n - 1)
                elif e.key in (pg.K_EQUALS, pg.K_PLUS, pg.K_KP_PLUS):
                    set_board_size(n + 1)
                elif e.key == pg.K_m:
                    action_mode()
                elif e.key == pg.K_v:
                    action_view()
                elif e.key == pg.K_e:
                    action_export()
                elif e.key in (pg.K_h, pg.K_QUESTION) or e.unicode == "?":
                    show_help = not show_help
                elif e.key == pg.K_ESCAPE and show_help:
                    show_help = False

        if running and bg_search is not None:
            deadline = pg.time.get_ticks() + 12
            while pg.time.get_ticks() < deadline:
                try:
                    p, event, attempt, _ = next(bg_search)
                except StopIteration:
                    bg_search, running = None, False
                    status = "No tour found, try again"
                    break
                if event == "done":
                    path, shown_count, solved = list(p), 1, True
                    bg_search = None
                    step_accum = 0.0
                    log_result_step(1)
                    status = "Animating final path..."
                    break
                if event == "restart":
                    status = f"Searching... attempt {attempt}"
        elif running:
            step_accum += dt * speed_slider.value
            ticks = int(step_accum)
            if ticks > 0:
                step_accum -= ticks
                if steps is not None:
                    for _ in range(ticks):
                        if steps is None:
                            break
                        advance_search()
                elif path:
                    target_count = min(len(path), shown_count + ticks)
                    for step_idx in range(shown_count + 1, target_count + 1):
                        log_result_step(step_idx)
                    shown_count = target_count
                    if shown_count >= len(path):
                        running = False
                        status = "Done - " + ("closed tour" if closed else "open tour")

        finished = solved and shown_count >= len(path)
        btn_play.enabled = not running
        btn_pause.enabled = running
        btn_step.enabled = (not running) and (steps is not None or (bool(path) and shown_count < len(path)))
        btn_reset.enabled = bool(path) or steps is not None or bg_search is not None
        btn_size_dec.enabled = n > MIN_UI_N
        btn_size_inc.enabled = n < MAX_UI_N
        btn_size_box.label = f"Size: {size_buffer}_" if size_editing else f"Size: {n}x{n}"
        btn_mode.label = "Mode: Closed" if closed else "Mode: Open"
        btn_view.label = "View: Backtrack (Live)" if show_search else "View: Result (Path)"
        btn_export.enabled = solved and bool(path)
        if finished:
            btn_play.label = "Replay"
        elif (path or steps is not None) and not running:
            btn_play.label = "Resume"
        else:
            btn_play.label = "Play"

        screen.fill(COLOR_PANEL)
        draw_board(screen, pg, start, n, cell, ox, oy, area_w, area_h)
        if steps is not None and path and last_event in ("forward", "back"):
            head_color = COLOR_FORWARD if last_event == "forward" else COLOR_BACK
            draw_square(screen, pg, path[-1], head_color, cell, ox, oy)
        if path and shown_count > 0:
            step_font = small_font if cell < 45 else font
            draw_path(screen, pg, path, shown_count, step_font, cell, ox, oy)
            if closed and finished:
                pg.draw.line(screen, (30, 60, 200),
                             center(path[-1], cell, ox, oy),
                             center(path[0], cell, ox, oy), 3)
            draw_knight(screen, pg, path[shown_count - 1], cell, ox, oy)
        else:
            draw_knight(screen, pg, start, cell, ox, oy)

        px = area_w + 15
        screen.blit(title_font.render("Knight's Tour", True, (240, 240, 240)), (px, 14))
        for label_txt, ly in [("PLAYBACK", 48), ("BOARD", 150), ("DISPLAY", 292), ("OUTPUT", 402)]:
            screen.blit(section_font.render(label_txt, True, (135, 140, 155)), (px, ly))
        for b in all_buttons:
            b.draw(screen, font)
        speed_slider.draw(screen, font)
        draw_status(screen, font, status, px, 464, min(win_h - 10, 524))
        mpos = pg.mouse.get_pos()
        hover_tip = next((tip for b, tip in button_tips if b.rect.collidepoint(mpos)), "")
        if not hover_tip and speed_slider.rect.inflate(10, 14).collidepoint(mpos):
            hover_tip = "Drag: animation speed (1-60 steps/s)"
        if hover_tip and win_h >= 545:
            screen.blit(small_font.render(fit_text(small_font, hover_tip, PANEL_W - 30), True, (160, 200, 245)),
                        (px, 524))
        draw_shortcuts(screen, section_font, small_font, px, 548, win_h - 8)
        if show_help:
            draw_help_overlay(screen, pg, title_font, font, small_font, area_w, area_h)
        draw_log(screen, pg, log_font, log, log_scroll, show_search, area_w, area_h, log_h, log_rows)

        pg.display.flip()


def parse_speed_arg(raw):
    presets = {"slow": 4, "normal": 10, "fast": 45}
    low = raw.strip().lower()
    if low in presets:
        return presets[low]
    val = int(raw)
    return max(MIN_SPEED, min(MAX_SPEED, val))


def main():
    parser = argparse.ArgumentParser(description="Knight's Tour GUI (pygame) - Backtracking + Warnsdorff")
    parser.add_argument("--size", type=int, default=DEFAULT_N, help="Ukuran papan N x N (default: 8)")
    parser.add_argument("--start", default=None, help="Kotak awal, mis. a8 atau 0,0 (default: pojok kiri atas)")
    parser.add_argument("--mode", choices=["open", "closed"], default="open", help="Mode tour (default: open)")
    parser.add_argument("--view", choices=["result", "backtrack"], default="result", help="Mode tampilan GUI")
    parser.add_argument("--speed", default=str(DEFAULT_SPEED), help="Kecepatan animasi 1-60 steps/s (atau slow/normal/fast)")
    parser.add_argument("--no-gui", action="store_true", help="Jalankan di terminal tanpa pygame")
    parser.add_argument("--export", metavar="FILE", help="Simpan hasil rute ke file teks (mode --no-gui)")
    parser.add_argument("--seed", type=int, help="Random seed untuk hasil deterministik")
    args = parser.parse_args()

    if args.size < 5 or args.size > 26:
        parser.error("--size harus di antara 5 dan 26")
    try:
        initial_speed = parse_speed_arg(args.speed)
    except ValueError:
        parser.error("--speed harus angka 1-60 atau slow/normal/fast")

    if args.seed is not None:
        random.seed(args.seed)

    if args.start is None:
        start = (0, 0)
    else:
        try:
            start = parse_square(args.start, args.size)
        except ValueError as err:
            parser.error(str(err))

    closed = args.mode == "closed"
    if args.no_gui:
        return run_cli(args.size, start, closed, export_path=args.export)

    return run_gui(
        n=args.size,
        start=start,
        closed=closed,
        show_search=(args.view == "backtrack"),
        initial_speed=initial_speed,
    )


if __name__ == "__main__":
    sys.exit(main())
