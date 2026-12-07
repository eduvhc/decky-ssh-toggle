"""SSH server control for the SSH Toggle Decky plugin.

Kept free of Decky imports so it can be tested on any Linux machine.
"""

import asyncio
import json
import os
import shutil
from dataclasses import asdict, dataclass, field

SERVICE_NAMES = ("sshd", "ssh")
SESSION_PATTERNS = ("^sshd-session: ", "^sshd: [^ ]+@")
TOOL_PATH = "/usr/bin:/usr/sbin:/bin:/sbin"


def tool(name: str) -> str:
    return shutil.which(name, path=TOOL_PATH) or name


SYSTEMCTL = tool("systemctl")
IP = tool("ip")
PKILL = tool("pkill")


@dataclass
class Address:
    interface: str
    address: str


@dataclass
class ServerStatus:
    available: bool = False
    active: bool = False
    enabled: bool = False
    addresses: list[Address] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


async def run(*args: str) -> tuple[int, str]:
    proc = await asyncio.create_subprocess_exec(
        *args,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT,
    )
    out, _ = await proc.communicate()
    return proc.returncode or 0, out.decode().strip()


def parse_addresses(ip_output: str) -> list[Address]:
    """Parse `ip -4 -o addr show` output into interface/address pairs."""
    addresses = []
    for line in ip_output.splitlines():
        parts = line.split()
        if len(parts) > 3 and parts[2] == "inet":
            addresses.append(Address(interface=parts[1], address=parts[3].split("/")[0]))
    return addresses


def first_line(text: str, fallback: str) -> str:
    return text.splitlines()[0] if text else fallback


async def find_service() -> str | None:
    """Return the SSH server's systemd unit name, or None when none is installed."""
    for name in SERVICE_NAMES:
        rc, _ = await run(SYSTEMCTL, "cat", f"{name}.service")
        if rc == 0:
            return name
    return None


async def read_status(service: str | None) -> ServerStatus:
    if not service:
        return ServerStatus()
    (_, active), (_, enabled), (_, addrs) = await asyncio.gather(
        run(SYSTEMCTL, "is-active", service),
        run(SYSTEMCTL, "is-enabled", service),
        run(IP, "-4", "-o", "addr", "show", "scope", "global"),
    )
    return ServerStatus(
        available=True,
        active=active == "active",
        enabled=enabled == "enabled",
        addresses=parse_addresses(addrs),
    )


async def set_running(service: str, on: bool) -> str | None:
    """Start or stop the service without touching its boot setting. Returns an error or None."""
    action = "start" if on else "stop"
    rc, out = await run(SYSTEMCTL, action, service)
    return None if rc == 0 else first_line(out, f"systemctl {action} {service} failed")


async def end_sessions() -> None:
    """Disconnect open SSH sessions, which outlive the stopped listener."""
    for pattern in SESSION_PATTERNS:
        await run(PKILL, "-TERM", "-f", pattern)


class Settings:
    def __init__(self, directory: str):
        self.path = os.path.join(directory, "settings.json")
        self.end_sessions = False

    def load(self) -> None:
        try:
            with open(self.path) as f:
                self.end_sessions = bool(json.load(f).get("end_sessions", False))
        except (OSError, ValueError):
            self.end_sessions = False

    def save(self) -> None:
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path, "w") as f:
            json.dump({"end_sessions": self.end_sessions}, f)
