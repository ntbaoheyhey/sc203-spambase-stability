import base64,hashlib,json,sys,zlib
from pathlib import Path
BLOB='eNqVVduO2zYQ/RXCL5JQWXftJYECpEHah7bYReM8xQuCokYWY4lUScpeI9h/LynJXm03BRILFsyZwzP38bdVzVpQqzfo20pRyXqtwpZwUCHNwlIIrbQkPT4KuQcZ9CcDXG3HZ8P4Cf1BdrsW0O/3n0NCqRi4RpdL6Mh0IwaNiAF2ooIWCYmO5AC1kF0wsWw563ohNWqIalpWXs5fleBbXkvRoZ5oq0Kz5t4cL7C+JdrSXQSadbDl9qmgRh1h3FU9UO/NliPzIUqBQbmWxHVCxwud/RhDyHg/aMcLmMIVk6434ZUmUheWNOgEF1pwRs86Yxdx0oFfsR0ojRhH1tQXR4lBUsA2JFDOQ8A0dMo9u7BwYw46UA1J8qvJKcvoBRJIhcuTBnPPCxp4nGy4XlFMvyauc9BC0uZFgKMkoENFbEDkQFhLyhbOru/6QRVfHp7jqODAKNgQJOE7cBf3JxUeq2ucWUTRS9EbYwxUscDvQOP5zjPAnSTeqxQ4m8yxZp+hgc2AaZpqKdNCkxZ30Al5elfEGY6i6Px95rRhBaTvgVduxagek1n8h9pfck05Lv7Hkue9SKqlnwSmrYuphWi2vnS84701iqDb2waCR6Y0FvviN9Kqc+AS1NDqYvTNtJY2VXA+3P11/+fHzUf8IcO/3t1tPm3+fn/v+KRtcW8MFxs5gD9PVzE12HxyHvxFMU5m2nhxHohgOuMDSMUEdz1/LNFcKHyWY+zbos3iWTjW0R97xL4WRl50dvHdbveP1nP1ambW4ygtuMaVgKlBqyLyyVAxgW3b25Oiph6FY/YKOjDFStYyfQrnbhe8Pb1F47waEpMHhWgDdA8VUtATSTS0J2fOuGsqEjpT3gO7VMyIH6WZSKzhUbtWElRD1yt3wvjMLA6T6MT7xdluuaVZPfloZWMdt+RXUdoluKz7uuMNHTT0jRBm4/wzwFrGK3NprpPFv4JYvdmp3ORAQv1dSKhoEqXrHzJFTTbNjHYdG82VN1lKkyShZX0b5WV8dZPmSVReXWdVnKV1ncZ1mt7Gmb36ooA/9U8AUEW3JIryPE5JmeRVdH2VJ3WUxWWd1lWcpGkEpCzTOC/LzLxubkl5nVeUpFmZU1g9PT39C2a3P+Q='
if __name__=="__main__":
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b["files"].items():
        p=Path(n);assert not p.is_absolute() and ".." not in p.parts
        assert hashlib.sha256(s.encode()).hexdigest()==b["spec"]["source_hashes"][n]
        p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)
    sys.path[:0]=[str(Path.cwd()/"scripts/lanes/c4"),str(Path.cwd())]
    from bootstrap_worker import main
    main(b["spec"])
