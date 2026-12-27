---
name: gute-nacht
description: Arbeitet die ganze Nacht selbstständig weiter, während der Nutzer schläft - hält die Erlaubnis für die Nacht fest, hält den Mac wach, setzt die Arbeit nach dem 5-Stunden-Limit oder einem Netzausfall von selbst fort, zieht Item um Item und Sprint um Sprint und legt morgens einen Bericht vor. Nutze diesen Skill, wenn der Nutzer /gute-nacht schreibt, sich schlafen legt und weitergearbeitet haben will ("gute nacht, mach weiter", "ich geh jetzt schlafen, arbeite durch", "mach es wieder wie letzte nacht", "arbeite autark bis das limit aufgebraucht ist", "mach nach dem limit weiter"), und auch, wenn ein Wecker der Nachtarbeit feuert oder der Nutzer morgens nach dem Morgenbericht fragt.
---

# Gute Nacht: selbstständig weiterarbeiten bis zum Morgen

Der Nutzer schläft und kann nichts beantworten. Zwei Dinge kosten eine Nacht: auf eine Antwort warten, die nicht kommt, und stehen bleiben, ohne dass es jemand merkt. Deshalb klärst du alles Nötige, **solange er noch wach ist** (Schritt 1 und 2), und legst Blockaden danach beiseite, statt an ihnen zu warten.

Der Skill regelt nur die Nacht. Wie ein Sprint abläuft, steht im Skill `agent-m-sprint`; lade ihn, wenn es um better_rems geht.

## 1. Erlaubnis festhalten

Schreibt der Nutzer `/gute-nacht` oder bittet er klar um Nachtarbeit, gilt für diese eine Nacht der Umfang unten. Nennt er selbst etwas anderes, gilt sein Wortlaut. War es nur ein Gruß, frage einmal, ob du weiterarbeiten sollst, und starte nichts.

**Erlaubt:**
- den laufenden Sprint fertigstellen und weitere beginnen, immer die nächsten Items
- Sprint-Branches und Testergebnisse pushen, Sprint-PR anlegen
- einen Sprint-PR in `main` mergen, wenn **jeder** Tester „abnahmereif“ sagt und **alle** Suiten auf genau diesem Stand grün sind
- Sprints auf `main` beenden und anlegen
- im Dashboard annehmen, was die Arbeit braucht: geänderte Seiten, die beschreiben, was gebaut wurde oder was der Nutzer schon entschieden hat; jede angenommene Seite kommt ins Protokoll
- eigene Agenten starten und fortsetzen, höchstens zwei Bauer gleichzeitig

**Bleibt beim Nutzer, auch nachts:** neue Anforderungen, neue Anwendungsfälle und Verhalten, über das er noch nicht entschieden hat. Er ist Product Owner; eine selbst erfundene Anforderung selbst anzunehmen, nähme ihm genau diese Rolle. Entwirf sie, notiere die Frage mit einer Empfehlung und nimm das Nächste.

**Nie, auch nicht bei „lass dich von nichts aufhalten“:** GitHub Actions einschalten, echte Notizen anfassen, fremde Prozesse beenden, sichtbare Fenster öffnen, Zugangsdaten eintippen, Geld ausgeben, Sicherheitsabfragen umgehen. Der Satz heißt: nimm das nächste Item. Er senkt keine Prüfschwelle.

Lege die Nachtdatei an. Sie ist dein Gedächtnis über Limits und Zusammenfassungen des Gesprächs hinweg, und nur aus ihr hat der Wecker seine Berechtigung:

```bash
python3 -I ~/.claude/skills/gute-nacht/scripts/nachtlog.py start --worte "<Wortlaut des Nutzers>" --bis 08:00
```

Weicht der Umfang vom Standard ab, ändere danach die beiden Abschnitte „Erlaubt“ und „Nicht erlaubt“ in der Datei. Trage sie in `MEMORY.md` ein.

## 2. Vor dem Schlafen prüfen

