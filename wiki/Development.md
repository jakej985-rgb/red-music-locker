# Development

The project has a Python backend (`backend/`) and a Flutter app (`app/`).

## Backend tests

```bash
pip install -r backend/requirements.txt
pytest backend/tests -v
```

## Flutter checks

```bash
cd app
flutter analyze
flutter test
```

## Build the app for the web UI

The backend serves the built Flutter web files. See `run_app.sh` and `Dockerfile` for the exact steps.

## Style

The backend uses `ruff`. The config is in `ruff.toml`.

```bash
ruff check backend
```

## Pull requests

`main` is protected. The `build` check must pass before a merge. The check runs the Flutter analyze and tests, the backend tests, and a Docker build.

Full detail: [README section 10](https://github.com/jakej985-rgb/red-music-locker/blob/main/README.md#10-development--running-tests).
