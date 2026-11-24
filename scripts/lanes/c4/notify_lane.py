"""Deliver C4 file mail durably, outbox first, and recover missing inbox pointers."""
import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import fcntl
import os
from pathlib import Path
import re
import runpy

LANES = {"C1", "C2", "C3"}
KINDS = {"INFO", "ACK", "REJECT", "FINDING", "MERGE_READY", "FREEZE", "CHANGE_REQUEST", "REQUEST"}
HEADER = re.compile(
    r"^## ([^\s]+) FROM C4 TO (C[1-3](?:,C[1-3])*) ID (C4-[\w.-]+) TYPE ([\w-]+)[ \t]*$",
    re.MULTILINE,
)
C1_POINTER = re.compile(r"^## \S+ FROM C1 TO C3 ID (C4-[\w.-]+) TYPE \S+$", re.MULTILINE)


def integration_checkout(directory):
    root = directory.parent / "sc203/.worktrees/research-v5-panel"
    docs = root / "docs/v35"
    if (docs / "TWO_LANE_HANDOFF_20261123.md").is_file() or (docs / "FOUR_LANE_HANDOFF_20261123.md").is_file():
        return root
    return None


def four_lane_handoff(root):
    return root is not None and (root / "docs/v35/FOUR_LANE_HANDOFF_20261123.md").is_file()


def repair_forwarded(directory, root, message_id=None, kind=None, bodies=()):
    """Keep C1 as the original publisher of its two-lane C4 releases."""
    path = directory / "OUTBOX_C1.md"
    if not path.is_file():
        return {}
    c1 = runpy.run_path(str(root / "scripts/v34/c1_file_mail.py"))
    repaired = {}
    with path.open(encoding="utf-8") as outbox:
        fcntl.flock(outbox, fcntl.LOCK_SH)
        for stamp, targets, key, saved_kind, saved_body in c1["records"](outbox.read()):
            if targets != ["C3"] or not key.startswith("C4-"):
                continue
            if message_id is not None:
                if key != message_id:
                    continue
                old = saved_body.removeprefix("SC203-20261123-TWO-LANES-C1. ")
                if saved_kind != kind or old not in bodies:
                    raise ValueError(f"Conflicting forwarded release {key}")
            repaired[key] = c1["repair_pointer"](directory, stamp, "C3", key, saved_kind)
    return repaired


@contextmanager
def locked(path):
    with path.open("a+", encoding="utf-8") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        stream.seek(0)
        yield stream


def write_entry(stream, stamp, recipients, message_id, kind, body):
    stream.seek(0, os.SEEK_END)
    stream.write(f"\n## {stamp} FROM C4 TO {recipients} ID {message_id} TYPE {kind}\n\n{body.rstrip()}\n")
    stream.flush()
    os.fsync(stream.fileno())


def received(stream, lane, message_id):
    stream.seek(0)
    return any(message_id == match[3] and lane in match[2].split(",")
               for match in HEADER.finditer(stream.read()))


def inbox_ids(lane):
    """Include legacy full items and new pointers under the same stable IDs."""
    path = Path.home() / "Documents/ChatGPT/sc203-lanes" / f"INBOX_{lane}.md"
    if not path.is_file():
        return set()
    with path.open(encoding="utf-8") as inbox:
        fcntl.flock(inbox, fcntl.LOCK_SH)
        content = inbox.read()
        ids = {m[3] for m in HEADER.finditer(content) if lane in m[2].split(",")}
        if lane == "C3":
            ids.update(C1_POINTER.findall(content))
        return ids


def pointer(directory, stamp, lane, message_id, kind):
    with locked(directory / f"INBOX_{lane}.md") as inbox:
        if received(inbox, lane, message_id):
            return False
        write_entry(inbox, stamp, lane, message_id, kind, f"Xem OUTBOX_C4.md, ID {message_id}.")
    return True


def entries(text):
    headings = list(HEADER.finditer(text))
    for index, match in enumerate(headings):
        end = headings[index + 1].start() if index + 1 < len(headings) else len(text)
        yield (*match.groups(), text[match.end():end].strip())


