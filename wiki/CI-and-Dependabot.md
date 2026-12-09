# CI and Dependabot

Dependabot opens pull requests for new package versions. Two workflows merge the safe ones.

## Step 1: read the update type

`dependabot-metadata.yml` runs on the `pull_request` event. It needs read access only. It runs `dependabot/fetch-metadata@v3` and saves the update type as an artifact.

## Step 2: merge after the build

`dependabot-auto-merge.yml` runs on `workflow_run`, after "Build and Package Docker Image" finishes with success. It finds the pull request for the build commit, checks that the author is `dependabot[bot]`, reads the saved update type, and squash-merges.

## The rules

- Patch and minor updates merge themselves, but only after a green build.
- Major updates stay open. A person checks them and merges by hand.
- A pull request with conflicts stays open. A person resolves the conflicts.

## Why not `pull_request_target`

GitHub blocks `pull_request_target` by default in public repositories. Such a workflow fails at startup. So the write step runs with `workflow_run` instead. A pull request cannot change that workflow, so the token stays safe.

## Test the auto-merge

Update a Dependabot pull request branch, then confirm three runs succeed: metadata, build, auto-merge. Then confirm the pull request merged.

## Before you merge a major update

1. Read the release notes for breaking changes.
2. Search the code for the package name and note each use.
3. Check that tests cover each use.
4. Confirm the `build` check passed and there are no conflicts.
5. Write the result in the pull request, then squash-merge.

The full text is in [WORKFLOW_NOTES.md](https://github.com/jakej985-rgb/red-music-locker/blob/main/WORKFLOW_NOTES.md).
