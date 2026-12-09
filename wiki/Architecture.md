# Architecture

```text
Browser or extension
        |  HTTPS + Bearer token
        v
Reverse proxy (optional: Traefik, Nginx, Cloudflare)
        |
        v
Container (user 1000, read-only app)
  REST API and Flutter web UI, port 8080
  Auth, rate limiting, playlist watcher
        |
        +-- /config   writable: SQLite database, per-user encrypted auth, logs
        +-- /music    read-only host mount
        +-- /downloads read-only host mount
```

## Main rules

- **One user sees only their own data.** The server takes the user id from the login token, never from the request body.
- **Music folders are read-only.** The app cannot change or delete your files.
- **Credentials are encrypted per user** with AES-GCM and saved under `/config/users/<user_id>/`.
- **Uploads run in order, with retries.** A stopped upload resumes after a restart.

## Where data lives

| Path | Content |
| :--- | :--- |
| `/config/database/ytm_sync.db` | SQLite database, split by user |
| `/config/users/<user_id>/` | Encrypted auth and settings for one user |
| `/config/backups/` | Database snapshots |
| `/config/logs/ytm_sync.log` | Log file with masked values |

Full detail: [README section 2](https://github.com/jakej985-rgb/red-music-locker/blob/main/README.md#2-architecture--multi-user-security).
