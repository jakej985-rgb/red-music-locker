# Getting Started

You need Docker, a music folder, and a YouTube Music account.

## 1. Set up the environment file

```bash
cp .env.example .env
```

Then open `.env` and set these values:

- `PORT` — the HTTP port on the host. The default is `6969`.
- The host music folders. Mount them read-only. The app never writes to your music.
- `ALLOWED_ORIGINS` — only needed when a browser extension talks to the app from a different domain.

## 2. Start it

```bash
docker compose up -d
```

Open `http://localhost:6969` in a browser. Log in with the bootstrapped administrator account, or create a user in the Admin Panel.

## 3. Connect YouTube Music

Open the settings page and connect your account. The companion browser extension does this in one click. The app stores the session headers encrypted, per user.

## 4. Scan and sync

Point the scanner at your music folder. The app fingerprints each file, compares it with your locker, and queues the missing tracks. Uploads run one by one and resume after a restart.

For ports, volumes, reverse proxy and Traefik, see [README section 3 and 8](https://github.com/jakej985-rgb/red-music-locker/blob/main/README.md#3-quick-start-with-docker).
