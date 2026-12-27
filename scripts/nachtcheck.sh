#!/bin/bash
# Liest vor der Nacht, was sie stören könnte. Ändert nichts.
ok() { echo "ok       $*"; }; warn() { echo "ACHTUNG  $*"; }
echo "Jetzt: $(date '+%F %H:%M %Z')"

if pmset -g batt | grep -q "AC Power"; then ok "Netzteil angeschlossen"; else warn "Akkubetrieb ($(pmset -g batt | grep -oE '[0-9]+%' | head -1)): Netzteil anschließen"; fi
ioreg -r -k AppleClamshellState -d 1 2>/dev/null | grep -q '"AppleClamshellState" = Yes' && warn "Deckel ist zu" || ok "Deckel offen (offen lassen)"

if grep -qE '"autoContinueAtUsageLimit": *false' ~/.claude/settings.json 2>/dev/null; then warn "autoContinueAtUsageLimit ist aus (/config, „Continue automatically at usage limit“): nach dem Limit setzt nur der Wecker fort"; else ok "Fortsetzen nach dem Limit ist an"; fi

IF=$(route -n get default 2>/dev/null | awk '/interface:/{print $2}'); GW=$(route -n get default 2>/dev/null | awk '/gateway:/{print $2}')
if [ -n "$GW" ]; then ok "Netz über $IF, Router $GW"; else warn "kein Standardrouter: kein Netz"; fi
[[ "$GW" == 192.168.179.* ]] && warn "192.168.179.x ist bei einer Fritz!Box üblicherweise das Gastnetz; in so einem Netz fiel die Verbindung am 25.12.2026 um 4:00 aus"
if curl -s -o /dev/null --max-time 8 https://api.anthropic.com/; then ok "api.anthropic.com erreichbar"; else warn "api.anthropic.com nicht erreichbar"; fi

# Netzausfälle der letzten zwei Nächte (0 bis 8 Uhr); eine Zeile je Minute
T=$(mktemp -d)
for n in 0 1; do
  D=$(date -v-${n}d +%F); [ "$n" = 0 ] && [ "$(date +%H)" -lt 1 ] && continue
  ( perl -e 'alarm 40; exec @ARGV' log show --style compact --start "$D 00:00:00" --end "$D 08:00:00" \
      --predicate 'process == "configd" AND eventMessage BEGINSWITH "network changed: DNS-"' 2>/dev/null \
      | grep -E '^20' | cut -c1-16 | sort -u > "$T/$n" ) &
done; wait
L=$(cat "$T"/* 2>/dev/null | sort -u | tr '\n' ',' | sed 's/,$//; s/,/, /g'); rm -r "$T"
if [ -n "$L" ]; then warn "Netz verloren am: $L (Nachtschaltung im Router? oder der Mac schlief)"; else ok "kein Netzverlust in den letzten zwei Nächten gefunden"; fi

G=$(df -g / | awk 'NR==2{print $4}'); if [ "$G" -lt 10 ]; then warn "nur $G GB frei"; else ok "$G GB frei"; fi
P=$(pgrep -x caffeinate | wc -l | tr -d ' '); echo "info     laufende caffeinate-Prozesse: $P"
