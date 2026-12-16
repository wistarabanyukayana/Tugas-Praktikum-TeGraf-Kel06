"""
Utilitas & CLI/Launcher untuk Knight's Tour:
- Konversi notasi catur (`sq`, `parse_square`)
- Render papan ASCII & ekspor `.txt` (`format_board_ascii`, `export_tour`)
- Runner CLI (`run_cli`, `main`): tanpa argumen otomatis menjalankan GUI (`TKT_GUI.py`)
"""
import argparse
import random
import string
import sys

DEFAULT_N = 8


def sq(pos, n=DEFAULT_N):
    """Nama kotak catur (0, 0) -> a8 (untuk n=8)."""
    r, c = pos
    return string.ascii_lowercase[c] + str(n - r)


def parse_square(text, n=DEFAULT_N):
    """Parse kotak awal dari notasi catur ('a8') atau koordinat ('0,0')."""
    raw = text.strip().lower()
    if "," in raw:
        parts = raw.split(",")
        if len(parts) != 2:
            raise ValueError(f"Format koordinat tidak valid: {text!r}")
        r, c = int(parts[0].strip()), int(parts[1].strip())
        if not (0 <= r < n and 0 <= c < n):
            raise ValueError(f"Koordinat di luar papan {n}x{n}: {text!r}")
        return (r, c)
    if len(raw) >= 2 and raw[0] in string.ascii_lowercase[:n] and raw[1:].isdigit():
        c = string.ascii_lowercase.index(raw[0])
        row_num = int(raw[1:])
        r = n - row_num
        if 0 <= r < n:
            return (r, c)
    raise ValueError(f"Kotak tidak valid untuk papan {n}x{n}: {text!r}")


def format_board_ascii(path, n):
    """Render papan berisi nomor langkah sebagai teks ASCII."""
    grid = [[0] * n for _ in range(n)]
    for step_idx, (r, c) in enumerate(path, 1):
        grid[r][c] = step_idx
    width = len(str(n * n))
    col_labels = "    " + " ".join(f"{ch:>{width}}" for ch in string.ascii_lowercase[:n])
    lines = [col_labels, "   +" + "-" * (n * (width + 1) + 1) + "+"]
    for r in range(n):
        row_str = " ".join(f"{grid[r][c]:>{width}}" for c in range(n))
        lines.append(f"{n - r:>2} | {row_str} |")
    lines.append("   +" + "-" * (n * (width + 1) + 1) + "+")
    return "\n".join(lines)


def export_tour(path, n, closed, out_path=None):
    """Simpan hasil rute ke file teks dan kembalikan path file."""
    if not out_path:
        mode = "closed" if closed else "open"
        out_path = f"tour_{n}x{n}_{mode}_{sq(path[0], n)}.txt"
    notation = " -> ".join(sq(p, n) for p in path)
    if closed:
        notation += f" -> {sq(path[0], n)} (closed)"
    content = (
        f"Knight's Tour ({n}x{n}, {'Closed' if closed else 'Open'})\n"
        f"Start: {sq(path[0], n)} | End: {sq(path[-1], n)} | Steps: {len(path)}\n\n"
        f"{format_board_ascii(path, n)}\n\n"
        f"Path:\n{notation}\n"
    )
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(content)
    return out_path


def run_cli(n, start, closed, export_path=None):
    from TKT_Backtrack import find_tour, is_closed_impossible

    mode_label = "Closed" if closed else "Open"
    print(f"Knight's Tour | Board: {n}x{n} | Start: {sq(start, n)} {start} | Mode: {mode_label}")
    if is_closed_impossible(n, closed):
        print(f"Error: Closed tour is impossible on an odd {n}x{n} board.")
        return 1

    path = find_tour(start, closed, n=n)
    if not path:
        print("No tour found within attempt/backtrack budget. Try again or use another seed.")
        return 1

    print("\n" + format_board_ascii(path, n))
    notation = " -> ".join(sq(p, n) for p in path)
    if closed:
        notation += f" -> {sq(path[0], n)} (closed)"
    print(f"\nSteps ({len(path)}/{n * n}):\n{notation}")

    if export_path:
        saved = export_tour(path, n, closed, export_path)
        print(f"\nSaved to: {saved}")
    return 0


def main():
    if len(sys.argv) == 1:
        from TKT_GUI import main as gui_main
        return gui_main()

    parser = argparse.ArgumentParser(description="Knight's Tour (Open & Closed) - Backtracking + Warnsdorff (CLI)")
    parser.add_argument("--size", type=int, default=DEFAULT_N, help="Ukuran papan N x N (default: 8)")
    parser.add_argument("--start", default=None, help="Kotak awal, mis. a8 atau 0,0 (default: pojok kiri atas)")
    parser.add_argument("--mode", choices=["open", "closed"], default="open", help="Mode tour (default: open)")
    parser.add_argument("--export", metavar="FILE", help="Simpan hasil rute ke file teks")
    parser.add_argument("--seed", type=int, help="Random seed untuk hasil deterministik")
    args = parser.parse_args()

    if args.size < 5 or args.size > 26:
        parser.error("--size harus di antara 5 dan 26")
    if args.seed is not None:
        random.seed(args.seed)

    if args.start is None:
        start = (0, 0)
    else:
        try:
            start = parse_square(args.start, args.size)
        except ValueError as err:
            parser.error(str(err))

    return run_cli(args.size, start, args.mode == "closed", export_path=args.export)


if __name__ == "__main__":
    sys.exit(main())
