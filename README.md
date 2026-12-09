# SSH Toggle

A [Decky Loader](https://github.com/SteamDeckHomebrew/decky-loader) plugin that starts and stops the
SSH server from the Steam Deck's Quick Access Menu.

![SSH Toggle in the Quick Access Menu, on and off](docs/screenshot.png)

Pairs well with [Fit](https://github.com/eduvhc/fit-steam-importer), which syncs your non-Steam games, artwork and collections to the Deck over SSH: switch SSH on, sync, switch it off.

## Features

- **SSH server** switch: starts or stops the service. It never enables it at boot, so SSH stays off
  after a reboot until you switch it on. If the service is enabled at boot some other way, the panel
  says so.
- While SSH is on, lists every IPv4 address with its interface (Wi-Fi, Ethernet, Tailscale…).
- **End open sessions**: switching off stops only the listener, so sessions already open stay
  connected. Turn this on to also disconnect them when switching off. The choice is saved.
- Works with the service named `sshd` (SteamOS, Arch, Fedora, Bazzite) or `ssh` (Debian, Ubuntu).
- Shows the error in the panel when a switch fails.
- Does no work in the background: it reads the status only when the panel opens or after a switch,
  and each switch redraws only its own row.

## Before you switch SSH on

Set a password for your user (`passwd`) or add a key to `~/.ssh/authorized_keys`. Consider turning
off password logins with a file in `/etc/ssh/sshd_config.d/`, for example:

```text
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin no
```

## What it runs as root

The backend has Decky's `root` flag because only root can start the service. It runs only:

- `systemctl cat`, `is-active`, `is-enabled`, `start` and `stop` on the SSH service
- `ip -4 -o addr show scope global`
- `pkill -TERM -f` on `sshd-session` processes (or `sshd: user@…` on OpenSSH before 9.8), only
  when ending open sessions

## Install

Until it is in the Decky store, build it (below) and copy the `SSH Toggle` folder from `out/` into
`~/homebrew/plugins/`, owned by root:

```bash
sudo tar xzf ssh-toggle-<version>.tar.gz -C ~/homebrew/plugins
sudo chown -R root:root ~/homebrew/plugins/"SSH Toggle"
sudo systemctl restart plugin_loader
```

## Development

Requires Node.js 20 or later and Python 3.10 or later.

```bash
npm install
npm run check     # TypeScript typecheck and Python tests
npm run build     # bundle the frontend into dist/
npm run package   # check, build, then out/ssh-toggle-<version>.zip and .tar.gz
```

### Releasing

Bump `version` in `package.json`, commit, then push a matching tag (`git tag v1.0.1 && git push --tags`).
CI checks that the tag matches the version, builds, and publishes the release with both archives.

### Layout

| Path | Purpose |
| --- | --- |
| `main.py` | Decky entry point: the `Plugin` class the frontend calls |
| `py_modules/ssh_toggle.py` | Service detection, status, start/stop, ending sessions, settings. No Decky imports, so it is testable anywhere |
| `tests/` | Python unit tests (`unittest`) |
| `src/backend.ts` | Typed calls to the Python backend |
| `src/server.ts` | Pure helpers: comparisons and the status text |
| `src/components/` | One component per row; each keeps its own state so a switch redraws only itself |
| `src/index.tsx` | The panel and plugin definition |
| `scripts/package.sh` | Builds the release archives in the layout Decky expects |
| `.github/workflows/release.yml` | Runs `npm run package` on every push and pull request; on a `v*` tag it creates the release and attaches the archives |

## License

MIT
