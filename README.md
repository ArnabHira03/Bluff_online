<p><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/ArnabHira03/ArnabHira03/river/bluff-banner-dark.svg"><img src="https://raw.githubusercontent.com/ArnabHira03/ArnabHira03/river/bluff-banner-light.svg" width="100%" alt="Bluff"></picture></p>

A browser card game for friends, played on phones.

## Run it

Requires `uv`, `npm` and `curl`. For remote players, also install `cloudflared`.

```
scripts/start.sh
```

The script builds `web/`, starts the server and opens a Cloudflare quick tunnel. It then prints:

- **App URL**: the public `*.trycloudflare.com` address, for players on mobile data.
- **LAN URL**: for players on the same Wi-Fi.
- **Local URL**: for this machine.

Press Ctrl+C to stop. The quick tunnel URL changes every run.

| Variable | Default | Meaning |
|---|---|---|
| `BLUFF_PORT` | `8000` | Server port |
| `BLUFF_HOST` | `0.0.0.0` | Address the server listens on |
| `BLUFF_DB` | `data/bluff.db` | SQLite stats database |
| `BLUFF_SKIP_BUILD` | unset | `1` skips the web build |
| `BLUFF_NO_TUNNEL` | unset | `1` runs without the tunnel |
| `BLUFF_TUNNEL_TIMEOUT` | `60` | Seconds to wait for the tunnel URL |
| `CLOUDFLARED` | `cloudflared` | cloudflared binary |

## Development

- Backend: `uv run bluff` (on `127.0.0.1:8000`) and `uv run pytest`.
- Frontend, in `web/`: `npm run dev`, `npm test`, `npm run build`, `npx oxlint`, `npx playwright test`.
