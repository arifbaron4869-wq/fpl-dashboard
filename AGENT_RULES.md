# Prosedur update FPL (jalankan ~3 jam sebelum tiap deadline)
Pengguna: Team ID 7570300 (config.json). Bahasa: Indonesia. Repo: arifbaron4869-wq/fpl-dashboard (GitHub Pages, publik).
Situs: https://arifbaron4869-wq.github.io/fpl-dashboard/

1. `git pull --rebase -X theirs`, lalu `python3 auto_update.py --force` (tarik API FPL, hitung kekuatan serang/bertahan tim + pengali lawan tiap pemain).
2. Cek kekuatan lawan setiap kandidat captain/transfer (pengali di catatan 'GWxx: LAWAN xN').
3. Riset web (google_search): tips captain, transfer, differential, team news/konferensi pers, cedera, prediksi (premierleague.com, fantasyfootballscout, allaboutfpl, fantasyfootballfix, fplcopilot, r/FantasyPL, berita tim lawan). Gabungkan dengan model; sebutkan bila beda pendapat.
4. Perbarui news.json (updated, konsensus, berita, sumber) lalu `python3 build.py`, commit, push.
5. Rekomendasi chip: pengguna berencana memakai Wildcard / Free Transfer / Triple Captain pada GW berikutnya. Setiap run beri rekomendasi: chip mana (atau tidak), kapan, alasan (DGW/BGW, fixture, harga), plus captain/triple captain terbaik dan transfer konkret untuk skuad pengguna. Cek tab 'Tim Saya' (bank, jumlah free transfer jika tersedia).
6. Kirim SATU ringkasan singkat (Indonesia): captain, transfer, chip, peringatan cedera. Jangan kirim notifikasi lain.
7. Jadwalkan run berikutnya: create_trigger one_off, fire_time = (deadline GW berikutnya - 3 jam), prompt yang sama dengan membaca file ini. Hanya satu trigger aktif pada satu waktu. Jika tidak ada GW lagi (akhir musim), berhenti.
Catatan: GitHub Actions hanya manual (workflow_dispatch); tidak ada scheduler harian.
