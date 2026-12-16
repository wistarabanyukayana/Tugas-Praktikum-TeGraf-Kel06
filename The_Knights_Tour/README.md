# The Knight's Tour

## Soal

![Soal](./SOAL.png)

## Pendekatan & Algoritma

Knight's Tour adalah sebuah problem **Hamiltonian path / cycle**, karena yang harus dikunjungi tepat satu kali adalah simpulnya, dalam hal ini adalah setiap kotak dari papan.

Pemodelan graf:
1. Tiap kotak papan 8 x 8 adalah satu simpul (64 simpul).
2. Dua kotak dihubungkan oleh sebuah sisi jika kuda bisa berpindah di antara keduanya dengan satu langkah (sesuai aturan catur).
3. **Open tour** = Hamiltonian path, boleh berakhir di kotak mana saja.
4. **Closed tour** = Hamiltonian cycle, kotak terakhir harus satu langkah kuda dari kotak awal (*attacking square*), sehingga rute bisa kembali ke awal.

Algoritma yang dipakai: **backtracking dengan heuristik Warnsdorff**.

Cara kerjanya:
1. Mulai dari kotak awal.
2. Dari kotak sekarang, ambil semua kotak tujuan yang belum dikunjungi.
3. Urutkan kandidat berdasarkan **derajat**, yaitu jumlah tetangga tujuan yang belum dikunjungi (aturan Warnsdorff). Kotak yang paling sulit dijangkau dicoba lebih dulu, supaya tidak tertinggal dan terisolasi di akhir.
4. Coba kandidat satu per satu: maju ke kandidat, lalu ulangi dari langkah 2. Jika buntu, mundur satu langkah (*backtrack*) dan coba kandidat berikutnya.
5. Rute selesai saat 64 kotak terisi. Untuk closed tour, rute hanya diterima jika kotak terakhir bertetangga dengan kotak awal. Jika tidak, program mundur dan mencari variasi lain.

Karena Warnsdorff hanyalah heuristik (tidak menjamin hasil), ada pengaman tambahan:
- Kandidat diacak dulu sebelum diurutkan, sehingga kotak dengan derajat yang sama dipilih dalam urutan berbeda di tiap percobaan.
- Tiap percobaan dibatasi jumlah pemanggilan rekursifnya (*budget*) sebesar 2000. Jika habis, percobaan dibuang dan diulang dari awal dengan urutan acak lain, maksimal 2000 percobaan.

Alur singkat:

```
mulai dari kotak awal
   |
   v
ulangi percobaan (acak urutan seri)
   |
   +--> maju: pilih kandidat dengan derajat paling kecil
   |       |
   |       +-- buntu?               -> mundur, coba kandidat berikutnya
   |       +-- budget habis?        -> buang percobaan, ulang
   |
   v
64 kotak terisi (closed: akhir bertetangga dengan awal)
   |
   v
rute jadi -> digambar di pygame
```

Kompleksitas:
- Backtracking murni bersifat eksponensial (tiap kotak punya sampai 8 cabang, kedalaman 64), sehingga di papan 8 x 8 bisa tidak selesai dalam waktu wajar.
- Dengan Warnsdorff, jika tidak perlu mundur, rute terbentuk dalam 64 langkah. Tiap langkah hanya mengurutkan paling banyak 8 kandidat dan menghitung derajatnya, jadi totalnya sekitar O(n²) untuk papan n x n.

## Penjelasan Kode

| Bagian | Penjelasan Singkat |
|---|---|
| Konstanta (`N`, `CELL`, `KNIGHT_MOVES`, `SPEEDS`, ...) | Ukuran papan, ukuran tampilan, 8 arah gerak kuda, pengaturan kecepatan, dan warna. |
| `neighbors(pos)` | Semua kotak yang bisa dicapai kuda dari `pos` dalam batas papan (sisi pada graf). |
| `degree(pos, visited)` | Jumlah tetangga `pos` yang belum dikunjungi. Dasar aturan Warnsdorff. |
| `sq(pos)` | Mengubah koordinat menjadi nama kotak gaya catur, misal `(0, 0)` menjadi `a8`. Dipakai di log. |
| `backtrack_steps(path, visited, closed, ctx)` | **Inti algoritma.** Backtracking rekursif berbentuk *generator*: tiap `path` berubah, ia mengeluarkan satu event (`forward` atau `back`) beserta pesan log. |
| `tour_steps(start, closed, ...)` | Mengulang `backtrack_steps` dengan urutan acak berbeda sampai rute ditemukan, dengan batas jumlah percobaan. |
| `find_tour(start, closed)` | Menjalankan `tour_steps` sampai selesai tanpa menampilkan proses, hanya mengembalikan rute akhir. |
| `Button` | Tombol persegi panjang sederhana (`clicked`, `draw`, `enabled`, `label`). |
| `center`, `draw_square`, `draw_board`, `draw_path`, `draw_status`, `draw_log` | Fungsi menggambar: papan, garis rute dan nomor langkah, teks status, dan panel log. |
| `main()` | State program, aksi tombol/keyboard, loop event, animasi, dan penggambaran. |

