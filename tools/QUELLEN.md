# Quellen für baue_daten.py und baue_griechisch_arabisch.py

In einen gemeinsamen Ordner legen (Ordnername = Spalte 1):

| Ordner | Herkunft | Stand | Lizenz |
| --- | --- | --- | --- |
| `latlit` | https://github.com/PerseusDL/canonical-latinLit | 2a82ab8 | CC BY-SA 4.0 |
| `agldt` | https://github.com/PerseusDL/treebank_data | bf4334f | CC BY-SA 3.0 US |
| `perseus-lexica` | https://github.com/PerseusDL/lexica | 1c34cdf | CC BY-SA 4.0 |
| `wb` | https://github.com/pharos-alexandria/wb (Georges) | c612012 | Werk gemeinfrei; Fassung ohne Lizenzangabe |
| `morphhb` | https://github.com/openscriptures/morphhb | db6c5c9 | Text gemeinfrei, Annotation CC BY 4.0 |
| `rbt-data/x` | https://github.com/matt1260/rbt-hebrew-lexicons, Release 2.0.0, jsonl | 2.0.0 | CC BY 4.0 |
| `ssb` | https://github.com/shoptrackersupport/scripture-seek-bibles (Textbibel, nach eBible.org) | e204c65 | gemeinfrei |
| `grc/il.grc2.xml` | https://github.com/PerseusDL/canonical-greekLit (tlg0012.tlg001.perseus-grc2) | Dez. 2026 | CC BY-SA 4.0 |
| `ar/qm` | https://github.com/mustafa0x/quran-morphology, abgeleitet von https://corpus.quran.com (Quranic Arabic Corpus 0.4, © Kais Dukes) | Dez. 2026 | GNU-Lizenz; Nennung und Link verlangt |
| `lane` | https://github.com/laneslexicon/lexicon_xml (nach Perseus) | Dez. 2026 | Werk gemeinfrei; Nennung verlangt |

Pape kommt als eigene JSON-Datei (zweites Argument), Werk gemeinfrei.

`voss_ilias_6_466.txt`: von https://projekt-gutenberg.org/authors/homer/books/ilias/chapter/20. `rueckert_24_35.txt`: von https://de.wikipedia.org/wiki/Lichtvers (Zeichensetzung dort modernisiert). `griechisch_lemmata.tsv`, `arabisch_lemmata.tsv`: Grundform, Stichwörter der Wörterbücher, Kurzbedeutung.
`voss_met_1_548.txt`: von https://www.textlog.de/35322.html übernommen.

Abgeleitete Daten stehen unter der Lizenz ihrer Quelle.

## Bibel (`baue_bibel.py`, danach laufen lassen: es ergänzt `lexikon/grc.json` und `lexikon/la.json`)

| Ordner | Herkunft | Lizenz |
| --- | --- | --- |
| `swete` | https://github.com/eliranwong/LXX-Swete-1930 (Septuaginta, hg. von H. B. Swete) | Werk gemeinfrei; Fassung GPL 3 |
| `seven1m_open-bibles` | https://github.com/seven1m/open-bibles (Clementina, Douay-Rheims 1899) | gemeinfrei |
| nur zum Vergleich | https://github.com/proiel/proiel-treebank | CC BY-NC-SA 3.0 US |

`genesis_1_1.tsv`: Wort für Wort Grundform, Bestimmung und Kurzbedeutung, einmalig von KI erstellt. Alle Formen, die im Neuen Testament der PROIEL-Baumbank vorkommen, sind dort ebenso bestimmt; nicht belegt sind dort ἀόρατος und ἀκατασκεύαστος in dieser Form, ἐπεφέρετο, διεχώρισεν und appellavit.
Nicht verwendet: die Septuaginta nach Rahlfs (CATSS), weil sie nur gegen eine Nutzererklärung abgegeben wird.

## Neues Testament (`nt/`: erst `pruefe.py`, dann `baue_nt.py`; die Ordnerpfade stehen oben in den Dateien)

