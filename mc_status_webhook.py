#!/usr/bin/env python3
"""Post a Minecraft Java server status to a Discord webhook (stdlib only).

Run it from cron / Task Scheduler. With --only-on-change it only posts when the
server goes online/offline or the player count changes.
"""
import argparse
import json
import os
import sys
import urllib.request

from mc_ping import ping


def build_payload(host, port, status):
    if status is None:
        return {"embeds": [{
            "title": f"{host}:{port}",
            "description": "🔴 **Offline / hors ligne**",
            "color": 0xE74C3C,
        }]}
    players = status.get("players", {})
    return {"embeds": [{
        "title": f"{host}:{port}",
        "description": "🟢 **Online / en ligne**",
        "color": 0x2ECC71,
        "fields": [
            {"name": "Players / Joueurs", "value": f"{players.get('online', '?')}/{players.get('max', '?')}", "inline": True},
            {"name": "Version", "value": status.get("version", {}).get("name", "?"), "inline": True},
            {"name": "Latency / Latence", "value": f"{status['latency_ms']} ms", "inline": True},
        ],
    }]}


def post(webhook_url, payload):
    req = urllib.request.Request(
        webhook_url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": "mc-status-webhook"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        return resp.status


def main(argv=None):
    p = argparse.ArgumentParser(description="Minecraft status -> Discord webhook")
    p.add_argument("host")
    p.add_argument("port", nargs="?", type=int, default=25565)
    p.add_argument("--webhook", default=os.environ.get("DISCORD_WEBHOOK_URL"),
                   help="webhook URL (or set DISCORD_WEBHOOK_URL)")
    p.add_argument("--only-on-change", metavar="STATE_FILE",
                   help="remember the last state in this file and post only on change")
    p.add_argument("--dry-run", action="store_true", help="print the payload, do not post")
    args = p.parse_args(argv)

    try:
        status = ping(args.host, args.port, timeout=5)
        state = f"online:{status.get('players', {}).get('online', '?')}"
    except (OSError, ValueError):
        status, state = None, "offline"

    if args.only_on_change:
        try:
            with open(args.only_on_change, encoding="utf-8") as fh:
                if fh.read().strip() == state:
                    return 0
        except FileNotFoundError:
            pass
        with open(args.only_on_change, "w", encoding="utf-8") as fh:
            fh.write(state)

    payload = build_payload(args.host, args.port, status)
    if args.dry_run:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return 0
    if not args.webhook:
        print("error: no webhook (use --webhook or DISCORD_WEBHOOK_URL)", file=sys.stderr)
        return 2
    post(args.webhook, payload)
    return 0


if __name__ == "__main__":
    sys.exit(main())
