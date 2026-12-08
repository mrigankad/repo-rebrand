---
name: repo-rebrand
description: |
  Renames a project everywhere it lives: code identifiers, package names, env var prefixes, docs, CLI names, the Paper file title and the GitHub repository.
  Dry-runs first, moves files with git, verifies with a scanner that checks every case form, and writes a checklist and a migration note.
  Use when a project gets a new name, a product is renamed, or someone asks to rebrand a repo or find leftover old names.
  Trigger phrases: "rename the project to", "rebrand this repo", "new project name", "find leftover old name", "gh repo rename".
metadata:
  version: "1.0.0"
---

# Repo rebrand

## Why it exists
A rename is easy to start and hard to finish. The code compiles, the tests pass, and the old name is still in a Dockerfile tag, a CI workflow, an env var in a deploy file, a screenshot and a Paper title. Users then install the old package, or set the old env var, and nothing tells them it changed.

This skill makes the rename complete. It starts with a dry run that lists every hit in every case form. It applies the changes in a fixed order. It ends with a scan that must come back clean, a checklist of what moved, and a migration note for people who already use the old name.

## Working rules
- Dry run first. Nothing is written until the plan table has been shown to the user and approved.
- Derive every form (UPPER_SNAKE, snake, kebab, camel, Pascal, flat, spaced) from the new name with one function. Do not type forms by hand.
- Move files with `git mv` so history follows. Do the moves before the text edits.
- Edit by form, longest first, so a short form does not eat part of a longer one.
- Rewrite imports and module paths with the full path, never a bare word.
- Regenerate lock files with the package manager. Do not hand-edit them.
- The old name stays only in the allowed files (migration note, changelog) and in places the user has named as kept.
- Check the registry name is free before any publish. Never publish over someone else's package.
- Rename the GitHub repo last, after the code is pushed, and update the local remote.
- Never change domains, social handles or external links from the repo. List them as owner actions.
- Do not rename the copyright holder in a LICENSE. Only the project name changes.

## How to work
1. Preconditions. Check the tree is clean (`git status --porcelain` is empty), tests and build pass on the current name, and the new name is chosen and spelled. Ask about aliases (old package, old env var prefix, old binary) and write the answer down.
2. Dry run. Run `python scripts/scan_leftovers.py <repo> --old "<old name>" --new "<new name>"`. The output lists each hit with its file, line, form and replacement. Save the output to the scratchpad, not the repo.
3. Plan. Group the hits into surfaces (manifests, code, env vars, CLI, docs, CI, Paper, GitHub) using `references/surfaces.md`. Write the plan table: surface, hits, action, owner. Note every surface the scanner cannot judge (images, runtime strings, third-party names).
4. Approval. Show the plan and the new-name forms. Wait for a go and for the alias decision. Do not start a write before both.
5. Apply in phase order from `references/checklist-and-order.md`: moves, identifiers, manifests, env vars, CLI, docs, then hosted names (Paper, GitHub). Run the build and tests after the code phase.
6. Migration note. Write `MIGRATION.md` (users exist) or a changelog entry (pre-release) from `references/migration-note.md`. Link it from the README install section.
7. Check and fix. Re-run the scanner with the same flags and `--allow MIGRATION.md --allow CHANGELOG.md`. Fix every counted hit. Re-run until the score is 100 or every remaining hit is on the keep list. Then run the CLI help and the tests once more.
8. Return the checklist, the migration note path, the scanner result and the owner actions (see "What to return").

## Output spec
- The dry-run plan table, then the applied checklist with each box ticked or left open, with the reason.
- `MIGRATION.md` at the repo root, or the changelog entry.
- The scanner output with `Score: 100/100` or the open hits listed by file and line.
- The GitHub rename command and the remote update, as run, with the new URL.

## Rules

### Dry run and plan
#### 1. Scan before writing
Before: a search and replace across the repo, then a look at what changed.
After: the scanner lists 22 hits in 5 files, grouped as manifests (3), code (9), env (3), docs (5), CI (2). The user approves the plan. Then the edits start.

#### 2. Derive every form from one function
Before: `FASTSOCK_PORT`, `fast_sock_port` and `fastSocketPort` typed by hand, one of them wrong.
After: the scanner's word split gives `samvad` once, and each form is built from it: `SAMVAD_PORT`, `samvad_port`, `samvadPort`.

#### 3. Pick the new name's words once
Before: `Samvad Chat` in the README, `samvad-chat` in npm, `SamvadChat` in code.
After: the name is `Samvad Chat` (words: samvad, chat). Every form comes from those two words. Check the form that will be the npm name is free.

### Code and files
#### 4. Move directories before editing text
Before: edit imports that point at `src/old_name/`, then move the folder, then fix the paths that broke.
After: `git mv src/old_name src/new_name`, then edit the imports once, pointing at the new path.

#### 5. Longest forms first
Before: replace `fast` everywhere, which turns `FAST_SOCK` into `NEW_SOCK`.
After: replace `FAST_SOCK` (UPPER_SNAKE), then `FastSock` (Pascal), then `fastSock` (camel), then `fast-sock` and `fast_sock`, then the flat and spaced forms.

#### 6. Full module paths, not bare words
Before: `s/OldName/NewName/` on `"github.com/org/oldname/pkg"`, which also changes unrelated text.
After: `s#github.com/org/oldname#github.com/org/newname#g` on the module path, then `go mod tidy`.