| Ordner | Herkunft | Lizenz |
| --- | --- | --- |
| `sbl` | https://github.com/LogosBible/SBLGNT | CC BY 4.0 |
| `morphgnt_sblgnt` | https://github.com/morphgnt/sblgnt | Annotation CC BY-SA 3.0 |
| `proiel_proiel-treebank` | https://github.com/proiel/proiel-treebank | CC BY-NC-SA 3.0 US |
| `seven1m_open-bibles` | https://github.com/seven1m/open-bibles (Clementina, Luther 1912, King James, Douay-Rheims) | gemeinfrei |
| `ebc`, `tkw.txt` | https://github.com/BibleNLP/ebible (Textbibel von Kautzsch und Weizsäcker, nach eBible.org) | gemeinfrei |
| `as` | https://github.com/translatable-exegetical-tools/Abbott-Smith | gemeinfrei |

`nt_grc.txt`, `nt_la.txt`: Kurzbedeutungen der Grundformen mit mindestens zehn Vorkommen, einmalig von KI erstellt. `pruefe.py` behält nur Bedeutungen, die in Pape, Georges oder Preuschen stehen (Namen: Textbibel, Luther).
Preuschens Taschenwörterbuch (8. Aufl. 2005) ist geschützt. Es diente nur zum Nachschlagen; Text und Auszüge gehören nicht in dieses Repository.

## Bilder zum Neuen Testament (`bilder/nt/`, Nachweise je Bild in `data/nt-bilder.json`)

- Griechisch: The Walters Art Museum, W.522, W.531, W.533 (Digitalisate CC BY-NC-SA 3.0); Pfingstmosaik Hosios Loukas (Wikimedia Commons, gemeinfrei). 2. Korinther und 1. Timotheus: Miniatur fehlt in W.533, Feld bleibt leer.
- Lateinisch: Glasfenster in Chartres (Vladimir Renard, Micheletb: CC BY-SA 4.0; Michelet-密是力: gemeinfrei) und Ravensburg (Andreas Praefcke, gemeinfrei). Szenen nach Painton Cowen, therosewindow.com.
- Offenbarung: Bamberger Apokalypse, Staatsbibliothek Bamberg, Msc.Bibl.140, über bavarikon (Public Domain Mark).
- Bearbeitung: beschnitten und verkleinert; Scheiben des Paulusfensters entzerrt und meist aufgehellt. Die bearbeiteten Bilder stehen unter der Lizenz ihrer Vorlage.

## Altes Testament (`at/`: erst `lasla.py`, dann `baue_at.py`; bisher Exodus 3; nutzt die Bausteine aus `nt/`)

| Quelle | Herkunft | Lizenz |
| --- | --- | --- |
| Hebräisch: Text, Grundformen, Bestimmungen | https://github.com/openscriptures/morphhb | Text gemeinfrei, Annotation CC BY 4.0 |
| Griechisch: Text | https://github.com/eliranwong/LXX-Swete-1930 | Werk gemeinfrei; Fassung GPL 3 |
| Griechisch: belegte Bestimmungen | https://github.com/morphgnt/sblgnt | CC BY-SA 3.0 |
| Latein: Text | https://github.com/seven1m/open-bibles (Clementina) | gemeinfrei |
| Latein: Auswahl | https://github.com/PonteIneptique/latin-lasla-models, Fassung 0.0.6 | MPL 2.0 |
| Latein: Formenlexikon (Whitaker, Words) | https://github.com/calebstickney/biblia | CC BY-SA 4.0 |
| Latein: belegte Formen | https://github.com/proiel/proiel-treebank | CC BY-NC-SA 3.0 US |
| Brenton 1851 | https://github.com/BibleNLP/ebible | gemeinfrei |

Status am Wort: `X` laut Formenlexikon eindeutig, `M` maschinell ausgewählt und von Lexikon oder Baumbank zugelassen, `F` mehrere Formen, nicht entschieden, `E` aus dem Neuen Testament übernommen, `N` unflektierter Name, `V` Form fehlt im Lexikon, `S` hebräische Endung.
Probe am Neuen Testament (Markus, Römer, Lukas 1–8): Das Modell stimmt bei 97,4 % von 22.343 Wörtern in Kasus, Zahl und Verbform mit PROIEL überein; es ist unter anderem an diesem Text geschult, der Wert ist also günstig. Beim Gegenlesen von Exodus 3 wurden drei Stellen berichtigt oder offengelassen (`LKORR`, `LOFFEN`).
Nicht verwendet: QuantForgeSoftware/lxx (Morpheus). Dort steht je Wort nur die erste denkbare Form, oft die falsche.
