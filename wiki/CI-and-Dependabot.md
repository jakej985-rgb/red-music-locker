# CI and Dependabot

The `build` check runs on every pull request. Dependabot updates go through two workflows: one reads the update type, and one merges after the build.

The full text is in [WORKFLOW_NOTES.md](https://github.com/jakej985-rgb/red-music-locker/blob/main/WORKFLOW_NOTES.md). It covers:

- How a Dependabot pull request gets merged.
- Why `pull_request_target` is not used.
- How to test the auto-merge.
- What to check before you merge a major update.

The workflow files are in [`.github/workflows`](https://github.com/jakej985-rgb/red-music-locker/tree/main/.github/workflows).