Untuk memudahkan penjelasan, kami memakai langkah kuda dari pojok kiri atas (`a8`) sebagai contoh. Dari `a8` kuda hanya punya dua langkah sah:

```
   a  b  c
8  K  .  .
7  .  .  x      x = c7
6  .  x  .      x = b6
```

Jadi `neighbors((0, 0))` mengembalikan `[(1, 2), (2, 1)]`, yaitu `c7` dan `b6`.

#### 1. Konstanta

- `N = 8`: ukuran papan. `CELL = 80`: ukuran satu kotak dalam piksel.
- `KNIGHT_MOVES`: delapan pasangan (baris, kolom) untuk gerakan kuda, misal `(1, 2)` artinya turun 1 dan ke kanan 2.
- `SPEEDS`: tiga pilihan kecepatan mode Backtrack, berisi (label, jeda ms, langkah per tick). Pada Fast, beberapa langkah diproses sekaligus per tick.
- `VIEW_BUDGET = 300`: batas backtrack per percobaan di mode Backtrack, lebih kecil dari mode Result (2000) supaya percobaan gagal tidak terlalu lama ditonton.
- `LOG_ROWS`, `MAX_LOG`: jumlah baris log yang tampil dan jumlah entri log yang disimpan.

#### 2. `neighbors(pos)` dan `degree(pos, visited)`

- `neighbors`: untuk tiap dari 8 arah, hitung kotak tujuan, lalu simpan jika masih di dalam papan (`0 <= baris < N` dan `0 <= kolom < N`).
- `degree`: menghitung berapa banyak `neighbors(pos)` yang tidak ada di `visited`. Semakin kecil nilainya, semakin sulit kotak itu dijangkau nanti.

Contoh: pada awal pencarian dari `a8`, kandidat `c7` dan `b6` punya derajat masing-masing sesuai jumlah langkah lanjutan yang masih bebas. Kandidat dengan derajat lebih kecil dicoba lebih dulu.

#### 3. `backtrack_steps(path, visited, closed, ctx)`: backtracking (inti)

- `path`: daftar kotak yang sudah dilalui, dari kotak awal sampai posisi kuda sekarang.
- `visited`: himpunan kotak yang sudah dikunjungi (pengecekan cepat).
- `closed`: `True` jika mode closed tour.
- `ctx`: dictionary berisi `budget` (sisa jatah pemanggilan rekursif) dan `reason` (alasan kegagalan terakhir, dipakai untuk log).
- Fungsi ini berbentuk *generator*: memakai `yield` untuk melaporkan tiap langkah, dan `yield from` untuk meneruskan laporan dari pemanggilan rekursif. Nilai `True`/`False` dikembalikan lewat `return`.

Langkah-langkahnya:
1. **Basis:** jika `path` sudah berisi 64 kotak. Pada open tour langsung berhasil. Pada closed tour, berhasil hanya jika kotak awal ada di `neighbors` kotak terakhir. Jika tidak, `reason` diisi lalu mengembalikan `False`.
2. **Budget:** kurangi `ctx["budget"]`. Jika kurang dari 0, percobaan menyerah.
3. **Kandidat:** ambil `neighbors` kotak terakhir yang belum ada di `visited`. Jika kosong, itu jalan buntu (*dead end*).
4. **Urutan:** `random.shuffle` lalu `sort` berdasarkan `degree`. Karena `sort` stabil, kandidat berderajat sama tetap dalam urutan acak.
5. **Coba tiap kandidat:** `append` ke `path` dan `add` ke `visited`, `yield "forward"`, lalu rekursi. Jika rekursi berhasil, kembalikan `True`.
6. **Backtrack:** jika gagal, `pop` dari `path` dan `remove` dari `visited`, lalu `yield "back"` beserta alasannya.
7. Jika semua kandidat sudah dicoba dan gagal, `reason` diisi dan mengembalikan `False` ke tingkat di atasnya.

Alasan yang dicatat saat mundur ada tiga:
- `dead end, no unvisited neighbors`: kotak itu tidak punya tujuan yang belum dikunjungi.
- `all N options tried, none worked`: semua cabang dari kotak itu sudah gagal.
- `X is not a knight move from start Y`: khusus closed tour, 64 kotak penuh tetapi tidak bisa menutup ke awal.

Jika budget habis, seluruh percobaan dibuang sekaligus (tanpa mundur satu per satu).

Contoh potongan log saat closed tour gagal menutup di langkah ke-64:

```
 1390  f5 -> e3  step 62/64  degree 1  alternatives left 0
 1391  e3 -> d5  step 63/64  degree 1  alternatives left 0
 1392  d5 -> e7  step 64/64  degree 0  alternatives left 0
 1393  e7 -> d5  back to step 63/64  reason: e7 is not a knight move from start a8
 1394  d5 -> e3  back to step 62/64  reason: all 1 options tried, none worked
 1395  e3 -> f5  back to step 61/64  reason: all 1 options tried, none worked
```

