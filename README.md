# Poker 5-Card Draw — Tkinter

Game poker **5-Card Draw** untuk 2 pemain (hot-seat) dengan GUI desktop Python Tkinter.
Proyek Ujian Akhir Semester mata kuliah **Pemrograman Dasar** — Semester 1, Informatika.

## Fitur

- **2 pemain hot-seat** dengan nama & foto profil yang bisa dikustomisasi
- **Alur ronde lengkap**: Ante → Ronde taruhan (BET / CALL / FOLD) → Draw (buang & ambil kartu baru) → Showdown
- **Evaluasi 9 tingkat kombinasi** dari High Card sampai Royal Flush
- **Sistem koin**: modal awal 1000, ante 100 per ronde, pot terakumulasi
- **Halaman Customize**: ganti nama pemain dan gambar profil masing-masing
- **Aset gambar** (meja, kartu tertutup, bendera, profil) dibundel di `image/`

## Struktur Proyek

| File | Isi |
|---|---|
| `main.py` | Entry point, membangun frame menu / game / customize |
| `game_state.py` | State global: deck, tangan pemain, koin, pot, fase permainan |
| `game_logic.py` | Aturan poker: deck, deal, evaluasi kombinasi, draw |
| `ui_controls.py` | Semua widget & rendering: kartu, background, taruhan, pemenang |
| `test_logic.py` | Unit test logika (17 test) |
| `rank_hand.csv` | Tabel peringkat kombinasi (High Card → Royal Flush) |
| `image/` | Aset visual |

## Cara Menjalankan

Butuh **Python 3.10+** (Tkinter sudah termasuk di installer resmi Python untuk Windows).

```bash
python main.py
```

## Menjalankan Test

```bash
python -m unittest test_logic -v
```

```
Ran 17 tests — OK
```

Test memakai mock untuk `messagebox` dan state, jadi bisa jalan headless tanpa membuka jendela.

## Aturan Permainan

1. Kedua pemain membayar **ante 100** koin, lalu masing-masing dibagi 5 kartu.
2. **Ronde taruhan**: pemain bisa menaikkan taruhan (BET), menyamakan (CALL), atau menyerah (FOLD).
3. **Draw**: pemain memilih kartu mana yang dibuang, lalu mendapat kartu pengganti dari deck.
4. **Showdown**: kombinasi terbaik menang dan mengambil seluruh pot.

Peringkat tangan (rendah → tinggi): High Card, One Pair, Two Pair, Three of a Kind, Straight, Flush, Full House, Four of a Kind, Straight Flush, Royal Flush.

## Catatan Teknis

- `game_logic.py` menulis ulang `rank_hand_desc.csv` saat pertama diimpor (tabel peringkat terurut menurun) — file itu artefak runtime dan tidak di-commit.
- Deck dibuat ulang otomatis saat habis, jadi satu sesi bisa berjalan tanpa batas ronde.

## Lisensi

Proyek akademik — bebas dipelajari dan dipakai sebagai referensi belajar.
