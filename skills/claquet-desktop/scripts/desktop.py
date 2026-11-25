"""A small client for the signed Claquet Mac app. Run with --help for commands."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import secrets
import socket
import subprocess
import sys
import tempfile
import time

from check import locate

SIGNER = 'anchor apple generic and identifier "studio.anita.editor" and certificate leaf[subject.OU] = "NPPHMN284B"'


def listener(pid, port):
    check = subprocess.run(
        ["/usr/sbin/lsof", "-nP", "-a", "-p", str(pid), "-iTCP:" + str(port),
         "-sTCP:LISTEN", "-Fn"], capture_output=True, text=True)
    return "n127.0.0.1:" + str(port) in check.stdout.splitlines()


def start(args):
    app, _ = locate(args.app)
    if not app:
        raise ValueError("Use check.py to locate the installed Claquet.app.")
    subprocess.run(["/usr/bin/codesign", "--verify", "--strict", "-R=" + SIGNER, str(app)], check=True)
    running = subprocess.run(["/usr/bin/pgrep", "-x", "Claquet"], capture_output=True)
    if running.returncode != 1:
        raise ValueError("Use the open window, or save and quit Claquet before starting a control session.")
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    token = secrets.token_hex(32)
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("FILMCRAFT_", "ANITA_", "CLAQUET_", "CLIPCRAFT_"))}
    env["FILMCRAFT_CONTROL_TOKEN"] = token
    launch = [str(app / "Contents/MacOS/Claquet"), "--control", str(port)]
    if args.project:
        project = Path(args.project).expanduser().resolve(strict=True)
        if project.suffix.lower() not in (".clqt", ".fcproj"):
            raise ValueError("Choose a Claquet project file.")
        launch.append(str(project))
    proc = subprocess.Popen(launch, env=env, start_new_session=True, stdin=subprocess.DEVNULL,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(80):
        if proc.poll() is not None:
            raise ValueError("Claquet exited before opening its control channel.")
        if listener(proc.pid, port):
            directory = Path(tempfile.mkdtemp(prefix="claquet-desktop-"))
            with open(directory / "session", "x", opener=lambda p, f: os.open(p, f, 0o600)) as f:
                json.dump(dict(pid=proc.pid, port=port, token=token), f)
            return {"session": str(directory), "finish": "Quit Claquet normally when finished."}
        time.sleep(0.25)
    raise ValueError("The control channel did not open. Check the app window before retrying.")


def call(state, method, params=None):
    port = state["port"]
    with socket.create_connection(("127.0.0.1", port), timeout=10) as sock:
        if not listener(state["pid"], port):
            raise ValueError("The original Claquet session is unavailable.")
        sock.settimeout(65)
        request = dict(id=1, token=state["token"], method=method, params=params or {})
        sock.sendall((json.dumps(request) + "\n").encode())
        with sock.makefile("rb") as stream:
            reply = json.loads(stream.readline(8 * 1024 * 1024))
    if not reply.get("ok"):
        raise ValueError(reply.get("error", "Claquet did not confirm the action."))
    return reply["result"]


def elements(state, prefix):
    return {el["id"]: el for el in call(state, "ui.elements", {"prefix": prefix})}


def click(state, target):
    item = elements(state, target).get(target)
    if not item or item.get("enabled") is False:
        raise ValueError("Control unavailable: " + target + ". Check the Claquet window.")
    return call(state, "ui.click", {"id": target})


def choose(state, menu, option):
    if option not in elements(state, option):
        click(state, menu)
        for _ in range(10):
            if option in elements(state, option):
                break
            time.sleep(0.1)
    click(state, option)
    return {"selectedControl": option, "next": "Check the visible picker and any native permission dialog."}


def drive(state, args):
    cmd = args.action
    if cmd == "status":
        chat = call(state, "anita.chatState")
        turns = chat["turns"]
        last = turns[-1] if turns else {}
        return {"ready": chat["ready"], "pending": chat["pending"], "outcome": chat["outcome"],
                "lastRequest": last.get("ticket", {}).get("requestId"), "lastStatus": last.get("status"),
                "lastReply": (last.get("response") or {}).get("message")}
    if cmd == "inspect":
        return call(state, "engine.execute", {"command": args.what + ".inspect", "params": {}})
    if cmd in ("commands", "run"):
        registry = call(state, "engine.commands")
        project = call(state, "engine.execute", {"command": "project.inspect", "params": {}})
        ui = call(state, "ui.inspect")
        target = [project.get(k) for k in ("path", "name", "revision", "activeSequence")]
        target.extend([ui.get("selection"), ui.get("playhead")])
        stamp = hashlib.sha256(json.dumps(target).encode()).hexdigest()[:20]
        if cmd == "commands":
            words = args.query.casefold().split()
            hits = [row for row in registry if all(w in
                    (row["id"] + " " + row["label"] + " " + str(row["menu"])).casefold() for w in words)]
            return {"target": stamp, "project": project["name"], "total": len(hits),
                    "commands": hits[args.offset:args.offset + 30]}
        if stamp != args.target:
            raise ValueError("The target changed. Inspect the current project and discover the command again.")
        row = next((r for r in registry if r["id"] == args.command), None)
        if not row or not row["enabled"]:
            raise ValueError("That command is unavailable in the current editor.")
        params = json.load(sys.stdin)
        if not isinstance(params, dict):
            raise ValueError("Supply a JSON object on stdin.")
        return call(state, "engine.execute", {"command": args.command, "params": params})
    if cmd == "keys":
        return choose(state, "anita.settings", "anita.settings.keys")
    if cmd == "mode":
        return choose(state, "anita.service", "anita.service." + args.mode)
    if cmd == "draft":
        message = sys.stdin.read(16001).strip()
        if not message or len(message) > 16000:
            raise ValueError("Supply a prompt of 1–16000 characters through stdin.")
        widgets = elements(state, "anita.")
        if ("anita.stopBatch" in widgets or "anita.max.confirm" in widgets
                or "anita.settings.card" in widgets or "anita.send" not in widgets
                or widgets["anita.send"].get("enabled") is not False):
            raise ValueError("Finish setup and use an empty, idle composer. Existing drafts are preserved.")
        call(state, "ui.focus", {"id": "anita.prompt"})
        focus = call(state, "ui.inspect").get("keyboardFocus") or {}
        if "anita.prompt" not in focus.get("elementIds", []):
            raise ValueError("The composer does not have focus.")
        call(state, "ui.type", {"text": message})
        return {"draft": "Review the text and service in the Claquet composer."}
    if cmd == "send":
        widgets = elements(state, "anita.")
        if any(k in widgets for k in ("anita.stopBatch", "anita.max.confirm", "anita.settings.card")):
            raise ValueError("The composer is busy or needs a decision.")
        click(state, "anita.send")
        return {"clicked": "Send", "next": "Read status and verify the result before reporting completion."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--session", type=Path, help="Private directory returned by start")
    actions = parser.add_subparsers(dest="action", required=True)
    launch = actions.add_parser("start")
    launch.add_argument("--app")
    launch.add_argument("--project")
    actions.add_parser("inspect").add_argument("what", choices=["project", "sequence"])
    search = actions.add_parser("commands")
    search.add_argument("query", nargs="?", default="")
    search.add_argument("--offset", type=int, default=0)
    run = actions.add_parser("run")
    run.add_argument("command")
    run.add_argument("--target", required=True)
    actions.add_parser("mode").add_argument("mode", choices=["claquet", "max", "byok"])
    for name in ["status", "keys", "draft", "send", "forget"]:
        actions.add_parser(name)
    args = parser.parse_args()
    if args.action == "start":
        return start(args)
    if args.session is None:
        parser.error("--session is required for this action")
    directory = args.session.resolve(strict=True)
    if (directory.parent != Path(tempfile.gettempdir()).resolve()
            or not directory.name.startswith("claquet-desktop-")
            or directory.stat().st_uid != os.getuid() or directory.stat().st_mode & 0o077):
        raise ValueError("Use the private directory returned by start.")
    file = directory / "session"
    if file.is_symlink() or file.stat().st_uid != os.getuid() or file.stat().st_mode & 0o077:
        raise ValueError("Session file permissions are invalid.")
    if args.action == "forget":
        file.unlink()
        directory.rmdir()
        return {"forgotten": True, "finish": "Quit Claquet to close its listener."}
    return drive(json.loads(file.read_text()), args)


if __name__ == "__main__":
    try:
        print(json.dumps(main(), ensure_ascii=False))
    except (ValueError, KeyError, OSError, subprocess.SubprocessError) as exc:
        sys.exit(str(exc))
