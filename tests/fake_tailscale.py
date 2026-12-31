"""A stand-in for Tailscale's program, for the tests that need a real process. `python fake_tailscale.py <folder>
<arguments>`: `status` reads status.json in the folder. As with the real one, `serve` prints where it can be found,
its setting is there only while it runs, however it ends, and a second one is refused. With a file named "flood" in
the folder, it first prints more than a pipe holds."""
import json
import socket
import sys
import time
from pathlib import Path

folder, args = Path(sys.argv[1]), sys.argv[2:]
session_file = folder / "session.json"


def running():
    """The session of a `serve` that still runs: the system frees its port with it. Asked by taking that port,
    because Windows needs 2 seconds to refuse a connection."""
    try:
        port, session = json.loads(session_file.read_text(encoding="utf-8"))
    except OSError:
        return {}
    with socket.socket() as sock:
        try:
            sock.bind(("127.0.0.1", port))
        except OSError:
            return {"Foreground": {"1f2e3d4c5b6a7988": session}}
    return {}


def put_in_place(part):
    """Windows refuses this while another process reads the old file."""
    for _ in range(500):
        try:
            return part.replace(session_file)
        except PermissionError:
            time.sleep(0.01)
    sys.exit("the session file stayed in use")


if args == ["status", "--json"]:
    print((folder / "status.json").read_text(encoding="utf-8"))
elif args == ["serve", "status", "--json"]:
    print(json.dumps(running()))
elif args[:2] == ["serve", "--https=443"]:
    if running():
        sys.exit("sending serve config: updating config: listener already exists for port 443")
    if (folder / "flood").exists():
        print("x" * 1_000_000, flush=True)
    listener = socket.create_server(("127.0.0.1", 0))
    session = {"TCP": {"443": {"HTTPS": True}},
               "Web": {"desk.example.ts.net:443": {"Handlers": {"/": {"Proxy": args[2]}}}}}
    part = folder / "part.json"
    part.write_text(json.dumps([listener.getsockname()[1], session]), encoding="utf-8")
    put_in_place(part)
    print(f"Available within your tailnet:\n\nhttps://desk.example.ts.net/\n|-- proxy {args[2]}\n\n"
          "Press Ctrl+C to exit.", flush=True)
    time.sleep(60)      # and then it ends, should a test forget it
else:
    sys.exit(2)