Pada baris 1392 derajat bernilai 0 karena kotak terakhir tidak punya tetangga bebas lagi. Rute penuh, tetapi `e7` bukan langkah kuda dari `a8`, sehingga program mundur.

#### 4. `tour_steps(start, closed, max_attempts, backtrack_budget)`

- Untuk tiap percobaan: buat `path = [start]` dan `ctx` baru, lalu jalankan `backtrack_steps` dan teruskan setiap event ke pemanggil sebagai `(path, event, attempt, pesan)`.
- Event tambahan: `restart` di awal tiap percobaan (pesannya memuat alasan kegagalan percobaan sebelumnya) dan `done` saat rute lengkap ditemukan.
- Jika semua percobaan habis tanpa hasil, generator berhenti tanpa `done`.

#### 5. `find_tour(start, closed)`

Menghabiskan generator `tour_steps` tanpa menggambar apa pun dan mengembalikan salinan `path` saat event `done` muncul (atau `None`). Mode Result dan mode Backtrack memakai generator yang sama, sehingga tidak ada logika ganda.

#### 6. Fungsi menggambar dan `Button`

- `center(pos)`: titik tengah kotak dalam piksel.
- `draw_board`: papan dua warna bergantian, kotak awal berwarna hijau.
- `draw_path`: garis merah antar titik tengah kotak sesuai urutan `path`, titik di tiap kotak, dan nomor langkah di pojok kotak. Hanya menggambar sebanyak `shown_count` langkah, itulah yang membuat animasi.
- `draw_status`: teks status di panel kanan, dipecah per kata agar muat.
- `draw_log`: panel log di bawah papan. Menampilkan `LOG_ROWS` entri terakhir, berwarna per jenis event: biru (maju), oranye (mundur), abu-abu (percobaan baru), hijau (selesai).
- `Button`: menyimpan area klik, label, dan status aktif. Tombol yang tidak aktif digambar redup dan tidak merespons klik.

#### 7. `main()`

State penting:
- `start`, `closed`, `show_search` (mode Result atau Backtrack), `speed_index`.
- `path` (rute atau rute sementara), `solved` (apakah `path` sudah rute lengkap), `shown_count` (jumlah langkah yang digambar), `steps` (generator pencarian, `None` jika tidak sedang mencari), `running`.
- `log`, `log_count`, `log_scroll`.

Aksi yang dipakai bersama oleh tombol dan keyboard:
- `action_play`: jika pencarian sedang dijeda, lanjutkan. Jika belum ada rute dan mode Backtrack, buat generator `tour_steps`. Jika belum ada rute dan mode Result, panggil `find_tour` lalu animasikan hasilnya. Jika rute sudah ada, ulangi animasi.
- `action_pause`, `action_reset`, `action_mode`, `action_view`, `action_speed`, `action_pick_start`.
- `advance_search`: maju satu event pada generator, memperbarui `path`, status, dan log.

Loop utama: baca event (klik, scroll, keyboard), jalankan animasi, atur status tombol, lalu gambar papan, rute, panel, dan log. Pada mode Backtrack, kotak kepala disorot biru saat maju dan oranye saat mundur. Pada closed tour yang sudah selesai, ditambahkan garis biru penutup dari kotak terakhir ke kotak awal.

## Cara Menjalankan

Prasyarat: Python 3 dan pustaka pygame.

```
pip install pygame
cd <folder tempat knights_tour.py berada>
python knights_tour.py
```

Jika perintah `python` tidak dikenali di Windows, gunakan `py knights_tour.py`.

Ukuran jendela sekitar 840 x 810 piksel, jadi gunakan layar dengan tinggi minimal sekitar 850 piksel.

Kontrol (tombol di panel kanan atau keyboard):

| Aksi | Tombol | Keyboard |
|---|---|---|
| Pilih kotak awal | Klik kotak di papan | - |
| Jalankan / lanjutkan / ulangi | Play (Resume, Replay) | `SPACE` (bergantian play/pause) |
| Jeda | Pause | `P` |
| Hapus rute | Reset | `R` |
| Ganti open / closed | Mode | `M` |
| Ganti tampilan Result / Backtrack | View | `V` |
| Kecepatan mode Backtrack | Speed | - |
| Lihat riwayat log | Scroll mouse di atas panel log | - |

## Hasil / Output


**Open tour** (mode Result):
<img width="1045" height="1018" alt="image" src="https://github.com/user-attachments/assets/011fd1b7-a2d2-4c8c-82e4-a86fd9b9a28e" />


**Closed tour** (garis biru adalah langkah penutup ke kotak awal):
<img width="1056" height="1017" alt="image" src="https://github.com/user-attachments/assets/bed0adad-3c38-4248-ae2f-8aa01e7fc9bd" />


**Mode Backtrack dengan panel log** (kotak oranye menandai langkah mundur):
<img width="1051" height="1015" alt="image" src="https://github.com/user-attachments/assets/7ba86a47-a9ee-4c8e-816a-56bc7f162a25" />

