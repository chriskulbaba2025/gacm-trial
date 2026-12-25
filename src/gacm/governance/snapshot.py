"""Prepare the next protected snapshot without modifying the installation."""
import hashlib
import re
import subprocess
from pathlib import Path

REPOSITORY = "chriskulbaba2025/gacm-trial"
SOURCES = ("CURRENT_STATE.md", "docs/GACM_MVP_AUTHORITY_MANIFEST_V1.md",
           "docs/GACM_CROSS_PROJECT_CURRENTNESS_RECONCILIATION_2026-10-31.md",
           "docs/GACM_EXECUTABLE_LAUNCH_ADMISSION_V1.md", "CHARTER.md", "README.md")
SECTION = re.compile(r"^## ([^\r\n]+\.md)\r?\nGit blob: ([a-f0-9]{40})\r?\nSource: ([^\r\n]+)\r?\n\r?\n", re.M)


def prepare(repo: Path, installed: bytes, pointer: dict, approved: str):
    """Both commits must already be available. The installer must recheck main under lock."""
    def git(*args):
        return subprocess.check_output(["git", "--no-replace-objects", "-C", str(repo), *args])
    old = pointer["governanceCommit"]
    if not all(re.fullmatch("[0-9a-f]{40}", ref) for ref in (old, approved)):
        raise ValueError("INVALID_PIN")
    if hashlib.sha256(installed).hexdigest() != pointer["governanceDigest"]:
        raise ValueError("PROTECTED_DIGEST_DRIFT")
    if git("rev-parse", "HEAD").decode().strip() != approved:
        raise ValueError("UNAPPROVED_HEAD")
    git("merge-base", "--is-ancestor", old, approved)
    text = installed.decode()
    parts = list(SECTION.finditer(text))
    if tuple(m[1] for m in parts) != SOURCES:
        raise ValueError("UNEXPECTED_CANONICAL_SCOPE")
    header = text[:parts[0].start()]
    if (f"Repository: {REPOSITORY}\n" not in header or header.count("Commit: ") != 1 or
            f"Commit: {old}\n" not in header):
        raise ValueError("WRONG_AUTHORITY")
    output = header.replace(f"Commit: {old}", f"Commit: {approved}")
    changed = []
    for index, match in enumerate(parts):
        name, blob, link = match.groups()
        prefix = f"https://github.com/{REPOSITORY}/blob/"
        if link != f"{prefix}{old}/{name}" or git("rev-parse", f"{old}:{name}").decode().strip() != blob:
            raise ValueError("SOURCE_IDENTITY_DRIFT")
        if not git("ls-tree", approved, "--", name).startswith(b"100644 blob "):
            raise ValueError("NONREGULAR_SOURCE")
        body = git("show", f"{old}:{name}").decode().rstrip()
        end = parts[index+1].start() if index+1 < len(parts) else len(text)
        section = text[match.end():end]
        # The December MA-9 installation has two separators before README.
        separators = {"---"} if index+1 < len(parts) else {""}
        if name == "CHARTER.md":
            separators.add("---\n\n---")
        if not section.startswith(body) or section[len(body):].strip() not in separators:
            raise ValueError("SOURCE_BODY_DRIFT")
        target = git("rev-parse", f"{approved}:{name}").decode().strip()
        if target != blob:
            changed.append(name)
        output += match[0].replace(blob, target).replace(link, f"{prefix}{approved}/{name}")
        output += git("show", f"{approved}:{name}").decode().rstrip() + section[len(body):]
    data = output.encode()
    if tuple(m[1] for m in SECTION.finditer(output)) != SOURCES:
        raise ValueError("AMBIGUOUS_SOURCE_BOUNDARY")
    return data, {"from": old, "to": approved, "changed_sections": changed,
                  "digest": hashlib.sha256(data).hexdigest(),
                  "changed_paths": git("diff", "--name-only", old, approved).decode().splitlines(),
                  "execution_authorized": False, "activation_authorized": False}


if __name__ == "__main__":
    import argparse
    import json
    parser = argparse.ArgumentParser()
    parser.add_argument("--authority", type=Path, required=True)
    parser.add_argument("--approved", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    raw, receipt = prepare(Path.cwd(), (args.authority / "CANONICAL-AUTHORITY.md").read_bytes(),
                           json.loads((args.authority / "CURRENT-CONTROLLER.json").read_text(encoding="utf-8-sig")),
                           args.approved)
    with args.out.open("xb") as stream:
        stream.write(raw)
    print(json.dumps(receipt, sort_keys=True))
