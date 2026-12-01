#!/usr/bin/env python3
"""Build a story film from a story file: caption timings, captions, and the music bed.

Usage:
  python3 build-film.py STORY.txt FILM.html MUSIC_SOURCE.mp3 OUT_DIR

STORY.txt has one line per beat:  <beat id>|<caption 1>/<caption 2>/...
  - the beat ids must match the scene ids in FILM.html (kit `scene('<id>', ...)`)
  - each caption is one short spoken-style sentence; the film shows it at the bottom of the
    stage, and the scene's animation keys off its start time (c[0], c[1], ...)

What it does:
  1. Paces every caption for reading: max(1.8 s, 0.9 s + 0.31 s per word), 0.5 s lead per beat,
     1.3 s tail, 3.6 s tail on the last beat (the end card holds).
  2. Writes `const TIMING = [...]` and `const LINES = [...]` into OUT_DIR/<FILM name>, replacing
     the lines that start with those names in FILM.html.
  3. Cuts the music to the film's length (1.5 s fade in, 5 s fade out, loudnorm -18 LUFS) and
     writes OUT_DIR/music.mp3. The artifact host serves .mp3, not .m4a.
"""
import json, os, re, subprocess, sys

story, film, music, out = sys.argv[1:5]
os.makedirs(out, exist_ok=True)

LEAD, TAIL, END_TAIL = 0.5, 1.3, 3.6
beats, lines, t = [], [], 0.0
rows = [l.rstrip('\n') for l in open(story, encoding='utf-8') if l.strip()]
for n, row in enumerate(rows):
    bid, txt = row.split('|', 1)
    caps = [c.strip() for c in txt.split('/') if c.strip()]
    start, cues = t, []
    t += LEAD
    for c in caps:
        cues.append(round(t - start, 2))
        t += max(1.8, 0.9 + 0.31 * len(c.split()))
    t += END_TAIL if n == len(rows) - 1 else TAIL
    beats.append({'id': bid, 'start': round(start, 2), 'dur': round(t - start, 2), 'cues': cues})
    lines.append(caps)
total = round(t, 2)

html = open(film, encoding='utf-8').read()
html, a = re.subn(r'^const TIMING = .*;$', 'const TIMING = ' + json.dumps(beats) + ';', html, count=1, flags=re.M)
html, b = re.subn(r'^const LINES = .*;$', 'const LINES = ' + json.dumps(lines, ensure_ascii=False) + ';', html, count=1, flags=re.M)
if a != 1 or b != 1:
    sys.exit('FILM.html must have one line starting "const TIMING =" and one starting "const LINES ="')
open(os.path.join(out, os.path.basename(film)), 'w', encoding='utf-8').write(html)

subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', music, '-t', f'{total:.2f}',
                '-af', f'afade=t=in:d=1.5,afade=t=out:st={max(0, total - 5):.2f}:d=5,loudnorm=I=-18:TP=-1.5',
                '-ar', '44100', '-c:a', 'libmp3lame', '-b:a', '128k', os.path.join(out, 'music.mp3')], check=True)

print(f'total {total}s, {len(beats)} beats')
for bt in beats:
    print(f"  {bt['id']:<10} {bt['dur']:>6}s  cues {bt['cues']}")
