# Borneo Gaming Community (BGC)

Fondasi website resmi Borneo Gaming Community.

## Identitas visual
- Latar utama: `#080808`
- Merah utama: `#a6292b`
- Merah aksen: `#e23c3f`
- Maroon: `#5a1114`
- Teks: `#f4f1f1`
- Logo transparan: `assets/bgc-logo-transparent.webp`

## Struktur website
- `index.html` — halaman utama, profil komunitas, daftar game, kompetisi, peringkat, berita, dan tautan komunitas
- `assets/bgc-logo-transparent.webp` — logo BGC transparan
- `assets/css/style.css` — tampilan dan layout responsif
- `assets/js/main.js` — navigasi, pembacaan data JSON, dan kalkulasi peringkat
- `data/site.json` — informasi website dan kanal komunitas
- `data/games.json` — daftar game aktif
- `data/news.json` — berita komunitas
- `data/tournaments.json` — data turnamen
- `data/results.json` — aturan poin dan hasil turnamen terverifikasi
- `data/players.json` — profil pemain publik
- `data/teams.json` — profil tim publik
- `data/rankings.json` — cadangan data ranking (kalkulasi utama dibentuk dari hasil terverifikasi)

## Sistem peringkat tahap awal

Peringkat tim dan perorangan dihitung terpisah untuk setiap game. Sumber poinnya adalah posisi akhir turnamen yang hasilnya sudah diverifikasi.

### Usulan poin awal
| Posisi | Offline / turnamen besar | Fast turnamen |
|---|---:|---:|
| 1 | 10 | 5 |
| 2 | 5 | 3 |
| 3 | 3 | 2 |
| 4 | 2 | 1 |
| 5–8 | 1 | 0 |

Aturan poin disimpan pada `data/results.json` sehingga dapat diubah tanpa mengubah kode kalkulasi. Skema ini merupakan rancangan awal dan dapat disesuaikan sebelum BGC menetapkannya sebagai peraturan resmi.

### Cara penghitungan
- Hasil hanya dihitung jika `verified` bernilai `true`.
- Setiap hasil harus memiliki `gameCode`, `eventType`, `placement`, `team`, dan daftar `players`.
- Poin tim ditambahkan ke nama tim.
- Setiap pemain yang tercantum dalam roster pada hasil yang sama menerima poin perorangan yang sama.
- Hasil yang belum diverifikasi tidak masuk peringkat.
- Poin tidak diberikan dari kill, MVP, atau kemenangan match individual pada rancangan awal ini.

### Bentuk satu catatan hasil (contoh struktur)
```json
{
  "tournamentId": "BGC-001",
  "gameCode": "MLBB",
  "eventType": "offline",
  "placement": 1,
  "team": "Nama Tim",
  "players": ["Pemain 1", "Pemain 2", "Pemain 3", "Pemain 4", "Pemain 5"],
  "verified": true
}
```

Contoh ini hanya menjelaskan struktur data, bukan hasil turnamen sungguhan.

## Publikasi GitHub Pages
Repository menggunakan GitHub Pages. Pengaturan publikasi: **Settings → Pages → Deploy from a branch → main → /(root)**.

Repository ini bersifat publik. Jangan simpan kata sandi, nomor pribadi, dokumen identitas, atau informasi sensitif di dalam file JSON publik.

---
BGC — Rooted in Borneo. Connected through Games.
