# Contributing

## Adding a surface
1. Open an issue that names the file type where the old name hid (for example, a deploy manifest format the skill does not cover).
2. Add a numbered entry to `references/surfaces.md` with the form it takes and the edit or command that moves it.
3. Add the same surface to the phase list in `references/checklist-and-order.md`.

## Changing the scanner
`scripts/scan_leftovers.py` builds the forms from `split_words`, `forms` and `unique_forms`. Keep those three functions as the only place forms are built, so every doc and example stays in step with the scanner.

## Testing the scanner
```sh
python -I scripts/scan_leftovers.py scripts/examples/sample-repo --old "FastSock" --new "Samvad" --allow CHANGELOG.md
```
The sample repo is seeded with every case form. The run should list hits in each form, and the changelog hit should appear under allowed hits, not in the score.

## Style
Follow the skill's own rules in anything you write here: no dash punctuation, plain words, and example names must be invented.
