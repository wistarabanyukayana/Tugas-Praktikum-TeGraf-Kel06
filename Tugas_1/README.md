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


## Cara Menjalankan

<!-- Langkah-langkah menjalankan program -->

## Hasil / Output

<!-- Contoh output atau screenshot hasil -->
