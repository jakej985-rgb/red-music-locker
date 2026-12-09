# Backup and Restore

All state is in the `/config` folder. Your music folders need no backup: the app never changes them.

## What `/config` holds

- The SQLite database with users, tracks and jobs.
- Each user's encrypted YouTube Music session.
- Database snapshots.
- Logs.

## Make a backup

1. Stop the container, so the database file is not in use.
2. Copy the whole `/config` folder to a safe place.

```bash
docker compose stop
cp -a /path/to/config /path/to/backup/config-$(date +%F)
docker compose start
```

## Restore

1. Stop the container.
2. Replace `/config` with the copy.
3. Start the container.

The app uses the same encryption key from the same folder, so the saved sessions keep working after a restore.

More detail: [README section 9](https://github.com/jakej985-rgb/red-music-locker/blob/main/README.md#9-backup--disaster-recovery).
