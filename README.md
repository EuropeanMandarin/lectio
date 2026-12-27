# Lectio

Web-App (PWA), um klassische Sprachen an Originaltexten zu lesen. Kein Bauschritt, keine Fremdbibliotheken: Der Ordner wird so veröffentlicht, wie er ist.

## Aufbau

| Teil | Ort |
| --- | --- |
| Sprachpaket (Schreibrichtung, Lesehilfen, Wörterbuch) | `data/sprachen.json` |
| Texte | `data/texte.json` (Liste; `form` wählt das Zeichen: rolle, tora, buch; gleiche `gruppe` = Fassungen desselben Textes mit gleichen `ref`), `data/texte/*.json` |
| Wörterbuchartikel | `data/lexikon/*.json`, Angaben zu den Werken in `data/woerterbuecher.json` |
| Neues Testament | `data/nt/`, erzeugt mit `tools/nt/baue_nt.py`: `buecher.json`; `grc.json`, `la.json` (Grundformen mit Kurzbedeutung und Beleg, Bestimmungen); `grc/`, `la/` je Kapitel; `ue/` Übersetzungen je Kapitel in ihrer eigenen Zählung; `lex/` Wörterbuchartikel, 60 Grundformen je Datei. Bei Änderungen `NT` in `sw.js` und `NTC` in `app.js` erhöhen |
| Bilder zum Neuen Testament | `bilder/nt/` (`k-…` = Vorschau), Nachweise in `data/nt-bilder.json`: `grc` und `la` je Buch, `rev` je Kapitel der Offenbarung; Zuschnitte in `tools/nt/baue_bilder.py` |
| Altes Testament (bisher Exodus 3) | `data/at/`, gleich aufgebaut wie `data/nt/`; Skripte in `tools/at/` |
| Bibelübersetzungen | Angaben in `data/uebersetzungen.json`; in Texten je Abschnitt unter `ueb` |
| Bilder | `bilder/`, Nachweise in `data/bilder.json`, Zuschnitt mit `tools/baue_bilder.py` , `tools/baue_naro.py`, `tools/baue_griechenland.py`, `tools/baue_pella.py` und `tools/baue_samarkand.py`, ruhige Gründe mit `tools/baue_grund.py` |
| Räume | je Sprache in `data/sprachen.json` unter `raum`: Grund und Bilder für `tag` und `nacht`, `hell` dimmt die Bilder, `frei` steht für Bilder, die durch eigene Transparenz auslaufen, `breite` ist ihre Breite (Bildschirm, Telefon), `farben` ersetzt Farben der Oberfläche, `kraft` ist die Deckkraft des Grundes auf Startseite und beim Lesen; ohne eigenen Raum gilt der des Lateinischen |
| Lernstand | nur im Browser (`localStorage`, Schlüssel `lectio`), nie im Repository |

Ein Wort besteht aus Teilen `p`. Jeder Teil hat Form `f`, Grundform `l`, Bestimmungen `m`, Bedeutung `g`, Herkunft `s` (`a` = annotierte Quelle, `b` = von uns berichtigt) und wahlweise einen Vermerk `n`.

## Regeln

- Jeder Text nennt Quelle und Lizenz.
- `pointe` und `bild` bleiben `null`, solange es keinen Beleg gibt. Pointen werden nie von KI verfasst.
- Vergleichsübersetzungen (`ue` je Abschnitt) stammen immer von einem namentlich genannten Übersetzer, nie von KI. Gibt es keine freie, fehlt der Knopf.
- Kurzbedeutungen sind als KI-erstellt gekennzeichnet und im Wörterbuch nachgeschlagen.
- Lässt sich eine Kurzbedeutung nicht im Wörterbuch belegen, entfällt sie.
- Uni-Material, Essays und Schlüssel gehören nicht in dieses öffentliche Repository.

## Ändern

`tools/baue_daten.py` (Latein, Hebräisch) und `tools/baue_griechisch_arabisch.py` erzeugen `data/lexikon` und `data/texte` aus den Quellen (siehe `tools/QUELLEN.md`). Bei jeder Änderung `VERSION` in `sw.js` erhöhen, sonst behalten Geräte die alte Fassung.
