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

Untuk memudahkan penjelasan. Kami menggunakan contoh tree untuk deret 1, 2:

```
root
├── 1
│   └── 2
└── 2
```
1. ```class Node```
   Setiap node menyimpan:
   - `label`: Teks yang ditampilkan. Misal: "root", "1", "2". Akan digunakan untuk menggambar tree
   - `nilai`: Angkanya. root = 0. Akan digunakan untuk membandingkan dan mencatata jalur LIS
   - `anak`: Daftar node anaknya, diawali dengan kosong. Akan digunakan untuk membentuk pohon
   - `x` dan `level`: Kolom dan kedalaman, diawali dengan 0. Akan digunakan untuk menggambar (diisi `atur_posisi`)

2. `bangun_pohon(deret, posisi, hitung)`: membangun pohon (Langkah 1)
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
     

## Cara Menjalankan

<!-- Langkah-langkah menjalankan program -->

## Hasil / Output

<!-- Contoh output atau screenshot hasil -->
