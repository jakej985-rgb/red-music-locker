# Workflow notes

## How Dependabot pull requests get merged

Two workflows do this work in two steps.

1. **Metadata** (`.github/workflows/dependabot-metadata.yml`) runs on the `pull_request` event. It needs read access only. It runs `dependabot/fetch-metadata@v3`, reads the update type, and saves it as the `dependabot-metadata` artifact.
2. **Auto-merge** (`.github/workflows/dependabot-auto-merge.yml`) runs after the "Build and Package Docker Image" workflow finishes, on the `workflow_run` event. It finds the pull request for the build commit, checks that the author is `dependabot[bot]`, downloads the saved update type, and merges the pull request with a squash merge.

The rules:

- Patch and minor updates merge themselves, but only when the build is green.
- Major updates stay open. A person must review them and merge them by hand.
- A pull request with conflicts stays open. A person must resolve the conflicts.

`main` is protected. The `build` check must pass before a merge, and this rule also applies to admins.

### Why `pull_request_target` is not used

GitHub blocks `pull_request_target` by default in public repositories. A workflow with this trigger fails at startup and runs no jobs. So the metadata workflow runs on `pull_request` with read access only, and the workflow that needs write access runs after the build with `workflow_run`. A pull request cannot change the code of a `workflow_run` workflow, so the write token stays safe.

## How to test the auto-merge

1. Pick an open Dependabot pull request for a patch or a minor update.
2. Update its branch. On the pull request page, click **Update branch**, or run `gh pr update-branch <number>`.
3. Confirm that three runs succeed, in this order: the "Dependabot metadata" run, the "Build and Package Docker Image" run, and the "Dependabot auto-merge" run.
4. Confirm that the pull request changed to merged.

If the "Dependabot auto-merge" run fails, open the run and read the annotation on the "Merge the pull request" step. It gives the reason from `gh pr merge`.

## What to check before you merge a major update

A major update can break the code. So a person must check these points first.

1. Read the release notes of the new version. Look for breaking changes.
2. Search the code for the package name. Note every place that uses it.
3. Check that a test covers each use, or run the code by hand. Some releases fix a serious bug, so read the notes of the first patch after the major version too.
4. Confirm that the `build` check on the pull request passed. This check installs the new version and runs the tests.
5. Confirm that the pull request has no conflicts. If it has conflicts, update the branch and check again.
6. State the result in the pull request, then merge it with a squash merge.
