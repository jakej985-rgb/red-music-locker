# Docker Setup

This page covers a production container deployment. The short version is in [README section 3](https://github.com/jakej985-rgb/red-music-locker/blob/main/README.md#3-quick-start-with-docker).

## Architecture

```text
Docker Host
├── .env (Configuration, ports, and storage mounts)
├── redmusiclocker.yml (Compose specification)
│
└── Container (unprivileged user ytmsync, UID 1000)
    ├── Web UI (Compiled Flutter Web client served at /)
    ├── REST API (/api/* & /health)
    ├── Sliding Window Rate Limiter
    ├── Playlist Watcher & Reconciliation Engine
    │
    ├── /config (Persistent Volume Mounted Read/Write)
    │   ├── database/  ──► SQLite DB (ytm_sync.db)
    │   ├── users/     ──► Per-user AES-GCM encrypted headers and settings
    │   ├── backups/   ──► Point-in-time database snapshots
    │   └── logs/      ──► Sanitized rotating log files
    │
    ├── /music         ──► Host Music Directory (Read-Only :ro)
    └── /downloads     ──► Host Downloads Directory (Read-Only :ro)
```

## Quick start

### 1. Configure the environment

```bash
cp .env.example .env
```

Set your host storage paths and port:

```env
PORT=6969
CONFIG_PATH=/mnt/config
MUSIC_PATH=/mnt/music
DOWNLOADS_PATH=/mnt/downloads
TZ=America/Denver
LOG_LEVEL=INFO
```

### 2. Start the service

```bash
docker compose -f redmusiclocker.yml --env-file .env up -d
```

### 3. Check the health and the status

```bash
docker compose -f redmusiclocker.yml ps
docker compose -f redmusiclocker.yml logs -f red-music-locker
```

Open the Web UI at `http://<YOUR_SERVER_IP>:6969`.

## Environment variables

Use the `RED_MUSIC_LOCKER_*` names. The old `YTM_SYNC_*` names still work, so an existing deployment keeps its settings. When both are set, the `RED_MUSIC_LOCKER_*` value wins.

| Purpose | Preferred name | Old name (still supported) |
| :--- | :--- | :--- |
| Data directory | `RED_MUSIC_LOCKER_DATA_DIR` | `YTM_SYNC_DATA_DIR` |
| API key | `RED_MUSIC_LOCKER_API_KEY` | `YTM_SYNC_API_KEY` |
| Listen address | `RED_MUSIC_LOCKER_HOST` | `YTM_SYNC_HOST` |
| Listen port | `RED_MUSIC_LOCKER_PORT` | `YTM_SYNC_PORT` |
| API docs | `RED_MUSIC_LOCKER_ENABLE_DOCS` | `YTM_SYNC_ENABLE_DOCS` |
| First admin user | `RED_MUSIC_LOCKER_ADMIN_USER` | `YTM_SYNC_ADMIN_USER` |
| First admin password | `RED_MUSIC_LOCKER_ADMIN_PASSWORD` | `YTM_SYNC_ADMIN_PASSWORD` |
| Rate limiting | `RED_MUSIC_LOCKER_RATE_LIMITING` | `YTM_SYNC_RATE_LIMITING` |
| Automatic replacement | `RED_MUSIC_LOCKER_ALLOW_AUTOMATIC_REPLACEMENT` | `YTM_SYNC_ALLOW_AUTOMATIC_REPLACEMENT` |
| Linker server URL | `RED_MUSIC_LOCKER_URL` | `YTM_SYNC_URL` |

## Persistent storage

All state is in the mounted `/config` directory:

- **Database**: `/config/database/ytm_sync.db` — multi-tenant SQLite database with foreign key cascades.
- **User settings**: `/config/users/<user_id>/auth/headers_auth.json` — per-user AES-GCM encrypted session headers.
- **Snapshots**: `/config/backups/ytm_sync_backup_<TIMESTAMP>.db`
- **Logs**: `/config/logs/ytm_sync.log`

### Backup

```bash
tar -czvf ytm_sync_backup_$(date +%F).tar.gz /mnt/config
```

### Restore

```bash
docker compose -f redmusiclocker.yml down
tar -xzvf ytm_sync_backup_YYYY-MM-DD.tar.gz -C /mnt/config/
docker compose -f redmusiclocker.yml --env-file .env up -d
```

## Security rules

- **Non-root execution**: runs as the unprivileged user `ytmsync` (`UID=1000, GID=1000`).
- **Read-only music mounts**: music directories use the `:ro` flag. The container cannot change or delete your audio files.
- **Dropped capabilities**: drops all Linux capabilities (`cap_drop: [ALL]`) with `no-new-privileges: true`.
- **Credential protection**: per-user YouTube Music session headers are encrypted at rest with AES-GCM.
- **Rate limiting**: a sliding-window rate limiter stops brute-force attempts.
