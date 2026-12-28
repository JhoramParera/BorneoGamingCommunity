# Borneo Gaming Community — The Community Arena
Flask + SQLAlchemy; SQLite lokal, PostgreSQL produksi. Tidak menggunakan Firebase.

Deploy sebagai Python Web Service, bukan GitHub Pages. Build: `pip install -r requirements.txt`; Start: `gunicorn app:app`.

Hosting secrets: SECRET_KEY, DATABASE_URL, ADMIN_USERNAME, ADMIN_INITIAL_PASSWORD (bootstrap saja), GITHUB_TOKEN, GITHUB_REPOSITORY, GITHUB_BRANCH, COOKIE_SECURE=true. Hapus ADMIN_INITIAL_PASSWORD setelah admin pertama dibuat. GITHUB_TOKEN perlu izin Contents: Read and write. Jangan commit token/password.

Admin: /admin/login. CLI: `flask --app app init-db`, `flask --app app create-admin`. Semua enam game disiapkan; MLBB dan MCGG aktif. Logo tim diunggah ke assets/uploads/team-logos; avatar pemain seragam siluet.
