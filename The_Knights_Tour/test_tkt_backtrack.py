"""Comprehensive unit, edge-case, and non-freeze tests for TKT_Backtrack.py."""
import os
import random
import sys
import tempfile
import time
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import TKT_Backtrack as tkt  # noqa: E402
import TKT_GUI as gui  # noqa: E402
import TKT_Utility as util  # noqa: E402


def assert_valid_tour(testcase, path, n, start, closed):
    testcase.assertIsNotNone(path, f"Expected a tour for {n}x{n} start={start} closed={closed}")
    testcase.assertEqual(len(path), n * n)
    testcase.assertEqual(len(set(path)), n * n)
    testcase.assertEqual(path[0], start)
    for r, c in path:
        testcase.assertTrue(0 <= r < n and 0 <= c < n)
    for a, b in zip(path, path[1:]):
        dr, dc = abs(a[0] - b[0]), abs(a[1] - b[1])
        testcase.assertEqual(sorted((dr, dc)), [1, 2], f"Invalid knight move {a} -> {b}")
    if closed:
        testcase.assertIn(path[0], tkt.neighbors(path[-1], n), "Closed tour does not return to start")


class TestNormalCases(unittest.TestCase):

    def setUp(self):
        random.seed(42)

    def test_8x8_open_and_closed(self):
        for start in [(0, 0), (4, 3), (7, 7)]:
            for closed in (False, True):
                path = tkt.find_tour(start, closed, n=8)
                assert_valid_tour(self, path, 8, start, closed)

    def test_6x6_open_and_closed(self):
        for start in [(0, 0), (3, 2)]:
            for closed in (False, True):
                path = tkt.find_tour(start, closed, n=6)
                assert_valid_tour(self, path, 6, start, closed)

    def test_5x5_open(self):
        for start in [(0, 0), (2, 2)]:
            path = tkt.find_tour(start, False, n=5)
            assert_valid_tour(self, path, 5, start, False)

    def test_square_notation_roundtrip(self):
        self.assertEqual(util.sq((0, 0), 8), "a8")
        self.assertEqual(util.sq((7, 7), 8), "h1")
        self.assertEqual(util.parse_square("a8", 8), (0, 0))
        self.assertEqual(util.parse_square("d4", 8), (4, 3))
        self.assertEqual(util.parse_square("0,0", 8), (0, 0))
        self.assertEqual(util.parse_square("4, 3", 8), (4, 3))


class TestEdgeCases(unittest.TestCase):

    def test_odd_board_closed_rejected_immediately(self):
        for n in (5, 7, 9, 19):
            self.assertTrue(tkt.is_closed_impossible(n, True))
            self.assertFalse(tkt.is_closed_impossible(n, False))
            t0 = time.monotonic()
            self.assertIsNone(tkt.find_tour((0, 0), True, n=n))
            self.assertLess(time.monotonic() - t0, 0.05)
            self.assertEqual(util.run_cli(n, (0, 0), True), 1)

    def test_6x6_closed_all_corners(self):
        for start in [(0, 0), (0, 5), (5, 0), (5, 5)]:
            random.seed(42)
            t0 = time.monotonic()
            path = tkt.find_tour(start, True, n=6)
            self.assertLess(time.monotonic() - t0, 1.0)
            assert_valid_tour(self, path, 6, start, True)

    def test_parse_square_invalid_inputs(self):
        for bad in ("", "z8", "a9", "a0", "-1,0", "0,8", "8,0", "1,2,3", "abc"):
            with self.assertRaises(ValueError):
                util.parse_square(bad, 8)

    def test_parse_speed_arg(self):
        self.assertEqual(gui.parse_speed_arg("slow"), 4)
        self.assertEqual(gui.parse_speed_arg("normal"), 10)
        self.assertEqual(gui.parse_speed_arg("fast"), 45)
        self.assertEqual(gui.parse_speed_arg("0"), gui.MIN_SPEED)
        self.assertEqual(gui.parse_speed_arg("999"), gui.MAX_SPEED)
        with self.assertRaises(ValueError):
            gui.parse_speed_arg("turbo")

    def test_export_tour_open_and_closed(self):
        random.seed(42)
        for closed in (False, True):
            path = tkt.find_tour((0, 0), closed, n=6)
            with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as tmp:
                tmp_path = tmp.name
            try:
                saved = util.export_tour(path, 6, closed, out_path=tmp_path)
                self.assertEqual(saved, tmp_path)
                with open(tmp_path, encoding="utf-8") as f:
                    text = f.read()
                self.assertIn("6x6", text)
                self.assertIn("Closed" if closed else "Open", text)
                self.assertIn("Steps: 36", text)
                if closed:
                    self.assertIn("(closed)", text)
            finally:
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)


