# gute-nacht

Ein Skill für [Claude Code](https://claude.com/claude-code): Du gehst schlafen, Claude arbeitet bis zum Morgen selbstständig weiter und legt dir dann einen Bericht vor.

## Was er macht

- hält deine Erlaubnis für genau diese eine Nacht in einer Nachtdatei fest
- prüft vor dem Schlafen Netzteil, Deckel, Netz und Speicherplatz und sagt dir, was du noch tun musst
- hält den Mac wach
- stellt einen wiederkehrenden Wecker, damit die Arbeit nach dem 5-Stunden-Limit oder einem Netzausfall weitergeht
- arbeitet Item um Item ab und notiert Fragen, statt auf Antworten zu warten
- schreibt morgens einen Bericht mit Ergebnissen, Stillständen und offenen Entscheidungen

## Voraussetzungen

- macOS (die Prüfung nutzt `pmset`, `ioreg` und `log show`, das Wachhalten `caffeinate`)
- Python 3, ohne weitere Pakete
- Claude Code bleibt die Nacht über offen, der Mac am Netzteil und aufgeklappt

## Installieren

```bash
git clone https://github.com/cbonna/gute-nacht.git ~/.claude/skills/gute-nacht
```

Der Ordner muss genau dort liegen, weil `SKILL.md` die Skripte über diesen Pfad aufruft.

## Benutzen

In Claude Code `/gute-nacht` schreiben oder einfach „Gute Nacht, mach weiter“. Wer etwas anderes erlauben will als den Standard, schreibt es dazu.

## Was nachts erlaubt ist

Bitte vor dem ersten Einsatz lesen: Im Standardumfang darf Claude Branches pushen, Sprint-PRs anlegen und sie in `main` **mergen**, wenn alle Tester zustimmen und alle Tests grün sind. Neue Anforderungen und unentschiedenes Verhalten bleiben bei dir. Nie erlaubt sind unter anderem Geld ausgeben, Zugangsdaten eintippen und Sicherheitsabfragen umgehen. Die vollständige Liste steht in [SKILL.md](SKILL.md), Abschnitt 1.

Die Erlaubnis endet zur vereinbarten Zeit (Standard 08:00) oder sobald du dich meldest.

## Zugeschnitten auf better_rems

Die Teile zu Sprints, Dashboard und Testergebnissen beziehen sich auf das Projekt `better_rems` und auf den Skill `agent-m-sprint`, der hier nicht enthalten ist. Für andere Projekte müssen sie angepasst werden.

## Dateien

| Datei | Zweck |
|---|---|
| `SKILL.md` | Anleitung, der Claude folgt |
| `scripts/nachtcheck.sh` | Prüfung vor dem Schlafen, liest nur |
| `scripts/nachtlog.py` | legt die Nachtdatei an und führt das Protokoll |
