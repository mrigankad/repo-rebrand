# Surfaces: where the old name lives

Use this as the inventory checklist. Each surface lists the form it usually takes, the file that holds it, and the command or edit that moves it. Tick a surface only after the scan shows no hit there.

## Name forms by use

| Use | Form | Example from `Samvad` |
|---|---|---|
| npm, PyPI, Docker, URLs, repo names, CLI binary | kebab or flat | `samvad`, `samvad-server` |
| Python module, file names | snake | `samvad_core` |
| JS and TS identifiers, variables | camel | `samvadClient` |
| Classes, types, Go exported names, titles | Pascal | `SamvadServer` |
| Environment variables, constants | UPPER_SNAKE | `SAMVAD_PORT` |
| Go module path, Docker image, Java package | flat | `github.com/org/samvad` |
| Prose, Paper title, docs headings | spaced or Title Case | `Samvad` |

Choose the new name's words once, then derive every form from them with the same function the scanner uses. Do not hand-type forms; typos in one form become a leftover.

## Surfaces

### 1. Package manifests
- `package.json`: `name`, `bin` keys, `repository.url`, `homepage`, `bugs.url`, `keywords`, script names that call the old binary.
- `pyproject.toml`: `[project] name`, `[project.scripts]` keys and targets, `[tool.*]` package names, `packages` or `include` paths.
- `setup.cfg` or `setup.py`: `name`, `entry_points`.
- `go.mod`: `module` line. Then rewrite every import path: `grep -rl 'github.com/org/old' . | xargs sed -i 's#github.com/org/old#github.com/org/new#g'` (check the sed works on your platform first).
- `Cargo.toml`: `[package] name`, `[[bin]]` names. Crate imports use snake case.
- Lock files (`package-lock.json`, `poetry.lock`, `go.sum`): regenerate with the tool. Do not hand-edit.

### 2. Code identifiers and module paths
- Directory names that carry the name: `git mv src/old_name src/new_name` (use `git mv` so history follows).
- Class, type and function names: Pascal and camel forms.
- Python imports, JS requires, Go imports: rewrite with the module path, not a bare word.
- Test names and fixtures that embed the name.

### 3. Environment variables and config keys
- Prefix: `OLD_` becomes `NEW_`. Include `.env.example`, docker-compose files, CI secrets names, systemd unit files, Helm values.
- Config file names: `.oldrc`, `old.config.js`, `~/.config/old/`.
- Decide on aliases. See `migration-note.md` for the deprecation rule.

### 4. CLI and binaries
- Command name in help text, usage strings, error messages, shell completions, man pages.
- Scripts in `bin/` and `package.json` `bin` entries.
- Shebang or wrapper scripts that call the old binary name.

### 5. Documentation
- `README.md`: title, install command, example output, badges (the badge URLs carry the repo name).
- `docs/`, `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, issue templates, PR templates.
- Architecture diagrams: the source file is the surface, not the exported image. Re-export the image if the text is baked in.
- Screenshots and GIFs that show the old name in the UI: flag them. Re-record or accept the leftover and note it.

### 6. CI, containers and infrastructure
- `.github/workflows/*.yml`: names, artifact names, image tags, release names.
- `Dockerfile`, image names in compose files and deploy scripts.
- Kubernetes manifests and Helm charts: labels, namespaces, service names.

### 7. Hosted names and links
- GitHub repository: rename with `gh repo rename` (see `checklist-and-order.md`).
- Package registry names: check availability before the rename (`npm view <name> name` returns an error when the name is free; `pip index versions <name>` for PyPI).
- Paper file title: use `list_resources` to find the file, then `rename_resource`. Check the title in the file list afterward.
- Domains, documentation sites, social handles: list them in the checklist as "owner action", do not change them from the repo.

### 8. Metadata and legal
- `LICENSE` copyright line: usually names the owner, not the project. Leave it unless the user says otherwise.
- Copyright headers in source files: replace only if the header names the project.
- `CITATION.cff`, `codemeta.json`: title, repository URL, package name.

## Surfaces the scanner cannot judge

- Binary assets with the name in the image (logos, banners, social cards). Report them; the scanner skips binary files by design.
- Strings built at runtime from parts (for example `"sam" + "vad"`). Search for the parts too.
- Third-party references that happen to share the old word (a library named like the old project). Keep these and list them under "intentionally kept".
