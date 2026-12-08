# Checklist and order of operations

Run the phases in this order. Each phase ends with a scan. A phase with hits left is not finished, unless the hit is on the keep list.

## Phase 0: preconditions

- The working tree is clean, or the user accepts a dirty tree in writing. Commit or stash first.
- Tests and the build pass before the rename. A failing baseline makes every later failure ambiguous.
- The new name is chosen, spelled, and checked: no clash with an existing npm, PyPI, crates or Go module name the project uses, and no clash with a repo the user owns.
- The user has said whether old-name aliases are required (see `migration-note.md`).

## Phase 1: dry run (no writes)

1. Run the scanner with both names:
   `python scripts/scan_leftovers.py <repo> --old "<old>" --new "<new>" --allow CHANGELOG.md`
   Add `--allow` for files that will keep the old name on purpose (the migration note, the changelog entry).
2. Save the output to the scratchpad, not the repo.
3. Write the plan table: one row per hit group, with surface, count, action and owner. Example:

| Surface | Hits | Action | Owner |
|---|---|---|---|
| package.json name, bin | 3 | edit | agent |
| src/old_name/ (directory) | 1 dir | git mv | agent |
| Dockerfile image tag | 2 | edit | agent |
| GitHub repo | 1 | gh repo rename | agent, after push |
| Paper file title | 1 | rename_resource | agent |
| Domain old.example.com | 0 in repo | list only | user |
| CHANGELOG.md | 1 | keep, allowed | agent |

4. Show the plan to the user and wait for a go. A rename touches every file, so the user confirms the new name and the aliases decision before any write.

## Phase 2: move files and directories

1. `git mv` every directory and file whose name carries the old name. Do this before text edits so the paths in the edits are final.
2. Commit this step alone if the user wants reviewable history.

## Phase 3: identifiers and code

1. Rewrite identifiers by form, longest forms first (`UPPER_SNAKE`, then Pascal, then camel, then kebab and snake, then flat and spaced). Longest first stops a short form from eating part of a longer one.
2. Rewrite imports and module paths with the full path, not the bare word.
3. Regenerate lock files with the package manager.
4. Run the build and the tests. Fix only what the rename broke.

## Phase 4: manifests, env vars, CLI, docs

1. Manifests: names, bin entries, repository URLs.
2. Env vars: rename the prefix. Add the alias code if the user chose aliases.
3. CLI help text and shell completions.
4. README, docs, templates. Keep the changelog and migration note as they are.
5. Images and diagrams: list the ones that show the old name. Re-export if you can, otherwise list them as open.

## Phase 5: hosted names

1. Paper file: `list_resources` to find the file, `rename_resource` to rename, `list_resources` again to confirm the title.
2. GitHub repository: push the code first, then rename.

```sh
gh repo rename <new-name> --repo <owner>/<old-name> --yes
git remote set-url origin https://github.com/<owner>/<new-name>.git
```

GitHub redirects the old URL for clones and web visits. It does not redirect package names, Docker tags or links in other people's posts. Say so in the migration note.

3. Registry names: publish the new package only after the rename is verified. Leave the old package in place with a deprecation message that names the new one.

## Phase 6: verify

1. Re-run the scanner with the same flags: `python scripts/scan_leftovers.py <repo> --old "<old>" --new "<new>" --allow CHANGELOG.md`.
2. Expected result: zero counted hits. Allowed hits are fine. Binary files listed by hand are fine.
3. Run the build, the tests and the CLI once: `<new-cli> --help`.
4. Check the Paper title and the repo page in a browser or with `gh repo view <owner>/<new-name>`.

## Final checklist (copy into the report)

- [ ] Plan approved by the user
- [ ] Directories moved with git mv
- [ ] Identifiers and imports rewritten
- [ ] Manifests: name, bin, repository URL
- [ ] Env var prefix, with alias decision applied
- [ ] CLI name in help text and completions
- [ ] README, docs, templates
- [ ] CI workflow names and image tags
- [ ] Images and diagrams listed or re-exported
- [ ] Paper file title renamed and confirmed
- [ ] GitHub repo renamed and remote URL updated
- [ ] Registry names published or reserved
- [ ] Scanner: zero counted hits, allowed hits listed
- [ ] Build, tests and CLI run after the rename
- [ ] Migration note written
- [ ] Owner actions listed (domains, social handles, external links)

## Commit messages

One commit per phase keeps the diff reviewable. Use plain messages such as `Rename package to <new>` and `Rename env prefix to <NEW>_`.
