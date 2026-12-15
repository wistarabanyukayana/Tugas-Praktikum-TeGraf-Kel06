"""
Knight's Tour (Open & Closed) - Hamiltonian path / cycle
Algoritma : Backtracking + Warnsdorff's Heuristic
Visualisasi: pygame

Kontrol (tombol di kanan papan atau keyboard):
  Klik kotak : pilih kotak awal
  Play       : SPACE  (cari rute lalu animasikan / lanjutkan)
  Pause      : P
  Reset      : R
  Ganti mode : M      (open / closed)
  Tampilan   : V      (Result = hanya hasil, Backtrack = lihat proses pencarian)
  Log        : scroll mouse di atas panel log untuk melihat riwayat
"""
import random
import string
import sys

import pygame

# ---------------------------------------------------------------- konfigurasi
N = 8                      # ukuran papan N x N
CELL = 80                  # ukuran satu kotak (piksel)
PANEL_W = 200              # lebar panel tombol di kanan papan
FPS = 60
STEP_DELAY_MS = 120        # jeda animasi hasil per langkah
VIEW_BUDGET = 300          # batas backtrack per percobaan saat mode Backtrack
LOG_H = 170                # tinggi panel log di bawah papan
LOG_ROWS = 8               # jumlah baris log yang tampil
MAX_LOG = 3000             # batas entri log yang disimpan

# kecepatan mode Backtrack: (label, jeda ms, langkah per tick)
SPEEDS = [("Slow", 150, 1), ("Normal", 40, 1), ("Fast", 0, 15)]

KNIGHT_MOVES = [(1, 2), (2, 1), (2, -1), (1, -2),
                (-1, -2), (-2, -1), (-2, 1), (-1, 2)]

COLOR_LIGHT = (240, 217, 181)
COLOR_DARK = (181, 136, 99)
COLOR_LINE = (200, 30, 30)
COLOR_START = (90, 160, 90)
COLOR_FORWARD = (90, 140, 220)    # kotak kepala saat melangkah maju
COLOR_BACK = (235, 150, 50)       # kotak kepala saat mundur (backtrack)
COLOR_TEXT = (20, 20, 20)
LOG_COLORS = {"forward": (170, 200, 255), "back": (255, 170, 90),
              "restart": (150, 150, 160), "done": (120, 220, 120)}


# ------------------------------------------------------------------ algoritma
def neighbors(pos):
    r, c = pos
    result = []
    for dr, dc in KNIGHT_MOVES:
        nr, nc = r + dr, c + dc
        if 0 <= nr < N and 0 <= nc < N:
            result.append((nr, nc))
    return result


def degree(pos, visited):
    return sum(1 for t in neighbors(pos) if t not in visited)


def sq(pos):
    """Nama kotak catur (0, 0) -> a8."""
    r, c = pos
    return string.ascii_lowercase[c] + str(N - r)


def backtrack_steps(path, visited, closed, ctx):
    if len(path) == N * N:
        if closed and path[0] not in neighbors(path[-1]):
            ctx["reason"] = f"{sq(path[-1])} is not a knight move from start {sq(path[0])}"
            return False                            # harus bisa kembali ke awal
        return True

    ctx["budget"] -= 1
    if ctx["budget"] < 0:                           # terlalu lama, menyerah
        ctx["reason"] = "backtrack budget used up"
        return False

    candidates = [t for t in neighbors(path[-1]) if t not in visited]
    if not candidates:
        ctx["reason"] = "dead end, no unvisited neighbors"
        return False
    random.shuffle(candidates)                      # acak untuk memecah seri
    candidates.sort(key=lambda t: degree(t, visited))   # Warnsdorff

    for i, t in enumerate(candidates):
        prev = path[-1]
        alternatives_left = len(candidates) - i - 1
        deg = degree(t, visited)
        path.append(t)
        visited.add(t)
        yield "forward", (f"{sq(prev)} -> {sq(t)}  step {len(path)}/{N * N}  "
                          f"degree {deg}  alternatives left {alternatives_left}")
        if (yield from backtrack_steps(path, visited, closed, ctx)):
            return True
        if ctx["budget"] < 0:                       # percobaan dibuang, tidak perlu mundur satu-satu
            return False
        path.pop()                                  # backtrack
        visited.remove(t)
        yield "back", (f"{sq(t)} -> {sq(prev)}  back to step {len(path)}/{N * N}  "
                       f"reason: {ctx['reason']}")
    ctx["reason"] = f"all {len(candidates)} options tried, none worked"
    return False


