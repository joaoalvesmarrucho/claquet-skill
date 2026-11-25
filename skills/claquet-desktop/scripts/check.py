"""Locate Claquet and compare its bundle version with the official stable feed."""
import argparse
import json
import platform
import plistlib
import re
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

FEED = "https://claquet.studio/updates/appcast.xml"
BUNDLE_ID = "studio.anita.editor"


def locate(explicit=None):
    paths = [Path(explicit).expanduser()] if explicit else [
        Path("/Applications/Claquet.app"), Path.home() / "Applications/Claquet.app"]
    if not explicit:
        matches = subprocess.run(
            ["/usr/bin/mdfind", "kMDItemCFBundleIdentifier == 'studio.anita.editor'"],
            capture_output=True, text=True, check=False)
        paths.extend(Path(p) for p in matches.stdout.splitlines()
                     if Path(p).name == "Claquet.app" and not p.startswith("/Volumes/"))
    for app in paths:
        try:
            with (app / "Contents/Info.plist").open("rb") as f:
                info = plistlib.load(f)
            if (info.get("CFBundleIdentifier") == BUNDLE_ID
                    and info.get("CFBundleExecutable") == "Claquet"
                    and (app / "Contents/MacOS/Claquet").is_file()):
                return app.resolve(), info
        except (OSError, ValueError, plistlib.InvalidFileException):
            continue
    return None, {}


def numeric(value):
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]+)*", value):
        raise ValueError("Unrecognized release version")
    parts = list(map(int, value.split(".")))
    while len(parts) > 1 and parts[-1] == 0:
        parts.pop()
    return tuple(parts)


def release_status(info):
    result = subprocess.run(
        ["/usr/bin/curl", "--fail", "--silent", "--show-error", "--max-time", "8",
         "--max-filesize", "1048576", FEED], capture_output=True, check=True)
    ns = {"s": "http://www.andymatuschak.org/xml-namespaces/sparkle"}
    items = ET.fromstring(result.stdout).findall("./channel/item")
    versions = [item.findtext("s:version", namespaces=ns) for item in items
                if item.findtext("s:channel", default="stable", namespaces=ns) == "stable"]
    latest = max(filter(None, versions), key=numeric)
    current = numeric(info["CFBundleVersion"])
    offered = numeric(latest)
    status = "update available" if current < offered else "ahead of feed" if current > offered else "current"
    return {"update": status, "publishedBuild": latest}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--app", help="Path to a specific installed Claquet.app")
    args = parser.parse_args()
    if platform.system() != "Darwin":
        return {"installed": None, "status": "Requires access to the user's Mac"}
    app, info = locate(args.app)
    if not app:
        return {"installed": False, "download": "https://claquet.studio/"}
    result = {"installed": True, "path": str(app), "version": info.get("CFBundleShortVersionString")}
    try:
        result.update(release_status(info))
    except (subprocess.SubprocessError, OSError, ValueError, KeyError, TypeError, ET.ParseError):
        result.update(update="unknown", next="Help → Check for Updates")
    return result


if __name__ == "__main__":
    print(json.dumps(main(), ensure_ascii=False))
