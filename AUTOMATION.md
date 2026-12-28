# Certificate automation

On every commit, two git hooks run `scripts/certs.py`:

1. **README update:** new PDFs get a table row in their folder's section, with the Coursera verification link read from the PDF. Deleted PDFs lose their row.
2. **Commit message:** each newly added PDF is listed with its code and URL.

A Markdown file can't run code, so this file is the manual and the script does the work.

## Setup (once per clone)

Needs Git and Python 3. In the repo folder:

```bash
pip install pypdf
git config core.hooksPath .githooks
git update-index --add --chmod=+x .githooks/pre-commit .githooks/prepare-commit-msg
```

## Adding a certificate

1. Put the PDF in the matching folder. Use a lowercase hyphenated name, such as `aws-cloud-practitioner.pdf`.
2. Run:

```bash
git add .
git commit -m "Add AWS certificate"
git push
```

The date shows as `—` and the title comes from the file name. To change them, edit the row in `README.md` and commit again. Your edits are kept.

## Getting codes back

```bash
git log --grep="Certificates added"   # commits that added certificates
git log --grep="PART-OF-CODE"         # find one code
```

## Limits

- Automatic links work for Coursera only. For NPTEL, Forage, Udemy and others, replace the `—` in the README by hand.
- A scanned or image-only certificate has no readable text, so no link is found.
- Files uploaded through the GitHub website skip the hooks. Commit from your computer.
- Renaming or moving a PDF creates a fresh row, so re-enter its title and date.
- A new folder gets a new section at the bottom of the README. The directory tree and "Start here" table are edited by hand.
- To run the update without committing: `python scripts/certs.py`
