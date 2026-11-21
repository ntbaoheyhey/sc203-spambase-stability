"""Append one authorized SC203 lane message under the shared inbox lock."""
import argparse
from datetime import datetime, timezone
import fcntl
from pathlib import Path


def append(lane, message_id, kind, body):
    assert lane in {"C1", "C2", "C3"}
    assert message_id.startswith("C4-") and "\n" not in message_id
    assert kind in {"INFO", "ACK", "REJECT", "FINDING", "MERGE_READY", "FREEZE", "CHANGE_REQUEST", "REQUEST"}
    marker = f"FROM C4 TO {lane} ID {message_id} TYPE {kind}"
    path = Path.home() / "Documents/ChatGPT/sc203-lanes" / f"INBOX_{lane}.md"
    with path.open("a+") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        stream.seek(0)
        if marker in stream.read():
            return False
        stamp = datetime.now(timezone.utc).isoformat()
        stream.write(f"\n## {stamp} {marker}\n{body.rstrip()}\n")
        stream.flush()
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("lane", choices=["C1", "C2", "C3"])
    parser.add_argument("message_id")
    parser.add_argument("kind")
    parser.add_argument("body_file", type=Path)
    args = parser.parse_args()
    print(append(args.lane, args.message_id, args.kind, args.body_file.read_text()))
