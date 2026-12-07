# mc-status-webhook

🇬🇧 Post your **Minecraft Java** server status (online/offline, players, version, latency) to a **Discord webhook**. Zero dependencies — run it from cron or Task Scheduler.
🇫🇷 Envoie le statut de ton serveur **Minecraft Java** (en ligne/hors ligne, joueurs, version, latence) vers un **webhook Discord**. Zéro dépendance — à lancer avec cron ou le Planificateur de tâches.

## Usage / Utilisation

```bash
export DISCORD_WEBHOOK_URL="https://discord.com/api/webhooks/..."

python3 mc_status_webhook.py play.example.com                 # post once
python3 mc_status_webhook.py play.example.com 25570           # custom port
python3 mc_status_webhook.py play.example.com --dry-run       # print the payload only
python3 mc_status_webhook.py play.example.com --only-on-change state.txt
```

`--only-on-change` posts only when the server goes online/offline or the player count changes.
`--only-on-change` n'envoie un message que si le serveur passe en ligne/hors ligne ou si le nombre de joueurs change.

### Every 5 minutes / Toutes les 5 minutes (Linux cron)

```
*/5 * * * * cd /path/to/mc-status-webhook && DISCORD_WEBHOOK_URL=... python3 mc_status_webhook.py play.example.com --only-on-change state.txt
```

Keep your webhook URL private — anyone with it can post in your channel.
Garde l'URL du webhook secrète : quiconque la possède peut écrire dans ton salon.

`mc_ping.py` is the status checker from [mc-ping](https://github.com/gab12online/mc-ping). Requires Python 3.8+.

## License

MIT
