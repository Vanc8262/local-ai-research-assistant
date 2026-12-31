"""A stand-in for Tailscale's program, for the tests that need a real process. `python fake_tailscale.py <folder>
<arguments>`: it reads status.json and serve.json in the folder, and `serve` puts its session there while it runs."""
import json
import sys
import time
from pathlib import Path

folder, args = Path(sys.argv[1]), sys.argv[2:]
if args == ["status", "--json"]:
    print((folder / "status.json").read_text(encoding="utf-8"))
elif args == ["serve", "status", "--json"]:
    print((folder / "serve.json").read_text(encoding="utf-8"))
elif args[:2] == ["serve", "--https=443"]:
    print("x" * 1_000_000, flush=True)      # more than a pipe holds
    print("To enable, visit:\n\n         https://login.tailscale.com/f/serve?node=abc\n", file=sys.stderr, flush=True)
    session = {"TCP": {"443": {"HTTPS": True}},
               "Web": {"desk.example.ts.net:443": {"Handlers": {"/": {"Proxy": args[2]}}}}}
    part = folder / "part.json"
    part.write_text(json.dumps({"Foreground": {"1": session}}), encoding="utf-8")
    part.replace(folder / "serve.json")
    time.sleep(60)
else:
    sys.exit(2)
