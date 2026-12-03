"""Fetch Deed's newest signed log heads and add the ones this repository does not have yet.

Never changes a published head: if the server returns different content for a file that is already here, this
fails. Only the ``*latest.json`` pointers are overwritten. Standard library only."""
import json
import os
import sys
import urllib.request
from pathlib import Path

url, token = os.environ.get("DEED_ANCHOR_URL", "").strip(), os.environ.get("DEED_ANCHOR_TOKEN", "").strip()
if not url or not token:
    sys.exit("DEED_ANCHOR_URL (repository variable) and DEED_ANCHOR_TOKEN (repository secret) must be set")
request = urllib.request.Request(url, data=b"", method="POST",
                                 headers={"Authorization": f"Bearer {token}", "User-Agent": "deed-anchor"})
with urllib.request.urlopen(request, timeout=120) as response:
    data = json.load(response)

new, problems = [], []
for name, text in sorted(data.get("files", {}).items()):
    if "/" in name or "\\" in name or not name.endswith(".json"):
        problems.append(f"unexpected file name {name!r}")
        continue
    path = Path(name)
    if name.endswith("latest.json"):  # latest.json, audit-latest.json: pointers, rewritten each time
        path.write_text(text, encoding="utf-8", newline="\n")
    elif not path.exists():
        path.write_text(text, encoding="utf-8", newline="\n")
        new.append(name)
    elif path.read_text(encoding="utf-8") != text:
        problems.append(f"{name} is already published here with different content: the log head was rewritten")
if problems:
    sys.exit("REFUSING TO PUBLISH:\n" + "\n".join(problems))
lines = [m for m in data.get("manifest", []) if m.get("file") in new]
if lines:
    with open("ANCHORS.jsonl", "a", encoding="utf-8", newline="\n") as fh:
        fh.writelines(json.dumps(line, sort_keys=True) + "\n" for line in lines)
print(f"new heads: {', '.join(new) or 'none'}; server signed a new tree head this run: {data.get('published')}")
