# Publishing this wiki

The wiki is a second Git repository: `red-music-locker.wiki.git`. The pages come from the `wiki/` folder in the main repo.

## Automatic publish

`.github/workflows/wiki-sync.yml` copies `wiki/*.md` to the wiki when they change on `main`. The workflow uses the built-in `GITHUB_TOKEN`, so it needs no secret.

To change a page, edit the file in `wiki/`, then merge the change to `main`. The workflow publishes it.

## Manual publish

`scripts/publish_wiki.sh` does the same job by hand. It needs a token with `repo` scope in `GH_TOKEN`.

```bash
export GH_TOKEN=...
./scripts/publish_wiki.sh
```

A file name becomes a page title: `Getting-Started.md` becomes "Getting Started".
