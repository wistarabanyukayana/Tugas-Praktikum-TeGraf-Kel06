# Tugas 1

## Soal

![Soal](./SOAL.png)
<img width="887" height="656" alt="image" src="https://github.com/user-attachments/assets/d9edc8ff-70ce-4c46-a0fc-b24853344cb2" />


## Pendekatan & Algoritma

Memakai konsep dari slide "Tree & Properties" (hal 3), yaitu aplikasi tree untuk mencari LIS dari deret 4, 1, 13, 7, 0, 2, 8, 11, 3.

Cara membangun pohon:
1. Root kosong di puncak. Anak-anak root adalah semua angka pada deret.
2. Anak dari sebuah node X adalah angka-angka di sebelah kanan X pada deret yang nilainya lebih besar dari X.
3. Setiap path dari root ke bawah adalah satu subsequence naik. Path terpanjang adalah LIS.

Cara menelusurinya: DFS (depth-first) dengan backtracking. Pohon tidak disimpan di memori. Program menelusurinya langsung dan mencatat path terpanjang. Kompleksitasnya sekitar O(2ⁿ)
Kami menentukan maksimal bilangan yang bisa diinput adalah 30 bilangan. Serta lebar maksimal pohonnya adalah 200
   
## Penjelasan Kode

| Bagian | Penjelasan Singkat |
|---|---|
| `class Node` | Satu node pohon. Isinya `label` (teks yang ditampilkan), `nilai` (angka untuk perbandingan), `anak` (daftar anak), serta `x` dan `level` untuk posisi saat digambar. |
| `bangun_pohon(deret, posisi, hitung)` | **Langkah 1.** Membuat node, lalu menambahkan sebagai anak semua angka di sebelah kanan yang lebih besar (untuk root, semua angka). Dipanggil rekursif sampai tidak ada anak lagi. `hitung` menghitung jumlah node. |
| `cari_lis(node, jalur, hasil)` | **Langkah 2.** DFS dari root. Setiap anak dimasukkan ke `jalur` (`append`), ditelusuri lebih dalam, lalu dikeluarkan lagi (`pop`, *backtrack*). Jalur yang lebih panjang menggantikan hasil lama. Jalur yang sama panjang ikut disimpan tanpa duplikat. |
| `atur_posisi`, `gambar_garis`, `gambar_label`, `gambar_pohon` | **Langkah 3.** Daun diberi kolom berurutan dari kiri, dan induk diletakkan di tengah anak-anaknya. Garis `.` dan `/ \ \|` digambar dulu, baru label ditulis di atasnya, lalu dicetak per baris. Kalau lebarnya lebih dari `MAKS_LEBAR` (600 kolom), gambar tidak dibuat dan muncul pesan. |
| `proses(deret, tampil_pohon)` | Menjalankan langkah 1 sampai 3, lalu mencetak jumlah node, jumlah edge (v − 1), panjang LIS, dan semua LIS. |
| `input_manual`, `contoh_slide`, `deret_acak` | Tiga cara mengisi deret. Input divalidasi (harus angka dan jumlahnya tepat), jadi program tidak error kalau yang diketik salah. |
| `main()` | Menu berulang sampai pengguna memilih keluar. |

Untuk memudahkan penjelasan. Kami menggunakan contoh tree untuk deret 1, 2:

```
root
├── 1
│   └── 2
└── 2
```
#### 1. ```class Node``` 
   Setiap node menyimpan:
   - `label`: Teks yang ditampilkan. Misal: "root", "1", "2". Akan digunakan untuk menggambar tree
   - `nilai`: Angkanya. root = 0. Akan digunakan untuk membandingkan dan mencatata jalur LIS
   - `anak`: Daftar node anaknya, diawali dengan kosong. Akan digunakan untuk membentuk pohon
   - `x` dan `level`: Kolom dan kedalaman, diawali dengan 0. Akan digunakan untuk menggambar (diisi `atur_posisi`)

#### 2. `bangun_pohon(deret, posisi, hitung)`: membangun pohon (Langkah 1) 
   - `posisi`: indeks angka di deret. Nilai -1 berarti root, karena root bukan angka dari deret.
   - `hitung`: daftar berisi satu angka, [0], yang bertambah satu setiap node dibuat. Dipakai daftar, bukan angka biasa, supaya perubahan terbawa keluar dari semua pemanggilan rekursif.

     Langkah-langkahnya:
     1. Tambah penghitung node, lalu buat node. Kalau posisi == -1 namanya "root", kalau bukan namanya angka di deret[posisi].
     2. Cek semua angka di sebelah kanan: for j in range(posisi + 1, len(deret)). Untuk root, semuanya jadi anak. Untuk node lain, hanya yang lebih besar (deret[j] > deret[posisi]).
     3. Untuk setiap angka yang lolos, panggil bangun_pohon lagi (rekursif) dan pasang hasilnya sebagai anak.
     4. Kembalikan node itu.
    
     Contoh menggunakan deret 1, 2:
     1. Root, lalu angka di kanan: 1 dan 2, keduanya jadi anak.
     2. Untuk 1: angka di kanannya adalah 2, dan 2 > 1, jadi 2 jadi anak dari 1.
     3. Untuk 2 (anak root): tidak ada angka di kanannya, jadi ia daun.
     4. Total 4 node, sehingga hitung menjadi 4.

