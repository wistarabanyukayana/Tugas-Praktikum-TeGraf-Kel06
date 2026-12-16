import random

MAKS_N = 20
MAKS_LEBAR = 600


class Node:
    def __init__(self, label, nilai):
        self.label = label
        self.nilai = nilai
        self.anak = []
        self.x = 0 
        self.level = 0


def bangun_pohon(deret, posisi, hitung):
    hitung[0] += 1  # hitung jumlah node
    if posisi == -1:
        node = Node("root", 0)
    else:
        node = Node(str(deret[posisi]), deret[posisi])

    for j in range(posisi + 1, len(deret)):
        if posisi == -1 or deret[j] > deret[posisi]:
            node.anak.append(bangun_pohon(deret, j, hitung))
    return node


def cari_lis(node, jalur, hasil):
    if len(jalur) > hasil[0]:
        hasil[0] = len(jalur)
        hasil[1] = []
    if jalur and len(jalur) == hasil[0] and jalur not in hasil[1]:
        hasil[1].append(list(jalur))

    #backtrack
    for anak in node.anak:
        jalur.append(anak.nilai)
        cari_lis(anak, jalur, hasil)
        jalur.pop()

def atur_posisi(node, level, st):
    node.level = level
    st["level_maks"] = max(st["level_maks"], level)

    if not node.anak:
        node.x = st["daun"] * st["slot"] + st["slot"] // 2
        st["daun"] += 1
    else:
        for a in node.anak:
            atur_posisi(a, level + 1, st)
        node.x = (node.anak[0].x + node.anak[-1].x) // 2


def gambar_garis(node, kanvas):
    baris = node.level * 2
    k = len(node.anak)

    if k > 0:
        if k > 1:
            for c in range(node.anak[0].x, node.anak[-1].x + 1):
                kanvas[baris][c] = "."
        for i, a in enumerate(node.anak):
            tanda = "|"
            if k > 1 and i == 0:
                tanda = "/"
            elif k > 1 and i == k - 1:
                tanda = "\\"
            kanvas[baris + 1][a.x] = tanda

    for a in node.anak:
        gambar_garis(a, kanvas)


def gambar_label(node, kanvas):
    baris = node.level * 2
    mulai = max(0, node.x - len(node.label) // 2)
    for i, huruf in enumerate(node.label):
        kanvas[baris][mulai + i] = huruf
    for a in node.anak:
        gambar_label(a, kanvas)


def gambar_pohon(root, deret):
    maks_digit = max(len(str(x)) for x in deret)
    st = {"slot": max(4, maks_digit + 2), "daun": 0, "level_maks": 0}
    atur_posisi(root, 0, st)

    lebar = st["daun"] * st["slot"] + 4
    if lebar > MAKS_LEBAR:
        print(f"(Pohon terlalu lebar untuk digambar: {lebar} kolom. "
            f"Gunakan deret lebih pendek.)")
        return

    kanvas = [[" "] * lebar for _ in range(st["level_maks"] * 2 + 1)]
    gambar_garis(root, kanvas)
    gambar_label(root, kanvas)

    for baris in kanvas:
        print("".join(baris).rstrip())


def cetak_jalur(jalur):
    print(" -> ".join(str(x) for x in jalur))


def proses(deret, tampil_pohon):
    if not deret:
        print("Deret kosong.")
        return

    print("\nDeret:", *deret)
    print()

    hitung = [0]
    root = bangun_pohon(deret, -1, hitung)
    hasil = [0, []]
    cari_lis(root, [], hasil)
    if tampil_pohon:
        gambar_pohon(root, deret)
        print()

    jumlah_node = hitung[0]
    print(f"Jumlah node (termasuk root) : {jumlah_node}  "
            f"-> edge = {jumlah_node - 1} (v - 1)")
    print(f"Panjang LIS                 : {hasil[0]}")
    print(f"Semua LIS ({len(hasil[1])} kemungkinan):")
    for i, jalur in enumerate(hasil[1], 1):
        print(f"  {i}. ", end="")
        cetak_jalur(jalur)


def baca_n():
    teks = input(f"Jumlah bilangan (1-{MAKS_N}): ")
    try:
        n = int(teks)
    except ValueError:
        print("Input tidak valid.")
        return None
    if n < 1 or n > MAKS_N:
        print("Input tidak valid.")
        return None
    return n


def input_manual():
    n = baca_n()
    if n is None:
        return None
    teks = input(f"Masukkan {n} bilangan (pisah spasi): ")
    try:
        deret = [int(x) for x in teks.split()]
    except ValueError:
        print("Input tidak valid.")
        return None
    if len(deret) != n:
        print(f"Input tidak valid: harus tepat {n} bilangan.")
        return None
    return deret


def contoh_slide():
    return [4, 1, 13, 7, 0, 2, 8, 11, 3]


def deret_acak():
    n = baca_n()
    if n is None:
        return None
    return [random.randint(0, 19) for _ in range(n)]


def main():
    tampil_pohon = True

    while True:
        print("\n===== LIS dengan Tree =====")
        print("1. Input deret sendiri")
        print("2. Pakai contoh slide (4 1 13 7 0 2 8 11 3)")
        print("3. Deret acak")
        print(f"4. Gambar pohon: {'ON' if tampil_pohon else 'OFF'} (ketik 4 untuk ubah)")
        print("0. Keluar")
        pilihan = input("Pilih: ").strip()

        if pilihan == "1":
            deret = input_manual()
        elif pilihan == "2":
            deret = contoh_slide()
        elif pilihan == "3":
            deret = deret_acak()
        elif pilihan == "4":
            tampil_pohon = not tampil_pohon
            continue
        elif pilihan == "0":
            break
        else:
            print("Pilihan tidak dikenal.")
            continue

        if deret is not None:
            proses(deret, tampil_pohon)

    print("Selesai.")


if __name__ == "__main__":
    main()