class TestLimitsAndNonFreeze(unittest.TestCase):

    def test_large_boards_complete_within_time_limit(self):
        for n in (12, 16, 20):
            for closed in (False, True):
                random.seed(42)
                t0 = time.monotonic()
                path = tkt.find_tour((0, 0), closed, n=n)
                elapsed = time.monotonic() - t0
                assert_valid_tour(self, path, n, (0, 0), closed)
                self.assertLess(elapsed, 2.0, f"{n}x{n} closed={closed} took {elapsed:.2f}s")

    def test_tour_steps_budget_terminates_cleanly(self):
        t0 = time.monotonic()
        events = list(tkt.tour_steps((0, 0), closed=True, max_attempts=2, backtrack_budget=5, n=6))
        self.assertLess(time.monotonic() - t0, 0.2)
        self.assertTrue(len(events) > 0)
        self.assertEqual(events[0][1], "restart")

    def test_layout_extreme_window_sizes(self):
        for w, h in ((100, 100), (560, 520), (880, 810), (3840, 2160)):
            for n in (gui.MIN_UI_N, 8, gui.MAX_UI_N):
                cell, bpx, ox, oy, aw, ah, lh, lrows = gui.calc_layout(w, h, n)
                self.assertGreaterEqual(cell, 12)
                self.assertEqual(bpx, n * cell)
                self.assertGreater(aw, 0)
                self.assertGreater(ah, 0)
                self.assertGreaterEqual(lh, 120)
                self.assertGreaterEqual(lrows, 3)

    def test_pygame_ui_components_and_clipping(self):
        import pygame as pg
        pg.init()
        try:
            screen = gui.init_display(pg, 880, 810, "Knight's Tour Test")
            ui_fonts = "segoeui,sfpro,helvetica,dejavusans,notosans,liberationsans,ubuntu,arial,sans"
            font = pg.font.SysFont(ui_fonts, 15)
            log_font = pg.font.SysFont("consolas,menlo,monaco,dejavusansmono,monospace", 13)

            # fit_text bounds
            for max_w in (0, 15, 80, 300):
                fitted = gui.fit_text(log_font, "12345  a8 -> b6  " + "x" * 100, max_w)
                if max_w <= 20:
                    self.assertEqual(fitted, "")
                else:
                    self.assertLessEqual(log_font.size(fitted)[0], max_w)

            # Slider drag & clamping
            slider = gui.Slider((100, 100, 200, 16), gui.MIN_SPEED, gui.MAX_SPEED, 10, pg)
            slider.handle_event(pg.event.Event(pg.MOUSEBUTTONDOWN, {"button": 1, "pos": (100, 108)}))
            self.assertEqual(slider.value, gui.MIN_SPEED)
            slider.handle_event(pg.event.Event(pg.MOUSEMOTION, {"pos": (999, 108)}))
            self.assertEqual(slider.value, gui.MAX_SPEED)
            slider.handle_event(pg.event.Event(pg.MOUSEBUTTONUP, {"button": 1, "pos": (999, 108)}))
            self.assertFalse(slider.dragging)

            # Render cycle across board sizes
            sample_log = [("forward", "    1  start at a8  step 1/64"), ("done", "    2  complete")]
            for n in (5, 8, 20):
                cell, _, ox, oy, aw, ah, lh, lrows = gui.calc_layout(880, 810, n)
                gui.draw_board(screen, pg, (0, 0), n, cell, ox, oy, aw, ah)
                gui.draw_path(screen, pg, [(0, 0), (1, 2)], 2, font, cell, ox, oy)
                gui.draw_knight(screen, pg, (1, 2), cell, ox, oy)
                gui.draw_log(screen, pg, log_font, sample_log, 0, False, aw, ah, lh, lrows)
                gui.draw_status(screen, font, "Status check", aw + 15, 464, 764)
            title_font = pg.font.SysFont(ui_fonts, 20, bold=True)
            small_font = pg.font.SysFont(ui_fonts, 12)
            section_font = pg.font.SysFont(ui_fonts, 11, bold=True)
            gui.draw_shortcuts(screen, section_font, small_font, 655, 548, 802)
            gui.draw_shortcuts(screen, section_font, small_font, 335, 548, 512)
            gui.draw_help_overlay(screen, pg, title_font, font, small_font, 640, 640)
        finally:
            pg.quit()


if __name__ == "__main__":
    unittest.main(verbosity=2)
