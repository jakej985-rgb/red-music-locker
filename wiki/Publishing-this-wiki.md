# Publishing this wiki

The wiki is a second Git repository: `red-music-locker.wiki.git`. The pages come from the `wiki/` folder in the main repo.

## First time only

GitHub makes the wiki repository only after the first page exists. Open the **Wiki** tab, click **Create the first page**, and save it.

## Push the pages

```bash
export GH_TOKEN=...   # a token with repo scope
./scripts/publish_wiki.sh
```

The script clones the wiki, copies `wiki/*.md`, commits and pushes. A file name becomes a page title: `Getting-Started.md` becomes "Getting Started".
