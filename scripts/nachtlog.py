#!/usr/bin/env python3
"""Nachtdatei im Memory-Ordner des Projekts anlegen und fortschreiben.

nachtlog.py start --worte "..." [--bis 08:00]   legt night-JJJJ-MM-TT.md an (Datum des Morgens)
nachtlog.py p|a|f "Text"                        Protokoll | angenommene Seite | Frage
nachtlog.py pfad | sekunden                     Pfad der Nachtdatei | Sekunden bis zum Ende der Nacht

Das Projekt ist der Git-Hauptordner des aktuellen Verzeichnisses. --memory ORDNER überschreibt ihn.
"""
import argparse, datetime as dt, pathlib, re, subprocess, sys

HEADS = {'p': '## Protokoll', 'a': '## Im Dashboard angenommen', 'f': '## Fragen für den Morgen'}
TEMPLATE = """---
name: night-{day}
description: Nachtarbeit zum {day}, Erlaubnis des Nutzers und Protokoll für den Morgenbericht
metadata:
  type: project
---

Der Nutzer schläft. Seine Worte ({now}): „{words}“
Ende der Nacht: {end}

## Erlaubt (nur diese Nacht)
- Sprints fertigstellen und weitere beginnen, je fünf Items
- Sprint-Branches und Testergebnisse pushen, Sprint-PR anlegen
- Sprint-PR in `main` mergen, NUR wenn alle Tester zustimmen und alle Suiten auf dem Endstand grün sind
- Sprints auf `main` beenden und anlegen
- im Dashboard annehmen, was Gebautes oder schon Entschiedenes beschreibt; jede Seite unten auflisten

## Nicht erlaubt
- neue Anforderungen, neue Anwendungsfälle, unentschiedenes Verhalten annehmen (nur entwerfen und fragen)
- GitHub Actions einschalten, echte Notizen anfassen, fremde Prozesse beenden, sichtbare Fenster
- `main` ändern, solange close-sprint läuft

{p}

{a}

{f}
"""


def memory(override):
    if override:
        return pathlib.Path(override)
    out = subprocess.run(['git', 'rev-parse', '--path-format=absolute', '--git-common-dir'],
                         capture_output=True, text=True)
    root = pathlib.Path(out.stdout.strip()).parent if out.returncode == 0 else pathlib.Path.cwd()
    slug = re.sub(r'[^A-Za-z0-9]', '-', str(root))
    return pathlib.Path.home() / '.claude' / 'projects' / slug / 'memory'


def current(folder):
    """Die jüngste Nacht, deren Ende höchstens zwölf Stunden zurückliegt."""
    for f in sorted(folder.glob('night-*.md'), reverse=True):
        m = re.search(r'^Ende der Nacht: (\S+ \S+)$', f.read_text(encoding='utf-8'), re.M)
        if m:
            end = dt.datetime.strptime(m[1], '%Y-%m-%d %H:%M')
            if dt.datetime.now() - end < dt.timedelta(hours=12):
                return f, end
    sys.exit(f'Keine laufende Nacht in {folder}; zuerst „start“.')


def main():
    a = argparse.ArgumentParser()
    a.add_argument('what', choices=['start', 'p', 'a', 'f', 'pfad', 'sekunden'])
    a.add_argument('text', nargs='?')
    a.add_argument('--worte')
    a.add_argument('--bis', default='08:00')
    a.add_argument('--memory')
    o = a.parse_args()
    folder, now = memory(o.memory), dt.datetime.now()

    if o.what == 'start':
        if not o.worte:
            sys.exit('--worte fehlt: der Wortlaut des Nutzers ist die Grundlage der Erlaubnis.')
        t = dt.datetime.strptime(o.bis, '%H:%M').time()
        end = dt.datetime.combine(now.date(), t)
        if end <= now:
            end += dt.timedelta(days=1)
        folder.mkdir(parents=True, exist_ok=True)
        f = folder / f'night-{end:%Y-%m-%d}.md'
        if f.exists():
            sys.exit(f'{f} gibt es schon; nichts überschrieben.')
        f.write_text(TEMPLATE.format(day=f'{end:%Y-%m-%d}', now=f'{now:%Y-%m-%d %H:%M}', words=o.worte,
                                     end=f'{end:%Y-%m-%d %H:%M}', **HEADS), encoding='utf-8')
        print(f)
        return

    f, end = current(folder)
    if o.what == 'pfad':
        print(f)
    elif o.what == 'sekunden':
        print(max(60, int((end - now).total_seconds())))
    else:
        if not o.text:
            sys.exit('Der Text fehlt.')
        s = f.read_text(encoding='utf-8')
        head = HEADS[o.what]
        if head not in s:
            sys.exit(f'Abschnitt „{head}“ fehlt in {f}.')
        before, after = s.split(head, 1)
        body, sep, rest = after.partition('\n## ')
        stamp = f'{now:%H:%M} ' if o.what == 'p' else ''
        f.write_text(before + head + '\n' + (body.strip() + '\n' if body.strip() else '') +
                     f'- {stamp}{o.text}\n' + ('\n## ' + rest if sep else ''), encoding='utf-8')


main()
