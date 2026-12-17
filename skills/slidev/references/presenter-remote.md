---
name: remote-access
description: Share presentation across network or internet
---

# Remote Access

Share presentation across network or internet.

## Enable Remote Access

```bash
slidev --remote
```

## Password Protection

```bash
slidev --remote=your_password
```

Password required for presenter mode access (`/presenter`).

## Bind Interface (`--bind`)

`--bind` sets the listening IP address **in `--remote` mode** (default `0.0.0.0`):

```bash
slidev --remote=your_password --bind 0.0.0.0 --port 3030
```

Without `--remote`, Slidev listens on localhost only.

## Presenting over SSH (including `pnpm` Projects)

When running Slidev over an SSH session (`SSH_CONNECTION`, `SSH_CLIENT`, or `SSH_TTY` is set, or no `DISPLAY`/`WAYLAND_DISPLAY` is available):

1. **Avoid `--open`**: do not trigger browser launch on a headless remote host. Always pass `--no-open` (or omit `--open`).
2. **Reuse an existing server**: after editing slides, check if a dev server for the deck is already running and picking up changes via HMR; otherwise launch it in the background (or in `tmux` for manual sessions) and confirm the actual bound port (Slidev auto-increments if `3030` is occupied).

### Option A: SSH Port Forwarding (Recommended Default)

Keep Slidev bound to localhost on the remote machine and forward the port to the client:

```bash
# On the remote host (pnpm project)
pnpm exec slidev slides.md --no-open --port 3030
# Or via package.json script (note `--` to forward CLI flags)
pnpm run dev -- --no-open --port 3030
```

```bash
# On the local client
ssh -L 3030:127.0.0.1:3030 user@remote-host
# Then open http://localhost:3030/ locally
```

### Option B: Direct LAN / Tailscale Remote Presentation

When the client can reach the host directly (e.g., Tailscale or trusted LAN):

```bash
# On the remote host (pnpm project)
pnpm exec slidev slides.md --remote=your_password --bind 0.0.0.0 --port 3030 --no-open
```

Then open `http://<host-or-tailscale-ip>:3030/` (audience) and `http://<host-or-tailscale-ip>:3030/presenter` (presenter). Avoid running unauthenticated `--remote` on untrusted networks.

### Notes for `pnpm` Scripts

- `pnpm run dev -- --no-open --port 3030` forwards flags to the underlying `slidev` command when `"dev": "slidev"` is a direct invocation.
- If `package.json` hardcodes `--open` inside a chained shell script (e.g., `cd deck && slidev --open`), invoke `pnpm exec slidev <entry> --no-open ...` (or the workspace's equivalent local CLI) directly so forwarded flags are not swallowed or overridden.

## Remote Tunnel

Expose to internet via Cloudflare Quick Tunnels:

```bash
slidev --remote --tunnel
```

Creates public URL for sharing without server setup.

## Use Cases

- Control presentation from phone/tablet
- Multiple presenters
- Remote presentations
- Live streaming
- Audience viewing on their devices