#### 7. Lock files come from the tool
Before: editing `package-lock.json` by hand to change the package name.
After: change `package.json`, then run `npm install --package-lock-only`. The lock file is regenerated and reviewed as a diff.

### Config, CLI and docs
#### 8. Env vars change prefix in every file that reads them
Before: the code reads `NEW_PORT` but `.env.example` and the Helm values still say `OLD_PORT`.
After: `.env.example`, docker-compose, Helm values, systemd units and CI secret names all use `NEW_PORT`. The scanner shows zero `OLD_` hits.

#### 9. Keep aliases only when the user chooses them
Before: a silent fallback to the old env var, with no note in the docs.
After: the code reads `NEW_PORT`, falls back to `OLD_PORT` with one warning per process, and the migration note says the fallback ends in the next major version.

#### 10. The CLI name changes in help text too
Before: the binary is `new-cli` but `--help` prints `Usage: old-cli serve`.
After: help text, usage strings, error messages and shell completions all say `new-cli`. Run `new-cli --help` once to confirm.

#### 11. README and docs get the same pass as code
Before: the code says `Samvad`, the README title still says `FastSock`, and the install line still runs the old package.
After: the README title, install command, example output and badge URLs use the new names. The scanner covers `docs/` and the templates too.

### Hosted names
#### 12. Paper title follows the project
Before: the Paper file is still called `FastSock brief`.
After: `list_resources` finds the file, `rename_resource` renames it to `Samvad brief`, and `list_resources` confirms the title.

#### 13. GitHub rename comes last, with the remote fixed
Before: rename the repo first, then push, and the local clone still points at the old URL.
After: push the code, run `gh repo rename <new> --repo <owner>/<old> --yes`, then `git remote set-url origin https://github.com/<owner>/<new>.git`, then `git fetch` to confirm.

#### 14. Check the registry name before publishing
Before: publish `samvad` to npm and find out it belongs to someone else.
After: `npm view samvad name` returns an error (free), the publish goes ahead, and the old package gets a deprecation message that names the new one.

### Verification and notes
#### 15. Scan with the same flags as the dry run
Before: a quick grep for the old name in `src/` only, then "looks clean".
After: `python scripts/scan_leftovers.py <repo> --old "<old>" --new "<new>" --allow MIGRATION.md --allow CHANGELOG.md` covers the whole tree, and the score is 100 or every hit is on the keep list.

#### 16. Keep list is explicit
Before: an old name left in a third-party library's docs, silently ignored.
After: the checklist names it under "intentionally kept" with the file and the reason.

#### 17. Migration note names pairs, not feelings
Before: "We have made exciting changes. Please update your configuration."
After: "The env var prefix changed from OLD_ to NEW_. Set NEW_PORT. OLD_PORT still works in this release and is removed in 2.0."

#### 18. Images are listed, not guessed
Before: a logo still shows the old name, and nobody notices because the scanner skips binaries.
After: the checklist lists each image that shows the old name, with a re-export owner, and the scanner note says binaries are not scanned.

## Worked example
Old name `FastSock`, new name `Samvad`, a repo of a few hundred text files.

Dry run:

`python scripts/scan_leftovers.py ./repo --old "FastSock" --new "Samvad" --allow CHANGELOG.md`

The output starts with the forms it searches, each with its replacement:

```
Forms searched:
  UPPER_SNAKE FAST_SOCK -> SAMVAD
  snake       fast_sock -> samvad
  kebab       fast-sock -> samvad
  camel       fastSock -> samvad
  Pascal      FastSock -> Samvad
  UPPER_FLAT  FASTSOCK -> SAMVAD
  flat        fastsock -> samvad
  spaced      fast sock -> samvad
```

A hit line then gives file, line, form and the replacement, followed by the source line so the reviewer can judge it:

```
src/index.js:2: [camel] 'fastSock' -> samvad
```

The plan table groups the hits. For this example: identifiers (camel and Pascal) 14 hits, edit in phase 3; env prefix (UPPER_SNAKE) 3 hits, edit in phase 4; the changelog hit is allowed. The user approves the table, the moves happen first, and the scanner runs again at the end with the same flags.

## Gotchas
- A one-word name makes the camel form lower case (`samvad`). Read each replacement in the dry run; the scanner shows what each form becomes.
- A short old name, such as a two-letter word, matches inside many unrelated words. Run the dry run, then ask the user which hit groups to change.
- The flat and spaced forms match inside longer words (`fastsocket`). Read those hits before editing.
- The scanner skips folders named `.git` and `node_modules`, and binary files. Anything else you skip with `--skip-dir` belongs in the plan.
- Images and screenshots that show the old name are not scanned. List them by hand.

## When not to act
- The working tree has uncommitted work the user has not approved. Stop and ask for a commit or a stash.
- The new name clashes with a registry or repo the user does not own. Stop and report the clash.
- The user asks to rename a repo someone else maintains, or a package that others depend on, without a migration plan. Draft the plan and wait.
- The user wants to change domains, social handles or external links from the repo. Those are owner actions; list them and do not change them.
- The old word is a common English word with many unrelated uses. Run the dry run and let the user pick the hits to change, rather than rewriting everything.

## What to return
- The approved plan table and what was applied, as the checklist from `references/checklist-and-order.md` with boxes ticked or left open.
- The path of `MIGRATION.md` or the changelog entry.
- The scanner's final score and any hits on the keep list.
- The GitHub rename and remote URL, if the repo was renamed.
- Owner actions: domains, social handles, external links, images to re-export, registry names to reserve.