#### 3. `cari_lis(node, jalur, hasil)`

- `jalur` = angka dari root sampai node yang sedang dikunjungi.
- `hasil` = `[panjang_terbaik, daftar_semua_LIS]`.
- Di setiap node: jika `jalur` lebih panjang dari yang terbaik, hasil lama dibuang; jika sama panjang dan belum ada, jalur disimpan. Lalu tiap anak ditelusuri dengan pola `append` → rekursi → `pop` (*backtracking*).
 
Jejak `jalur` pada `[1, 2]`: `[]` → `[1]` (LIS = `[1]`) → `[1, 2]` (LIS = `[1, 2]`) → `[1]` → `[]` → `[2]` (lebih pendek, diabaikan). Hasil: panjang 2, satu LIS `1 -> 2`.

#### 4. `atur_posisi(node, level, st)`
 
Mengisi `level` dan `x` tiap node (belum menggambar).
 
- **Daun:** `x = daun * slot + slot // 2`, kolom berurutan dari kiri.
- **Node dengan anak:** `x` di tengah anak pertama dan anak terakhir: `(x_anak_pertama + x_anak_terakhir) // 2`.
- `st` menyimpan `slot` (lebar jatah tiap daun), `daun` (penghitung daun), dan `level_maks`.
 
Pada `[1, 2]` (slot = 4): daun `2` (anak dari `1`) `x = 2`; node `1` `x = 2`; daun `2` (anak root) `x = 6`; root `x = 4`.

#### 5. `gambar_garis(node, kanvas)`
 
Menulis garis di kanvas (daftar baris berisi karakter spasi):
 
- Garis horizontal `.` di baris node, dari kolom anak pertama sampai anak terakhir (hanya jika anak > 1).
- Di baris tepat di bawahnya, di kolom tiap anak: `/` untuk anak paling kiri, `\` untuk anak paling kanan, `|` untuk anak di tengah atau anak tunggal.
 
#### 6. `gambar_label(node, kanvas)`
 
Menulis `label` di baris `level * 2`, berpusat di kolom `x` (mulai dari `x - panjang_label // 2`). Dipanggil **setelah** `gambar_garis` agar angka menimpa garis, bukan sebaliknya.
 
#### 7. `gambar_pohon(root, deret)`
 
Mengatur semuanya: menentukan lebar slot dari angka terpanjang → `atur_posisi` → menghitung lebar kanvas (`daun * slot + 4`) → jika melebihi `MAKS_LEBAR` (600) tampilkan pesan dan berhenti → buat kanvas (`level_maks * 2 + 1` baris) → `gambar_garis` → `gambar_label` → cetak tiap baris (`rstrip` membuang spasi di ujung kanan).
 
#### 8. `proses(deret, tampil_pohon)`
 
Deret kosong → pesan dan berhenti. Selanjutnya: cetak deret → `bangun_pohon` → `cari_lis` → gambar pohon (jika `tampil_pohon`) → cetak jumlah node, jumlah edge (`jumlah_node - 1`), panjang LIS, dan semua LIS.
 
Output untuk `[1, 2]`:
 
```
Jumlah node (termasuk root) : 4  -> edge = 3 (v - 1)
Panjang LIS                 : 2
Semua LIS (1 kemungkinan):
  1. 1 -> 2
```
 
#### 9. `baca_n`, `input_manual`, `contoh_slide`, `deret_acak`
 
Semuanya mengembalikan satu deret, atau `None` jika gagal.
 
- `baca_n()`: meminta jumlah bilangan; tidak valid jika bukan angka atau di luar 1–20.
- `input_manual()`: memakai `baca_n()`, lalu membaca angka satu baris (`split()`); ditolak jika ada yang bukan angka (`try/except ValueError`) atau jumlahnya tidak tepat `n`.
- `contoh_slide()`: mengembalikan `[4, 1, 13, 7, 0, 2, 8, 11, 3]`.
- `deret_acak()`: `n` angka acak 0–19 (`random.randint`).
 
#### 10. `main()`
 
Variabel `tampil_pohon` menyimpan status ON/OFF gambar pohon. Loop `while True` menampilkan menu: pilihan `1/2/3` mengisi `deret`, `4` membalik `tampil_pohon` (lalu `continue`), `0` keluar (`break`), selain itu pesan "Pilihan tidak dikenal". Di akhir tiap iterasi, jika `deret is not None`, dipanggil `proses(deret, tampil_pohon)`. Baris `if __name__ == "__main__"` membuat `main()` hanya jalan saat file dieksekusi langsung.

## Cara Menjalankan

Prasyarat: Python 3 sudah terpasang
 
```
cd <folder tempat tugas_1.py berada>
python tugas_1.py
```
 
Jika perintah `python` tidak dikenali di Windows, gunakan `py tugas_1.py`.

Lebarkan jendela terminal agar gambar pohon tidak terpotong.

## Hasil / Output

<img width="1070" height="817" alt="image" src="https://github.com/user-attachments/assets/b4efc90c-3a5f-49ff-acf0-e83c25ee4c17" />

