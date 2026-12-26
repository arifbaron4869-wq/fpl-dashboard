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

# Prosedur REVIEW (setelah tiap GW selesai)
Jadwal: one_off, ~12-14 jam setelah kickoff laga TERAKHIR GW tersebut (poin & bonus sudah final). Cek `events[].finished`/`data_checked` di bootstrap-static; jika belum, tunggu/jadwalkan ulang +3 jam.
1. Tarik `entry/7570300/` , `entry/7570300/event/{GW}/picks/` (picks, auto-subs, chip aktif, transfer & biaya, `entry_history`: points, rank, overall rank, bank, value) dan `event/{GW}/live/` untuk poin tiap pemain.
2. Hitung: total poin GW vs rata-rata GW (`events[].average_entry_score`) dan top (`highest_score`); poin captain (dan kalau captain lain apa yang terbaik di skuad / seandainya VC, selisihnya); poin bench yang terbuang; transfer masuk/keluar dan dampaknya (+/- poin vs pemain yg dijual, minus biaya transfer); perubahan rank.
3. Evaluasi keputusan vs rekomendasi sebelumnya (captain dan transfer yang disarankan model/riset: benar atau salah, kenapa). Catat pelajaran untuk kalibrasi model (mis. pengali lawan, form vs fixture).
4. Tampilkan hasil di dashboard: tulis review.json (list per GW) dan render bagian 'Review GW' (tambahkan ke render.py bila belum ada), build, commit, push.
5. Kirim SATU ringkasan singkat Indonesia (poin, rank, captain, bench, keputusan terbaik/terburuk, 1-2 pelajaran). Jangan kirim notifikasi lain.
6. Jadwalkan review GW berikutnya (one_off) dan pastikan jadwal 'update pra-deadline' tetap ada. Dua jenis jadwal berjalan bergantian: pra-deadline (rekomendasi) dan pasca-GW (review).
