"""Windows support for the portable Claquet editor. No third-party dependencies."""
import ctypes as c
from ctypes import wintypes as w
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import socket
import struct
import subprocess

# The executable inside the published x64 ZIP. Never trust a checksum supplied by the
# installation itself. Keep previously supported builds here on each skill release.
BUILDS = {
    "81ad03e2c137463b01b56740b13c00b4688928d442ce9c59db684dc27727793b": "1.0.8",
    "7908a7cf5fa13b3a094f5d1f966e2fd303989a0c794a1740f4b5b5a93377dde0": "1.0.7",
    "db06553e6c615ec4da661fe2dba09723bc8a4967a2702671f54b8ae6bd60bb33": "1.0.6",
    "f7fdc5bf3e78cfe7781f404f96a3d2cac5faab0787461d3dab159d8dd16350f7": "1.0.4",
    "3da088897e662eb15edac2ba021477cc8ceccdd7911864bbca1ea624f91d666b": "1.0.3",
    "affe905a1ccf5c32dd88cdc90619de4b5dfe035c5d7f47e77b4e96250f0b9f6b": "1.0.2",
    "f31151d32f804e9e2f5e913a6fecd5c51db9d57695ca7a3d68216a88894cf9e4": "1.0.1",
    "b2195e69e443fd0ce7ff06f9e2ae2ff8034c9807ff85304784e7f0fe29cebec1": "0.3.4",
}


def candidates():
    home = Path.home()
    for key in ("ProgramFiles", "LOCALAPPDATA"):
        if os.environ.get(key):
            root = Path(os.environ[key])
            yield root / "Claquet"
            if key == "LOCALAPPDATA":
                yield root / "Programs" / "Claquet"
    for parent in (home, home / "Desktop", home / "Downloads"):
        yield parent / "Claquet"
        for folder in parent.glob("Claquet-*-windows-x64"):
            yield folder / "Claquet"


def build_version(exe):
    sha = hashlib.sha256()
    with exe.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            sha.update(chunk)
    return BUILDS.get(sha.hexdigest())


def locate(explicit=None):
    matches = {}
    unknown = False
    for folder in ([Path(explicit).expanduser()] if explicit else candidates()):
        if str(folder).startswith("\\\\"):
            continue
        try:
            path = folder / "Claquet.exe" if folder.is_dir() else folder
            exe = path.resolve(strict=True)
            if str(exe).startswith("\\\\") or exe.name.lower() != "claquet.exe" or not exe.is_file():
                continue
            if exe in matches:
                continue
            version = build_version(exe)
            if version:
                matches[exe] = version
            else:
                unknown = True
        except OSError:
            continue
    if len(matches) > 1:
        raise ValueError("Multiple copies found. Select the intended Claquet.exe with --app.")
    if matches:
        exe, version = next(iter(matches.items()))
        return exe, {"version": version}
    if unknown:
        raise ValueError("Claquet.exe does not match a release known to this skill. Check the app and skill downloads at https://claquet.studio/.")
    return None, {}


def running():
    tasklist = Path(os.environ["SystemRoot"]) / "System32" / "tasklist.exe"
    result = subprocess.run([str(tasklist), "/NH", "/FO", "CSV", "/FI", "IMAGENAME eq Claquet.exe"],
                            capture_output=True, check=True, timeout=10)
    return any(line.lower().startswith(b'"claquet.exe",') for line in result.stdout.splitlines())


@contextmanager
def verified_launch(exe):
    # Hold a read-only sharing lock through CreateProcess so this file cannot be
    # overwritten or renamed between the release check and launch.
    kernel = c.WinDLL("kernel32", use_last_error=True)
    create = kernel.CreateFileW
    create.argtypes = [w.LPCWSTR, w.DWORD, w.DWORD, w.LPVOID, w.DWORD, w.DWORD, w.HANDLE]
    create.restype = w.HANDLE
    handle = create(str(exe), 0x80000000, 1, None, 3, 0, None)
    if handle == w.HANDLE(-1).value:
        raise c.WinError(c.get_last_error())
    try:
        if not build_version(exe):
            raise ValueError("Claquet.exe changed. Check the original download before starting.")
        yield
    finally:
        kernel.CloseHandle(w.HANDLE(handle))


