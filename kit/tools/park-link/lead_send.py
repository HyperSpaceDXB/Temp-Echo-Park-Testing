#!/usr/bin/env python3
"""Lead-side helper: publish one token-free job for the park runner.

Run from the lead's Linux shell on the laptop, in the project root:

    python3 tools/park-link/lead_send.py --list
    python3 tools/park-link/lead_send.py --status
    python3 tools/park-link/lead_send.py p01-facts --dry-run
    python3 tools/park-link/lead_send.py p01-facts
    python3 tools/park-link/lead_send.py p03-setup-instanthmr \
        --as-id p03-setup-instanthmr-r2 --brief-as p03-setup-instanthmr-r2.md

What it does: copies the brief into <link>/to_park/briefs first, then writes
the job into <link>/to_park/inbox as <id>.tmp and renames it to <id>.json.
laptop_sync.ps1 pushes both. park_sync.ps1 adds the park's own token and
hands the job to the runner there.

Rules it enforces (see park_sync.ps1):
- no token in the job file, ever;
- "brief" is a plain file name;
- a brief whose name is already in the kit must be byte for byte the kit's
  copy, otherwise the park side refuses the job: use --brief-as <new name>;
- a job id is used once.
"""
import argparse
import json
import os
import re
import sys

ID_RE = re.compile(r"\A[A-Za-z0-9](?:[A-Za-z0-9._-]{0,78}[A-Za-z0-9])?\Z")
RESERVED_RE = re.compile(r"\A(CON|PRN|AUX|NUL|COM\d|LPT\d)(\.|\Z)", re.I)
NAME_RE = re.compile(r"\A[^\\/:*?\"<>|\x00-\x1f]+\Z")


def fail(message):
    print("NOT SENT: " + message)
    sys.exit(1)


def read_bytes(path):
    with open(path, "rb") as handle:
        return handle.read()


def load_json(path, default):
    try:
        with open(path, "r", encoding="utf-8-sig") as handle:
            return json.load(handle)
    except (OSError, ValueError):
        return default


def main():
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    parser = argparse.ArgumentParser(description="Publish one job for the park runner.")
    parser.add_argument("job", nargs="?", help="job id from agent_jobs/park_jobs.json")
    parser.add_argument("--as-id", help="publish under this id (for a repeat)")
    parser.add_argument("--brief-as", help="publish the brief under this file name (for a changed brief)")
    parser.add_argument("--link", default=os.path.join(root, "park_link"))
    parser.add_argument("--manifest", default=os.path.join(root, "agent_jobs", "park_jobs.json"))
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--list", action="store_true", help="list the jobs in the manifest")
    parser.add_argument("--status", action="store_true", help="show what is published and what came back")
    args = parser.parse_args()

    link = os.path.abspath(args.link)
    inbox = os.path.join(link, "to_park", "inbox")
    briefs_out = os.path.join(link, "to_park", "briefs")
    kit_briefs = os.path.join(link, "kit", "agent_jobs", "briefs")
    from_park = os.path.join(link, "from_park")
    jobs = load_json(args.manifest, {}).get("jobs", [])
    delivered = load_json(os.path.join(from_park, "delivered.json"), [])
    if isinstance(delivered, dict):
        delivered = delivered.get("value", [])  # Windows PowerShell can wrap an array this way
    if isinstance(delivered, str):
        delivered = [delivered]  # and can write a one-item list as a bare string

    if args.list:
        for job in jobs:
            print("{id:24} {brief:28} {model:14} {effort:7} {timeout_minutes:>4} min".format(**job))
        return

    if args.status:
        published = sorted(n for n in os.listdir(inbox)) if os.path.isdir(inbox) else []
        print("published in to_park/inbox:", ", ".join(published) or "(nothing)")
        print("delivered on the park PC  :", ", ".join(delivered or []) or "(nothing)")
        refusals = load_json(os.path.join(from_park, "refusals.json"), {})
        for item in (refusals.get("refused") or []) if isinstance(refusals, dict) else []:
            print("REFUSED on the park PC    :", item.get("file"), "-", item.get("reason"))
        beat = load_json(os.path.join(from_park, "heartbeat.json"), {})
        if beat:
            print("heartbeat                 :", beat.get("time"), beat.get("computer"), "errors:", beat.get("errors"))
        else:
            print("heartbeat                 : (none yet)")
        return

    if not args.job:
        parser.error("give a job id, or --list, or --status")
    found = [job for job in jobs if job.get("id") == args.job]
    if len(found) != 1:
        fail("no job '%s' in %s" % (args.job, args.manifest))
    job = found[0]

    job_id = args.as_id or job["id"]
    if not ID_RE.match(job_id) or RESERVED_RE.match(job_id):
        fail("bad job id: " + job_id)
    source_name = job["brief"]
    name = args.brief_as or source_name
    if not NAME_RE.match(name) or name.endswith((".", " ")) or not name.endswith(".md"):
        fail("bad brief file name: " + name)
    source = os.path.join(root, "agent_jobs", "briefs", source_name)
    if not os.path.isfile(source):
        fail("brief missing: " + source)
    content = read_bytes(source)

    if not os.path.isdir(os.path.join(link, ".git")):
        fail("no link clone at " + link)
    kit_copy = os.path.join(kit_briefs, name)
    if os.path.isfile(kit_copy):
        if read_bytes(kit_copy) != content:
            fail("the kit already has a different %s. The park side would refuse this job. "
                 "Send it with --brief-as <new name>.md" % name)
        kit_note = "same as the kit's copy"
    else:
        kit_note = "not in the kit, travels through to_park/briefs only"
    target_brief = os.path.join(briefs_out, name)
    brief_exists = os.path.isfile(target_brief)
    if brief_exists and read_bytes(target_brief) != content:
        fail("to_park/briefs already has a different %s. Send it with --brief-as <new name>.md" % name)

    target = os.path.join(inbox, job_id + ".json")
    temp = os.path.join(inbox, job_id + ".tmp")
    if os.path.exists(target) or os.path.exists(temp):
        fail("job id already published: " + job_id + " (use --as-id with a new id)")
    if job_id in (delivered or []):
        fail("job id already delivered on the park PC: " + job_id + " (use --as-id with a new id)")

    record = {
        "id": job_id,
        "runner": "codex",
        "model": job["model"],
        "effort": job["effort"],
        "brief": name,
        "timeout_minutes": int(job["timeout_minutes"]),
    }
    text = json.dumps(record, indent=2) + "\n"
    if "token" in text.lower():
        fail("the job text mentions a token. Job files for the park must not carry one.")
    text.encode("ascii")

    print("job   :", job_id, "(%s, %s, %s min)" % (record["model"], record["effort"], record["timeout_minutes"]))
    print("brief :", name, "(%d bytes, %s)" % (len(content), kit_note))
    if args.dry_run:
        print("DRY RUN: nothing written.")
        return
    os.makedirs(briefs_out, exist_ok=True)
    os.makedirs(inbox, exist_ok=True)
    if not brief_exists:
        with open(target_brief, "wb") as handle:
            handle.write(content)
    with open(temp, "w", encoding="ascii", newline="\n") as handle:
        handle.write(text)
    os.rename(temp, target)
    print("SENT. laptop_sync pushes it within about 20 seconds. Then check --status.")


if __name__ == "__main__":
    main()