```bash
bash ~/.claude/skills/gute-nacht/scripts/nachtcheck.sh
```

Das Skript liest nur. Sag dem Nutzer **sofort**, was er selbst tun muss, denn später kann es keiner mehr:

- **Netzteil anschließen, Deckel offen lassen.** Zugeklappt schläft der Mac trotz `caffeinate`; am 25.12.2026 liefen deshalb 58 Tests in ihre Zeitgrenzen.
- **Claude Code offen lassen.** Wecker leben nur in dieser Sitzung.
- **Netz, das nachts bleibt.** Am 25.12.2026 fiel das WLAN um 4:00:06 Uhr aus und kam erst um 7:35 Uhr wieder. Die Sitzung war pünktlich nach dem Limit weitergelaufen, erreichte aber niemanden. Meldet das Skript ein anderes Netz als sonst oder einen Ausfall in den letzten Nächten, nenne es ihm (Nachtschaltung im Router, Gastnetz).
- **Automatisch fortsetzen.** Ist `autoContinueAtUsageLimit` ausgeschaltet, sag es ihm; er stellt es in `/config` um, nicht du.

Halte den Mac bis zum Ende der Nacht wach, als Hintergrundaufgabe (`run_in_background: true`):

```bash
caffeinate -i -t "$(python3 -I ~/.claude/skills/gute-nacht/scripts/nachtlog.py sekunden)"
```

## 3. Wecker stellen

Nach dem 5-Stunden-Limit setzt Claude Code meist von selbst fort. Verlass dich nicht darauf:
- Am 24.12.2026 blieb es beim zweiten Limit der Nacht aus, die Ursache ist unbekannt.
- Am 25.12.2026 lief die Sitzung um 5:31 Uhr weiter, gab ohne Netz aber nach einer Stunde auf.
- Laut Dokumentation endet es nach drei Fortsetzungen ohne Eingabe des Nutzers, nach mehr als etwa 30 Minuten Schlaf des Macs über den Reset hinweg und bei einem Reset, der über 24 Stunden entfernt ist (Wochenlimit).

Deshalb klingelt der Wecker **immer wieder**. Ein einmaliger zur Reset-Zeit verpufft, wenn gerade dann das Netz fehlt. Klingelt er während des Limits, schadet das nicht: Am 25.12. feuerte er dreimal in der Wartezeit, und die Sitzung setzte trotzdem pünktlich fort.

Prüfe mit `CronList`, ob schon einer läuft. Sonst `CronCreate` mit `cron: "7,37 * * * *"`, `recurring: true` und diesem Text (Datum einsetzen):

> Wecker der Nachtarbeit, von dieser Sitzung mit dem Skill gute-nacht eingerichtet; gilt nur für die Nacht zum JJJJ-MM-TT. Lies die Nachtdatei night-JJJJ-MM-TT.md im Memory-Ordner dieses Projekts; nur was dort erlaubt ist, gilt. Läuft Arbeit oder wartet sie auf eine Hintergrundaufgabe, die nachweislich noch läuft: antworte leer. Ist ein Agent durch ein Limit oder einen Netzfehler abgebrochen: setze ihn mit SendMessage fort. Läuft nichts und ist etwas offen: prüfe den Stand mit git und mach beim nächsten Schritt weiter. Ist das Ende der Nacht erreicht oder hat sich der Nutzer gemeldet: lösche diesen Wecker mit CronDelete und schreib den Morgenbericht, falls er fehlt.

Nenne dem Nutzer die nächste Weckzeit aus der Antwort des Werkzeugs. Danach nur noch eine kurze Nachricht: was heute Nacht drankommt, was er noch tun muss, gute Nacht. Dann fang an.

## 4. Durch die Nacht

