# Rigidus

Baut kurze Reels: ein römischer Legionär, der am Alltag verzweifelt und keine Miene verzieht.

## Regeln der Serie
- Immer derselbe Mann, dieselbe Rüstung, dieselbe Schrift
- Bild todernst, Text banal, der Gag nach spätestens drei Sekunden
- Schluss immer: „Rigidus tolerat. Rigidus erträgt es.“ und drei Trommelschläge
- Nur ein Spruch pro Reel, deutscher Text groß und klar, wenig Filmkorn
- Beim Hochladen die KI-Kennzeichnung einschalten

## Dateien
- `look.py`: Farben, Rauch, Glut, Kamera, Schrift
- `musik.py`: Instrumente, Schläge, Schritte, Papier
- `reel_einkauf.py`, `ton_einkauf.py`: das Reel „Einkauf“ als Vorlage
- `bauen.sh`: baut alles zusammen

## Voraussetzungen
`ffmpeg`, `fluidsynth`, `fluid-soundfont-gm` und in Python `numpy scipy opencv-python-headless pillow mido`

Bilder, Videos und Stimme gehören nach `material/` und werden nicht hochgeladen.
Schriften: Cinzel und Alegreya (SIL Open Font License). Instrumente: FluidR3 (MIT).