def tour_steps(start, closed, max_attempts=2000, backtrack_budget=2000):
    """
    Yield (path, event, attempt, pesan_log); event: "restart", "forward", "back", "done".
    """
    previous_reason = ""
    for attempt in range(1, max_attempts + 1):
        path = [start]
        ctx = {"budget": backtrack_budget, "reason": ""}
        message = f"attempt {attempt} from {sq(start)}"
        if previous_reason:
            message += f"  (previous failed: {previous_reason})"
        yield path, "restart", attempt, message
        steps = backtrack_steps(path, {start}, closed, ctx)
        while True:
            try:
                event, message = next(steps)
            except StopIteration as stop:
                found = stop.value
                break
            yield path, event, attempt, message
        if found:
            message = f"tour complete in attempt {attempt}"
            if closed:
                message += f"  (closed: {sq(path[-1])} -> {sq(path[0])})"
            yield path, "done", attempt, message
            return
        previous_reason = ctx["reason"]


def find_tour(start, closed):
    for path, event, _, _ in tour_steps(start, closed):
        if event == "done":
            return list(path)
    return None


# ----------------------------------------------------------------- visualisasi
COLOR_PANEL = (35, 35, 40)
COLOR_BUTTON = (70, 75, 90)
COLOR_BUTTON_HOVER = (95, 100, 120)
COLOR_BUTTON_OFF = (50, 52, 60)


class Button:

    def __init__(self, rect, label):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.enabled = True

    def clicked(self, pos):
        return self.enabled and self.rect.collidepoint(pos)

    def draw(self, screen, font):
        if not self.enabled:
            color = COLOR_BUTTON_OFF
        elif self.rect.collidepoint(pygame.mouse.get_pos()):
            color = COLOR_BUTTON_HOVER
        else:
            color = COLOR_BUTTON
        pygame.draw.rect(screen, color, self.rect, border_radius=6)
        text_color = (230, 230, 230) if self.enabled else (110, 110, 120)
        text = font.render(self.label, True, text_color)
        screen.blit(text, text.get_rect(center=self.rect.center))