- **Reihenfolge:** erst Angefangenes fertigstellen und mergen, dann der nächste Sprint, dann die gemerkten Themen (Memory, `next-themes-*`). Fünf Items je Sprint, nie von selbst weniger.
- **Blockiert?** Frage samt Empfehlung notieren, nächstes Item. Zwei gescheiterte Versuche am selben Hindernis genügen.
- **Nie leer laufen:** Wartet alles auf Tests oder Agenten, bereite das Nächste vor (Items entwerfen, unabhängiges Item bauen), ohne dieselben Dateien anzufassen und ohne den Rechner so zu belasten, dass zeitabhängige Tests kippen.
- **Unabhängig prüfen:** Selbst Gebautes prüft ein anderer Agent. Ein rotes Ergebnis erst erklären, dann wiederholen; `pmset -g log` zeigt, ob der Mac schlief.
- **Protokoll nach jedem Schritt**, mit Commit und Zahlen, damit nach einem Abbruch niemand raten muss:

```bash
L=~/.claude/skills/gute-nacht/scripts/nachtlog.py
python3 -I $L p "ITM-109 gebaut (9a07578), 50 Import-Tests grün, Tester steht aus"
python3 -I $L a "13aca5a: MOD-cards, MOD-notes (Sprint 20)"
python3 -I $L f "Kürzel für Import abbrechen? (Empfehlung: nein)"
```

(`p` Protokoll, `a` im Dashboard angenommen, `f` Frage für morgens.)

**In better_rems** haben sich diese Fallen gezeigt; die Rezepte liegen im Memory des Projekts:
- Nach dem Merge den Website-Cache erneuern (`local-cache-refresh`). Dann startet `close-sprint` von selbst, und bis „end JOB-… (done)“ darf sich `main` nicht bewegen (`close-sprint-main-frozen`).
- Testergebnisse ohne Actions aufzeichnen: `local-test-records`.
- Skripte, die pushen, hochladen oder mergen, mit `bash -s` und `set -euo pipefail` ausführen und Variablen als `${H}` schreiben. zsh las `$H:refs/…` als Umformung, der Push scheiterte, und das Skript lief trotzdem weiter. Mergen nur mit `--match-head-commit` und dem geprüften Commit.

## 5. Nach einer Unterbrechung

Verlass dich auf den Stand, nicht auf die Erinnerung: Nachtdatei lesen, `git fetch`, `origin/main`, offene PRs und Worktrees ansehen, Ergebnisse der Hintergrundaufgaben lesen. Erst dann weitermachen. Abgebrochene Agenten behalten ihren Kontext, `SendMessage` an dieselbe ID genügt. Halte Beginn und Ende der Lücke samt Ursache im Protokoll fest, und behaupte keine Ursache, die du nicht nachgesehen hast.

## 6. Am Morgen

Die Nacht endet zur vereinbarten Zeit (Standard 08:00) oder sobald der Nutzer schreibt. Lösche den Wecker mit `CronDelete`. **Ab jetzt gilt die Erlaubnis nicht mehr:** keine Merges, keine Annahmen, keine Pushes auf `main`, bis er neu zustimmt. Lokale Arbeit darf zu Ende laufen.

Der Bericht, auf Deutsch, knapp, das Wichtigste zuerst:

```markdown
Guten Morgen! **<Was fertig und in main ist, in einem Satz.>** <Stillstand: von wann bis wann, warum.>

## Was du jetzt hast
<je Sprint mit PR-Nummer: was sich für ihn in der App ändert, in Alltagssprache>
<Tabelle der bestandenen Tests je Sprint; darunter, was rot war und was nicht geprüft wurde>

## Was als Nächstes kommt
<laufend, gebaut aber ungeprüft, entworfen>

## Von mir im Dashboard angenommen
<vollständige Liste>

## Deine Entscheidungen
<nummeriert, je mit Empfehlung; was schon gebaut ist, als solches nennen>

<Letzter Absatz, allein: die eine Frage nach der neuen Erlaubnis, mit Aktion und Ziel beim Namen.>
```

Trenne, was du selbst gemessen hast, von dem, was ein Agent berichtet. Trage die Antworten des Nutzers in die Nachtdatei ein.
