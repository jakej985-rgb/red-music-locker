# Publishing this wiki

The wiki is a second Git repository: `https://github.com/jakej985-rgb/red-music-locker.wiki.git`.

The pages in this wiki come from the `wiki/` folder in the main repo. Edit a file there, then push it to the wiki repo.

## First time only

GitHub creates the wiki repository only after the first page exists.

1. Open the **Wiki** tab of the repo.
2. Click **Create the first page**.
3. Save the page. The wiki repository now exists.

## Push the pages

You need a token with `repo` scope. Set it in your shell; never write it in a file.

```bash
export GH_TOKEN=...
./scripts/publish_wiki.sh
```

The script clones the wiki, copies `wiki/*.md` into it, commits and pushes.

Page names come from file names. `Getting-Started.md` becomes the page "Getting Started".
