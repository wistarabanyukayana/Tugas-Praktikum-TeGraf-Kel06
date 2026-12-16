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

```
#include <bits/stdc++.h>
using namespace std;

const int MAKS_N = 20;      
const int MAKS_LEBAR = 200;

struct Node {
    string label;
    int nilai;
    vector<Node*> anak;
    int x;
    int level;
};

vector<int> deret;
vector<vector<int> > semuaLIS;
size_t panjangTerbaik = 0;
long long jumlahNode = 0;
bool tampilPohon = true;

Node* bangunPohon(int posisi) {
    Node* n = new Node();
    n->x = 0; n->level = 0;
    jumlahNode++;

    if (posisi == -1) { n->label = "root"; n->nilai = 0; }
    else {
        n->nilai = deret[posisi];
        ostringstream s; s << deret[posisi];
        n->label = s.str();
    }

    for (int j = posisi + 1; j < (int)deret.size(); j++) {
        if (posisi == -1 || deret[j] > deret[posisi])
            n->anak.push_back(bangunPohon(j));
    }
    return n;
}

void hapusPohon(Node* n) {
    for (size_t i = 0; i < n->anak.size(); i++) hapusPohon(n->anak[i]);
    delete n;
}

// LIS
void cariLIS(Node* n, vector<int>& jalur) {
    if (jalur.size() > panjangTerbaik) {
        panjangTerbaik = jalur.size();
        semuaLIS.clear();
    }
    if (!jalur.empty() && jalur.size() == panjangTerbaik) {
        bool sudahAda = false;
        for (size_t i = 0; i < semuaLIS.size(); i++)
            if (semuaLIS[i] == jalur) sudahAda = true;
        if (!sudahAda) semuaLIS.push_back(jalur);
    }
    //backtrack
    for (size_t i = 0; i < n->anak.size(); i++) {
        jalur.push_back(n->anak[i]->nilai);
        cariLIS(n->anak[i], jalur);
        jalur.pop_back();
    }
}

int lebarSlot = 4;
int daunKe = 0;
int levelMaks = 0;

void aturPosisi(Node* n, int level) {
    n->level = level;
    if (level > levelMaks) levelMaks = level;

    if (n->anak.empty()) {
        n->x = daunKe * lebarSlot + lebarSlot / 2;
        daunKe++;
    } else {
        for (size_t i = 0; i < n->anak.size(); i++) aturPosisi(n->anak[i], level + 1);
        n->x = (n->anak.front()->x + n->anak.back()->x) / 2;
    }
}

void gambarGaris(Node* n, vector<string>& kanvas) {
    int baris = n->level * 2;
    size_t k = n->anak.size();

    if (k > 0) {
        if (k > 1)
            for (int c = n->anak.front()->x; c <= n->anak.back()->x; c++)
                kanvas[baris][c] = '_';

        for (size_t i = 0; i < k; i++) {
            char tanda = '|';
            if (k > 1 && i == 0)      tanda = '/';
            else if (k > 1 && i == k - 1) tanda = '\\';
            kanvas[baris + 1][n->anak[i]->x] = tanda;
        }
    }
    for (size_t i = 0; i < k; i++) gambarGaris(n->anak[i], kanvas);
}

void gambarLabel(Node* n, vector<string>& kanvas) {
    int baris = n->level * 2;
    int mulai = n->x - (int)n->label.size() / 2;
    if (mulai < 0) mulai = 0;
    for (size_t i = 0; i < n->label.size(); i++)
        kanvas[baris][mulai + i] = n->label[i];
    for (size_t i = 0; i < n->anak.size(); i++) gambarLabel(n->anak[i], kanvas);
}

void gambarPohon(Node* root) {
    size_t maksDigit = 1;
    for (size_t i = 0; i < deret.size(); i++) {
        ostringstream s; s << deret[i];
        if (s.str().size() > maksDigit) maksDigit = s.str().size();
    }
    lebarSlot = (int)maksDigit + 2;
    if (lebarSlot < 4) lebarSlot = 4;

    daunKe = 0; levelMaks = 0;
    aturPosisi(root, 0);

    int lebar = daunKe * lebarSlot + 4;
    if (lebar > MAKS_LEBAR) {
        cout << "(Pohon terlalu lebar untuk digambar: " << lebar
             << " kolom. Gunakan deret lebih pendek.)\n";
        return;
    }

    vector<string> kanvas(levelMaks * 2 + 1, string(lebar, ' '));
    gambarGaris(root, kanvas);
    gambarLabel(root, kanvas);

    for (size_t i = 0; i < kanvas.size(); i++) {
        size_t akhir = kanvas[i].find_last_not_of(' ');
        cout << kanvas[i].substr(0, akhir + 1) << "\n";
    }
}

void cetakJalur(const vector<int>& v) {
    for (size_t i = 0; i < v.size(); i++) {
        cout << v[i];
        if (i + 1 < v.size()) cout << " -> ";
    }
    cout << "\n";
}

void proses() {
    if (deret.empty()) { cout << "Deret kosong.\n"; return; }

    semuaLIS.clear();
    panjangTerbaik = 0;
    jumlahNode = 0;

    cout << "\nDeret: ";
    for (size_t i = 0; i < deret.size(); i++) cout << deret[i] << " ";
    cout << "\n\n";

    Node* root = bangunPohon(-1);
    vector<int> jalur;
    cariLIS(root, jalur);
    if (tampilPohon) {
        gambarPohon(root);
        cout << "\n";
    }
    hapusPohon(root);

    cout << "Jumlah node (termasuk root) : " << jumlahNode
         << "  -> edge = " << jumlahNode - 1 << " (v - 1)\n";
    cout << "Panjang LIS                 : " << panjangTerbaik << "\n";
    cout << "Semua LIS (" << semuaLIS.size() << " kemungkinan):\n";
    for (size_t i = 0; i < semuaLIS.size(); i++) {
        cout << "  " << i + 1 << ". ";
        cetakJalur(semuaLIS[i]);
    }
}

bool bacaN(int& n) {
    cout << "Jumlah bilangan (1-" << MAKS_N << "): ";
    if (!(cin >> n) || n < 1 || n > MAKS_N) {
        cin.clear(); cin.ignore(10000, '\n');
        cout << "Input tidak valid.\n";
        return false;
    }
    return true;
}

void inputManual() {
    int n;
    if (!bacaN(n)) return;
    deret.assign(n, 0);
    cout << "Masukkan " << n << " bilangan (pisah spasi): ";
    for (int i = 0; i < n; i++) {
        if (!(cin >> deret[i])) {
            cin.clear(); cin.ignore(10000, '\n');
            cout << "Input tidak valid.\n";
            deret.clear();
            return;
        }
    }
    proses();
}

void contohSlide() {
    int contoh[] = {4, 1, 13, 7, 0, 2, 8, 11, 3};
    deret.assign(contoh, contoh + 9);
    proses();
}

void deretAcak() {
    int n;
    if (!bacaN(n)) return;
    deret.assign(n, 0);
    for (int i = 0; i < n; i++) deret[i] = rand() % 20;
    proses();
}

int main() {
    srand((unsigned)time(NULL));
    int pilihan;

    do {
        cout << "\n===== LIS dengan Tree =====\n";
        cout << "1. Input deret sendiri\n";
        cout << "2. Pakai contoh slide (4 1 13 7 0 2 8 11 3)\n";
        cout << "3. Deret acak\n";
        cout << "4. Gambar pohon: " << (tampilPohon ? "ON" : "OFF") << " (ketik 4 untuk ubah)\n";
        cout << "0. Keluar\n";
        cout << "Pilih: ";
        if (!(cin >> pilihan)) { cin.clear(); cin.ignore(10000, '\n'); pilihan = -1; }

        if      (pilihan == 1) inputManual();
        else if (pilihan == 2) contohSlide();
        else if (pilihan == 3) deretAcak();
        else if (pilihan == 4) tampilPohon = !tampilPohon;
        else if (pilihan != 0) cout << "Pilihan tidak dikenal.\n";
    } while (pilihan != 0);

    cout << "Selesai.\n";
    return 0;
}
```

## Cara Menjalankan

<!-- Langkah-langkah menjalankan program -->

## Hasil / Output

<!-- Contoh output atau screenshot hasil -->