def center(pos):
    r, c = pos
    return (c * CELL + CELL // 2, r * CELL + CELL // 2)


def draw_square(screen, pos, color):
    r, c = pos
    pygame.draw.rect(screen, color, (c * CELL, r * CELL, CELL, CELL))


def draw_board(screen, start):
    for r in range(N):
        for c in range(N):
            color = COLOR_LIGHT if (r + c) % 2 == 0 else COLOR_DARK
            draw_square(screen, (r, c), color)
    draw_square(screen, start, COLOR_START)


def draw_path(screen, path, count, font):
    points = [center(p) for p in path[:count]]
    if len(points) > 1:
        pygame.draw.lines(screen, COLOR_LINE, False, points, 3)
    for i, p in enumerate(points):
        pygame.draw.circle(screen, COLOR_LINE, p, 4)
        text = font.render(str(i + 1), True, COLOR_TEXT)
        screen.blit(text, (p[0] - CELL // 2 + 4, p[1] - CELL // 2 + 2))


def draw_status(screen, font, status, y):
    lines, current = [], ""
    for word in status.split():
        test = (current + " " + word).strip()
        if font.size(test)[0] > PANEL_W - 30:
            lines.append(current)
            current = word
        else:
            current = test
    lines.append(current)
    for i, line in enumerate(lines):
        screen.blit(font.render(line, True, (255, 220, 120)), (N * CELL + 15, y + i * 20))


def draw_log(screen, font, log, scroll, show_search):
    top = N * CELL
    pygame.draw.rect(screen, (25, 25, 30), (0, top, N * CELL, LOG_H))
    title = f"Log ({len(log)} entries) - mouse wheel to scroll"
    screen.blit(font.render(title, True, (200, 200, 205)), (10, top + 6))
    if not log:
        hint = "Empty" if show_search else "Log is filled in View: Backtrack mode"
        screen.blit(font.render(hint, True, (120, 120, 130)), (10, top + 30))
        return
    end = len(log) - scroll
    for i, (event, text) in enumerate(log[max(0, end - LOG_ROWS):end]):
        screen.blit(font.render(text, True, LOG_COLORS[event]), (10, top + 30 + i * 17))


# ---------------------------------------------------------------------- main
def main():
    pygame.init()
    screen = pygame.display.set_mode((N * CELL + PANEL_W, N * CELL + LOG_H))
    pygame.display.set_caption("Knight's Tour")
    font = pygame.font.SysFont("arial", 16)
    title_font = pygame.font.SysFont("arial", 20, bold=True)
    log_font = pygame.font.SysFont("dejavusansmono,consolas,couriernew,monospace", 13)
    clock = pygame.time.Clock()

    # tombol di panel kanan
    x = N * CELL + 15
    width = PANEL_W - 30
    btn_play = Button((x, 70, width, 40), "Play")
    btn_pause = Button((x, 120, width, 40), "Pause")
    btn_reset = Button((x, 170, width, 40), "Reset")
    btn_mode = Button((x, 240, width, 40), "Mode: Open")
    btn_view = Button((x, 290, width, 40), "View: Result")
    btn_speed = Button((x, 340, width, 40), "Speed: Normal")
    all_buttons = [btn_play, btn_pause, btn_reset, btn_mode, btn_view, btn_speed]

    # state program
    start = (0, 0)
    closed = False
    show_search = False       # True = tampilkan proses backtracking
    speed_index = 1
    path = []                 # rute 
    solved = False            # True = path sudah rute lengkap yang valid
    shown_count = 0           # berapa langkah yang sudah digambar
    steps = None              # generator pencarian (None = tidak sedang mencari)
    last_event = ""           # event terakhir dari pencarian
    log = []                  # entri log: (event, teks)
    log_count = 0             # nomor urut entri log
    log_scroll = 0            # offset scroll dari bawah (0 = ikuti entri terbaru)
    running = False           # True = animasi sedang jalan
    status = "Click a start square, then press Play"
    last_ms = 0

    # ---- action (dipakai oleh tombol dan keyboard)
    def action_play():
        nonlocal path, shown_count, running, status, steps, solved
        if steps is not None:                     # lanjutkan pencarian yang dijeda
            running = True
        elif not path and show_search:            # mulai pencarian bertahap
            steps = tour_steps(start, closed, backtrack_budget=VIEW_BUDGET)
            running = True
            status = "Searching..."
        elif not path:                            # cari langsung, tampilkan hasil
            status = "Searching for a tour..."
            result = find_tour(start, closed)
            if not result:
                status = "No tour found, try again"
                return
            path, shown_count, solved = result, 1, True
            running = True
        else:
            if shown_count >= len(path):          # sudah selesai: ulangi animasi
                shown_count = 1
            running = True
        if steps is None:
            status = "Running..."

    def action_pause():
        nonlocal running, status
        if running:
            running = False
            status = f"Paused at step {shown_count}/{N * N}"

    def action_reset():
        nonlocal path, shown_count, running, status, steps, solved, last_event
        nonlocal log_count, log_scroll
        path, shown_count, running = [], 0, False
        steps, solved, last_event = None, False, ""
        log.clear()
        log_count, log_scroll = 0, 0
        status = "Reset. Click a start square, then Play"

    def action_mode():
        nonlocal closed, status
        closed = not closed
        action_reset()
        status = f"{'Closed' if closed else 'Open'} mode. Press Play"

    def action_view():
        nonlocal show_search, status
        show_search = not show_search
        action_reset()
        status = f"View: {'Backtrack' if show_search else 'Result'}. Press Play"

    def action_speed():
        nonlocal speed_index
        speed_index = (speed_index + 1) % len(SPEEDS)

    def action_pick_start(pos):
        nonlocal start, status
        start = (pos[1] // CELL, pos[0] // CELL)
        action_reset()
        status = f"Start square: {start}. Press Play"

    def advance_search():
        """Maju satu langkah pada generator pencarian."""
        nonlocal path, shown_count, running, status, steps, solved, last_event
        nonlocal log_count, log_scroll
        try:
            p, event, attempt, message = next(steps)
        except StopIteration:                     # semua percobaan habis
            steps, running, path, shown_count = None, False, [], 0
            status = "No tour found, try again"
            return
        path, shown_count, last_event = p, len(p), event
        log_count += 1
        log.append((event, f"{log_count:>5}  {message}"))
        if len(log) > MAX_LOG:
            del log[0]
        if log_scroll > 0:                        # jaga posisi baca saat entri baru masuk
            log_scroll = min(log_scroll + 1, max(0, len(log) - LOG_ROWS))
        if event == "done":
            path = list(p)
            steps, running, solved = None, False, True
            status = "Done - " + ("closed tour" if closed else "open tour")
        else:
            status = f"Attempt {attempt} - step {len(p)}/{N * N} - {event}"

    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                if e.pos[0] < N * CELL:
                    action_pick_start(e.pos)
                elif btn_play.clicked(e.pos):
                    action_play()
                elif btn_pause.clicked(e.pos):
                    action_pause()
                elif btn_reset.clicked(e.pos):
                    action_reset()
                elif btn_mode.clicked(e.pos):
                    action_mode()
                elif btn_view.clicked(e.pos):
                    action_view()
                elif btn_speed.clicked(e.pos):
                    action_speed()

            elif e.type == pygame.MOUSEWHEEL:
                mx, my = pygame.mouse.get_pos()
                if mx < N * CELL and my >= N * CELL:      # hanya di atas panel log
                    log_scroll = max(0, min(len(log) - LOG_ROWS, log_scroll + e.y * 3))

            elif e.type == pygame.KEYDOWN:
                if e.key == pygame.K_SPACE:           # SPACE: play / pause bergantian
                    action_pause() if running else action_play()
                elif e.key == pygame.K_p:
                    action_pause()
                elif e.key == pygame.K_r:
                    action_reset()
                elif e.key == pygame.K_m:
                    action_mode()
                elif e.key == pygame.K_v:
                    action_view()

        # animasi
        now = pygame.time.get_ticks()
        _, search_delay, per_tick = SPEEDS[speed_index]
        if running and steps is not None:
            if now - last_ms > search_delay:
                last_ms = now
                for _ in range(per_tick):
                    if steps is None:
                        break
                    advance_search()
        elif running and now - last_ms > STEP_DELAY_MS:
            last_ms = now
            if shown_count < len(path):
                shown_count += 1
            if shown_count >= len(path):
                running = False
                status = "Done - " + ("closed tour" if closed else "open tour")

        # state tombol
        finished = solved and shown_count >= len(path)
        btn_play.enabled = not running
        btn_pause.enabled = running
        btn_reset.enabled = bool(path) or steps is not None
        btn_mode.label = "Mode: Closed" if closed else "Mode: Open"
        btn_view.label = "View: Backtrack" if show_search else "View: Result"
        btn_speed.label = f"Speed: {SPEEDS[speed_index][0]}"
        btn_speed.enabled = show_search
        if finished:
            btn_play.label = "Replay"
        elif (path or steps is not None) and not running:
            btn_play.label = "Resume"
        else:
            btn_play.label = "Play"

        # gambar
        screen.fill(COLOR_PANEL)
        draw_board(screen, start)
        if steps is not None and path and last_event in ("forward", "back"):
            head_color = COLOR_FORWARD if last_event == "forward" else COLOR_BACK
            draw_square(screen, path[-1], head_color)    # sorot kotak kepala
        if path:
            draw_path(screen, path, shown_count, font)
            if closed and finished:                   # garis penutup closed tour
                pygame.draw.line(screen, (30, 60, 200), center(path[-1]), center(path[0]), 3)

        screen.blit(title_font.render("Knight's Tour", True, (240, 240, 240)), (x, 20))
        for b in all_buttons:
            b.draw(screen, font)
        draw_status(screen, font, status, 400)
        screen.blit(font.render("Keys: SPACE P R M V", True, (140, 140, 150)),
                    (x, N * CELL + LOG_H - 30))
        draw_log(screen, log_font, log, log_scroll, show_search)

        pygame.display.flip()
        clock.tick(FPS)


if __name__ == "__main__":
    main()