def process_start(pid):
    # Bind the session to a process lifetime as well as a PID.
    kernel = c.WinDLL("kernel32", use_last_error=True)
    kernel.OpenProcess.restype = w.HANDLE
    handle = kernel.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
    if not handle:
        raise ValueError("Claquet is no longer available. Start a new session.")
    try:
        times = [w.FILETIME() for _ in range(4)]
        if not kernel.GetProcessTimes(w.HANDLE(handle), *(c.byref(t) for t in times)):
            raise c.WinError(c.get_last_error())
        return (times[0].dwHighDateTime << 32) | times[0].dwLowDateTime
    finally:
        kernel.CloseHandle(w.HANDLE(handle))


def owns_endpoint(table, pid, port, peer_port=None):
    # MIB_TCPTABLE_OWNER_PID contains a count and six DWORDs per IPv4 row.
    count, = struct.unpack_from("<I", table)
    loopback = socket.inet_aton("127.0.0.1")
    for i in range(count):
        state, addr, local, peer, remote, owner = struct.unpack_from("<I4sI4sII", table, 4 + 24 * i)
        if owner != pid or addr != loopback or (local & 0xffff) != socket.htons(port):
            continue
        if peer_port is None:
            if state == 2:  # LISTEN
                return True
        elif state == 5 and peer == loopback and (remote & 0xffff) == socket.htons(peer_port):
            return True  # ESTABLISHED, on the server side of this exact connection
    return False


def listener(pid, port, peer_port=None):
    get_table = c.WinDLL("iphlpapi").GetExtendedTcpTable
    size = w.DWORD(0)
    buf = None
    for _ in range(4):
        rc = get_table(buf, c.byref(size), False, socket.AF_INET, 5, 0)  # TCP_TABLE_OWNER_PID_ALL
        if rc == 0:
            return owns_endpoint(buf, pid, port, peer_port)
        if rc != 122:  # ERROR_INSUFFICIENT_BUFFER
            raise c.WinError(rc)
        buf = c.create_string_buffer(size.value)
    raise OSError("Windows could not confirm the Claquet connection.")


# Store only this helper's own named session. No plaintext token or token path on disk.
class Credential(c.Structure):
    _fields_ = [
        ("Flags", w.DWORD), ("Type", w.DWORD), ("TargetName", w.LPWSTR),
        ("Comment", w.LPWSTR), ("LastWritten", w.FILETIME),
        ("CredentialBlobSize", w.DWORD), ("CredentialBlob", w.LPVOID),
        ("Persist", w.DWORD), ("AttributeCount", w.DWORD), ("Attributes", w.LPVOID),
        ("TargetAlias", w.LPWSTR), ("UserName", w.LPWSTR),
    ]


def _target(session):
    if not re.fullmatch(r"claquet-desktop-[0-9a-f]{32}", session):
        raise ValueError("Use the session ID returned by start.")
    return "Claquet/Desktop/" + session


def store(state):
    vault = c.WinDLL("advapi32", use_last_error=True)
    session = "claquet-desktop-" + secrets.token_hex(16)
    blob = c.create_string_buffer(json.dumps(state).encode("ascii"))
    # CRED_TYPE_GENERIC, CRED_PERSIST_SESSION (current Windows logon only).
    cred = Credential(Type=1, Persist=1, TargetName=_target(session), UserName="Claquet",
                      CredentialBlobSize=len(blob) - 1, CredentialBlob=c.addressof(blob))
    if not vault.CredWriteW(c.byref(cred), 0):
        raise c.WinError(c.get_last_error())
    return session


def load(session, forget=False):
    target = _target(session)
    vault = c.WinDLL("advapi32", use_last_error=True)
    if forget:
        if not vault.CredDeleteW(target, 1, 0):
            raise c.WinError(c.get_last_error())
        return
    item = c.POINTER(Credential)()
    if not vault.CredReadW(target, 1, 0, c.byref(item)):
        raise ValueError("No matching session in this Windows sign-in. Start a new session.")
    try:
        cred = item.contents
        state = json.loads(c.string_at(cred.CredentialBlob, cred.CredentialBlobSize))
    finally:
        vault.CredFree(item)
    if state["started"] != process_start(state["pid"]):
        raise ValueError("The original Claquet process has closed. Start a new session.")
    return state
