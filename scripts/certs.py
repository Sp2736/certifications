#!/usr/bin/env python3
"""readme: sync README.md with tracked PDFs.  message FILE: append verify links to a commit message."""
import os, re, subprocess, sys
from urllib.parse import quote, unquote
from pypdf import PdfReader

def git(*args):
    out = subprocess.run(["git", *args], capture_output=True, check=True).stdout
    return [p for p in out.decode("utf-8").split("\0") if p]

def verify_url(path):
    try:
        text = ""
        for page in PdfReader(path).pages:
            text += page.extract_text() or ""
            for a in page.get("/Annots") or []:
                text += " " + str(a.get_object().get("/A", {}).get("/URI", "")) + " "
    except Exception as e:
        print(f"certs: could not read {path}: {e}", file=sys.stderr)
        return None
    m = re.search(r"coursera\.org/(?:account/accomplishments/)?"
                  r"(verify/(?:specialization/|professional-cert/)?[A-Z0-9]{12})",
                  re.sub(r"\s+", "", text))
    return f"https://coursera.org/{m.group(1)}" if m else None

def title(path):
    name = os.path.splitext(os.path.basename(path))[0]
    name = re.sub(r"^\d+[-_ ]+", "", name)
    return re.sub(r"[-_]+", " ", name).strip().capitalize().replace("|", "/")

def cell(url):
    return f"[Coursera]({url})" if url else "—"

def update_readme():
    pdfs = [p for p in git("ls-files", "-z", "--", "*.pdf", "*.PDF") if os.path.isfile(p)]
    with open("README.md", encoding="utf-8") as f:
        lines = f.read().rstrip("\n").split("\n")
    row = re.compile(r"^\|.*\[PDF\]\((.+?)\) \|")
    listed, out = set(), []
    for line in lines:
        m = row.match(line)
        if m:
            path = unquote(m.group(1))
            if path not in pdfs:
                continue                      # PDF was deleted or moved
            listed.add(path)
            if line.endswith("| — |"):        # fill blanks, keep manual edits
                line = line[:-len("— |")] + cell(verify_url(path)) + " |"
        out.append(line)
    for path in sorted(set(pdfs) - listed):
        folder = os.path.dirname(path) or "."
        new = f"| {title(path)} | — | [PDF]({quote(path)}) | {cell(verify_url(path))} |"
        marker = f"[`{folder}/`]({quote(folder)}/)"
        if marker in out:
            i = out.index(marker) + 1
            while i < len(out) and not out[i].startswith("|"):
                i += 1
            while i < len(out) and out[i].startswith("|"):
                i += 1
            out.insert(i, new)
        else:
            out += ["", f"### {title(folder)}", "", marker, "",
                    "| Certificate | Date | File | Verify |", "|---|---|---|---|", new]
        print(f"certs: added {path}")
    with open("README.md", "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out) + "\n")

def add_to_message(msg_file):
    added = git("diff", "--cached", "--name-only", "-z", "--diff-filter=A", "--", "*.pdf", "*.PDF")
    if not added:
        return
    block = ["Certificates added:"]
    for path in added:
        url = verify_url(path)
        block.append(f"- {path}")
        block.append(f"  Code: {url.rsplit('/', 1)[1]}\n  URL: {url}" if url else "  URL: not found in PDF")
    with open(msg_file, encoding="utf-8") as f:
        msg = f.read()
    if block[0] in msg:
        return
    cut = re.search(r"^#", msg, re.M)         # stay above git's comment lines
    i = cut.start() if cut else len(msg)
    with open(msg_file, "w", encoding="utf-8", newline="\n") as f:
        f.write(msg[:i].rstrip() + "\n\n" + "\n".join(block) + "\n\n" + msg[i:])

if __name__ == "__main__":
    os.chdir(subprocess.check_output(["git", "rev-parse", "--show-toplevel"], text=True).strip())
    if sys.argv[1:2] == ["message"]:
        add_to_message(os.path.abspath(sys.argv[2]))
    else:
        update_readme()
