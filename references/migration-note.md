# Migration note

Write a migration note when the rename changes anything a user, a contributor or a deployment already depends on. Put it in `MIGRATION.md` at the repo root when there are users to move. Put a short section at the top of `CHANGELOG.md` when the project is pre-release and has no users yet.

## Decide the aliases first

| Surface | Default | Alias option |
|---|---|---|
| Package name | Publish the new name. Deprecate the old name with a message that points to the new one. | Keep a thin wrapper package under the old name that re-exports the new one. |
| CLI binary | Ship the new binary. | Ship both binaries for one major version. The old one prints a notice on stderr and runs the new one. |
| Env vars | Read the new prefix only. | Read the new prefix first, fall back to the old one, print one warning per process when the old one is used. Remove the fallback in the next major version. |
| Config file | Read the new name only. | Read both, prefer the new name, warn on the old. |
| Repo URL | GitHub redirects the old URL. | None needed. Update the remote in local clones. |
| Docker image | Push the new tag. | Keep pushing the old tag for one release with a deprecation label. |
| Paper or docs title | Rename. | None. |

Write the choice in the migration note. "No aliases" is a valid choice when the user says so. It must still be written down.

## Template: MIGRATION.md

```markdown
# Migration from <old> to <new>

<new> was called <old> until <YYYY-MM-DD>. This page lists what changed and what to update.

## What changed

| Before | After |
|---|---|
| package `<old>` on npm | package `<new>` on npm |
| command `<old>` | command `<new>` |
| env var `<OLD>_PORT` | env var `<NEW>_PORT` |
| repo `github.com/<owner>/<old>` | repo `github.com/<owner>/<new>` (old URL redirects) |

## What you need to do

1. Replace the package name in your manifest: `npm uninstall <old> && npm install <new>`.
2. Rename env vars in your deployment config. <If aliases: "The old names still work for one release and print a warning.">
3. Update the remote in an existing clone: `git remote set-url origin https://github.com/<owner>/<new>.git`.
4. Update any Docker image tag, CI step or script that names the old binary or image.

## What did not change

- The public API. Function names inside the package follow the new name, but the behaviour is the same.
- The data format on disk, unless the release notes say otherwise.

## Known gaps

- Links in posts or external pages still point at the old name. GitHub redirects the repo URL; package and image names do not redirect.
- <Anything the scanner listed as allowed or unresolved.>
```

Keep the table short. Remove any row that does not apply. Do not add a row for a surface the project does not have.

## Template: CHANGELOG entry

```markdown
## <version> (<YYYY-MM-DD>)

### Changed
- Renamed the project from <old> to <new>. The package is now `<new>` and the command is `<new>`.
- Env vars moved from `<OLD>_` to `<NEW>_`. <Aliases sentence, or: "No aliases are kept.">

See MIGRATION.md for the steps.
```

## Good and bad notes

Good:
> The env var prefix changed from OLD_ to NEW_. Set NEW_PORT in your deployment. OLD_PORT still works in this release and prints one warning at start-up. It is removed in 2.0.

Bad:
> We have made some exciting changes to improve the developer experience. Please update your configuration accordingly.

The bad note names no variable, no version and no action. Remove the adjectives and write the name pair, the date and the step.

## Checks for the note

- Every old name that a user can type appears once in the note, with its new form.
- The note names the release where aliases stop, if aliases exist.
- The note is linked from the README, near the install section, for one release.
- The scanner allows `MIGRATION.md` and the changelog entry with `--allow`. No other file keeps the old name by accident.
