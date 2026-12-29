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

## Live Preview over SSH

### Shared Dell workspace

Use the same [8101 catalog](https://dell-precision-7875-tower.taila2e529.ts.net:8101/) locally and over SSH or T3. The workstation starts `slidev-previews.service` at boot. It discovers decks and supplies `/preview/<deck>/` through the existing Tailscale Serve route. The browser device only needs tailnet access.

```bash
cd /srv/projects/shared/slidev
bash scripts/preview.sh report_2026
```

This checks the existing URL and prints it. Use the target deck's directory name and reuse the returned address after ordinary edits. If a project has just been created, allow the service to discover it and then refresh the catalog. For a service failure use the [project runbook](/srv/projects/shared/slidev/docs/dev/migration-and-gate.md#22-本机-systemd-用户服务). The standalone examples below apply to other workspaces.

### Reuse the project's known URL

Read the project's preview commands and assigned port once. Probe the known browser URL on the first use in a new session or after a reported failure. A working route must serve the target deck. Slidev's HTML includes a `slidev:entry` meta tag. When it matches, give the user that URL and keep it for subsequent edits. Ordinary saves already trigger hot updates.

### Start the remote Slidev server only when needed

If the browser URL fails, check the documented loopback port once on the workstation. If the target deck responds, go straight to setting up the browser's route. If the service is missing, start it in a persistent session from the target deck directory. Use the project's documented launch command or its installed CLI. For a pnpm project with no documented command:

```bash
pnpm exec slidev slides.md --no-open --port 3030
```

Keep Slidev on loopback. Read the actual port from the startup output, since Slidev can choose another port when the requested one is busy. Use that port as the forwarding target. If a probe shows a different deck, preserve that service and use the target deck's own port.

### Workstation-side Tailscale Serve

When the workstation uses Tailscale Serve, the workstation browser and authorized devices connected to the tailnet use the same HTTPS URL. Create a missing Serve mapping on the workstation. An already connected Mac only needs to open the link. There is no laptop-side authorization or password step. Replace `3030` with the target service's port and use the project's documented address when available.

```bash
tailscale serve status
# Run only if the HTTPS port has no existing mapping:
tailscale serve --bg --https=3030 http://127.0.0.1:3030
```

Reuse a matching mapping. If the HTTPS port already routes to a different service, choose a free HTTPS port and leave that mapping intact. Check the HTTPS URL with `curl --noproxy '*' -fsS --max-time 5 'https://HOST.TAILNET.ts.net:3030/'` using the hostname and port printed by Serve. Give the verified URL to the user for their laptop browser. A check from the workstation confirms the route on the host. Laptop access uses its Tailscale connection and tailnet permissions. Use Serve for private forwarding.

### SSH local forwarding from the laptop

Use this option only when the user explicitly requests laptop-side SSH forwarding. Run the following **on the laptop** through an available local T3 execution environment, using its existing SSH host alias and authentication. The first port in `-L` is the one the browser opens.

```bash
ssh -fNT -o ExitOnForwardFailure=yes -L 127.0.0.1:3030:127.0.0.1:3030 workstation-alias
curl --noproxy '*' -fsS --max-time 5 http://127.0.0.1:3030/
```

Verify from the laptop before giving the user `http://127.0.0.1:3030/`.

### Direct LAN presentation

Use direct binding only when requested and the client can reach the host on a trusted LAN.

```bash
# On the remote host (pnpm project)
pnpm exec slidev slides.md --remote=your_password --bind 0.0.0.0 --port 3030 --no-open
```

Then open `http://<lan-host>:3030/` (audience) or `http://<lan-host>:3030/presenter` (presenter).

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