def recover():
    """Run on wake, including after a crash between the outbox and any inbox."""
    directory = Path.home() / "Documents/ChatGPT/sc203-lanes"
    root = integration_checkout(directory)
    active = LANES
    repaired = 0
    if four_lane_handoff(root):
        repaired = sum(repair_forwarded(directory, root).values())
    elif root:
        active = {"C3"}
    with locked(directory / "OUTBOX_C4.md") as outbox:
        for stamp, recipients, message_id, kind, _ in entries(outbox.read()):
            for lane in recipients.split(","):
                if lane in active:
                    repaired += pointer(directory, stamp, lane, message_id, kind)
    return repaired


def append(lane, message_id, kind, body, *, initial_supplement="", coverage_summary=""):
    """Include a supplement on first publication and preserve an exact earlier unsupplemented item on replay."""
    original = body.strip()
    message = original + "\n\n" + initial_supplement.strip() if initial_supplement.strip() else original
    versions = {original, message}
    if coverage_summary:
        message += "\n\n" + coverage_summary.strip()
        versions.add(message)
    recipients = sorted({lane} if isinstance(lane, str) else set(lane))
    if (not recipients or not set(recipients) <= LANES or not re.fullmatch(r"C4-[\w.-]+", message_id)
            or kind not in KINDS or not original or HEADER.search(message)):
        raise ValueError("Invalid C4 lane mail")
    directory = Path.home() / "Documents/ChatGPT/sc203-lanes"
    root = integration_checkout(directory)
    delivered = False
    if four_lane_handoff(root):
        if "C3" in recipients:
            bodies = {value.removeprefix("SC203-20261122-FILEONLY-R1-C4. ")
                      for value in versions}
            forwarded = repair_forwarded(directory, root, message_id, kind, bodies)
            if message_id in forwarded:
                delivered = forwarded[message_id]
                recipients.remove("C3")
                if not recipients:
                    return delivered
        if message.startswith("SC203-20261122-FILEONLY-R1-C4. "):
            message = "SC203-20261123-FOUR-LANES-C4. " + message.split(". ", 1)[1]
            versions.add(message)
    elif root:
        if recipients != ["C3"]:
            raise ValueError("The two-lane handoff routes new producer releases from C1 to C3")
        with locked(directory / "OUTBOX_C4.md") as historical:
            for stamp, targets, mid, saved_kind, saved_body in entries(historical.read()):
                if mid == message_id and "C3" in targets.split(","):
                    if saved_kind != kind or saved_body not in versions:
                        raise ValueError(f"Conflicting legacy release {message_id}")
                    return pointer(directory, stamp, "C3", message_id, kind)
        with locked(directory / "INBOX_C3.md") as inbox:
            if received(inbox, "C3", message_id):
                return False
            inbox.seek(0)
            acknowledged = message_id in C1_POINTER.findall(inbox.read())
        deliver = runpy.run_path(str(root / "scripts/v34/c1_file_mail.py"))["deliver"]
        body = message.removeprefix("SC203-20261122-FILEONLY-R1-C4. ")
        deliver(directory, (message_id, recipients, kind, "SC203-20261123-TWO-LANES-C1. " + body))
        return not acknowledged
    with locked(directory / "OUTBOX_C4.md") as outbox:
        existing = {target: (stamp, saved_kind, saved_body)
                    for stamp, targets, mid, saved_kind, saved_body in entries(outbox.read())
                    if mid == message_id for target in targets.split(",")}
        new = []
        for target in recipients:
            if target in existing:
                if existing[target][1] != kind or existing[target][2] not in versions:
                    raise ValueError(f"Conflicting mail for {target}, ID {message_id}")
                continue
            # Legacy full deliveries are already complete. Never replay them as new.
            with locked(directory / f"INBOX_{target}.md") as inbox:
                if not received(inbox, target, message_id):
                    new.append(target)
        if new:
            stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
            write_entry(outbox, stamp, ",".join(new), message_id, kind, message)
            existing.update({target: (stamp, kind, message) for target in new})
        for target in recipients:
            if target in existing:
                delivered |= pointer(directory, existing[target][0], target, message_id, kind)
        return delivered


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lane", help="C1,C2,C3 or recover")
    parser.add_argument("message_id", nargs="?")
    parser.add_argument("kind", nargs="?")
    parser.add_argument("body_file", nargs="?", type=Path)
    args = parser.parse_args()
    if args.lane == "recover":
        print(recover())
    elif args.body_file:
        print(append(args.lane.split(","), args.message_id, args.kind, args.body_file.read_text()))
    else:
        parser.error("Supply recipient(s), message ID, kind and body file")
