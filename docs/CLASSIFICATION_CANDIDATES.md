# Klassifikationskandidaten lokal suchen

Das Werkzeug sucht **vorhandener Fakt/Auflage → mögliche Klassen**. Es gibt dem
prüfenden LLM vollständigen Kontext und eine begrenzte Liste je System. Es ändert
keine Fachdaten, Assertions, globalen Definitionen oder Browserdateien. Ein Treffer
ist weder eine Zuordnung noch ein Nachweis einer positiven Bewirtschaftungspflicht.

Einstieg: `python -B -m tools.classification_candidates --help` im Projektordner.
Die CLI benötigt Python 3.10 oder neuer. Die tatsächlichen Prüfungen erfolgten mit
Python 3.12 auf Linux; andere Plattformen sind im Evaluationsbericht abgegrenzt.

## 1. Einmalige explizite Vorbereitung

Die **lexikalische Standardsuche** benötigt nur die Python-Standardbibliothek.
Für die gründliche JRC-Quellenvorbereitung einmalig PyMuPDF installieren und die
Tabellen aus dem mitgelieferten Original gewinnen:

```sh
python -m pip install pymupdf==1.26.6
python -B -m tools.extract_candidate_definitions --output var/classification-candidates/jrc-definitions.json
```

Nur für die optionalen Embedding-/Kombinationsmodi folgen diese weiteren Schritte,
vorzugsweise in einer eigenen virtuellen Python-Umgebung:

```sh
python -m pip install -r requirements-classification-candidates.txt
python -B -m tools.classification_candidates prepare-model --download
python -B -m tools.classification_candidates prepare-index
```

Von den Werkzeugbefehlen greift nur `prepare-model --download` auf das Netz zu.
Es lädt zwei öffentliche
Dateien einer fest gepinnten Revision von `intfloat/multilingual-e5-small`, prüft
Größe und SHA-256 und verwendet keine Modell-API. Es überträgt keine Projekttexte,
benötigt keinen API-Schlüssel und erzeugt keine API-Kosten. Modell und Tokenizer
umfassen zusammen 135.429.554 Bytes. Abhängigkeiten kommen zusätzlich hinzu.

`extract_candidate_definitions` liest ausschließlich das bereits registrierte
JRC-Original-PDF. Es erzeugt aus dessen Tabellen einen lokalen Definitionsbestand
mit Seiten, Zellgeometrien und Prüfsummen. Sieben belegte Bildzeilen aus dem
Original werden über ein kleines, gesondert nachvollziehbares Transkript ergänzt.
Unaufgelöste Überschriften, fehlende Klassen oder unbekannte Bilder in den
Tabellen führen zum Abbruch. PyMuPDF wird für diesen Vorbereitungsschritt und
optional für PDF-Prüfkontext benötigt, nicht für reguläre Suche.

Ohne diesen Vorbereitungsschritt bleibt die Wortsuche mit den gespeicherten
JRC-Definitionsauszügen nutzbar. Die Ausgabe kennzeichnet sie als `source_excerpt`
und nennt die fehlende Vorbereitung. Die dokumentierte Evaluation verwendet die
vorbereiteten Originaltabellen; ihre Werte gelten nicht für den Auszugsmodus.

Ohne `--download` prüft `prepare-model` ausschließlich lokale Dateien. Ein fehlendes
oder beschädigtes Modell beendet den Befehl mit Exitcode 2 und Anleitung. Es gibt
keinen stillen Download und keinen stillen Wechsel zur Wortsuche.

Standardpfade:

| Inhalt | Pfad unter dem Projekt |
|---|---|
| Abgeleitete JRC-Tabellendefinitionen | `var/classification-candidates/jrc-definitions.json` |
| Gepinnte Modelldateien | `var/classification-candidates/model/` |
| Klassenvektoren und Manifest | `var/classification-candidates/cache/` |

`var/` ist bereits durch das Projekt ignoriert. Modellgewichte und erzeugte
Vollbestands-Caches gehören nicht in einen SCE-Patch. Alternativ sind bei allen
Befehlen `--model-dir PFAD` und `--cache-dir PFAD` möglich. `--root PFAD` bezeichnet
einen anderen aktuellen Projektstand; eine Git-Historie ist nicht erforderlich.

## 2. Lokal suchen

```sh
python -B -m tools.classification_candidates search \
  --fact fact-he-d-1-b-fertiliser-solid-manure-2026 \
  --system jrc --top-k 5 > kandidaten.json
```

Der Standard ist die Wortsuche (`--backend lexical`): Die zurückgehaltenen
Referenzfälle bestätigten keinen zusätzlichen Nutzen der getesteten Embeddings.
Bei Bedarf sind die tatsächlich ausgeführten lokalen Alternativen ausdrücklich
wählbar. `--backend embedding` verwendet nur Kosinusähnlichkeit.
Die kombinierte Suche (`--backend hybrid`) nimmt je System
abwechselnd einen Treffer aus der semantischen und der lexikalischen Rangliste,
beginnend mit der semantischen Liste, und überspringt Duplikate. Die Kombination
verwendet keine nachträgliche Modellbewertung und keine erlernten Gewichtungen.

Reguläre Suche und Indexvorbereitung
arbeiten vollständig lokal. JSON steht auf stdout, die knappe Übersicht auf
stderr. Mit `--format text` erscheint nur die Übersicht auf stdout; für eine
begründete LLM-Prüfung ist die vollständige JSON-Ausgabe vorgesehen.

```sh
python -B -m tools.classification_candidates search \
  --requirement req-he-d-1-annual-use-2026 \
  --system jrc --system capri --top-k 10 --format text
```

`--fact` und `--requirement` sind wiederholbar und erlauben einen gezielten
Stapellauf. Ohne Systemauswahl werden JRC und CAPRI getrennt durchsucht. Zusätzlich
sind `jrc_csp` und `eurostat_animals` auswählbar. Der Standard beträgt zehn Treffer
**je System**, nicht insgesamt; höhere Scores eines Systems verdrängen keine
Kandidaten eines anderen Systems. `--top-k` erlaubt 1–50.

Eine Auflagen-ID erzeugt eine Suchanfrage je vorhandenem Fakt. Eine Auflage ohne
Fakten erzeugt exakte Textfenster. Standardmäßig werden zehn Suchpakete ausgegeben;
`--limit 1..200` und `--offset N` steuern die Seitenauswahl. Die Ausgabe nennt die
Gesamtzahl und verbleibende Anfragen. Es gibt keinen unbeabsichtigten Vollscan.

Mehrdeutige Fakt-IDs werden abgewiesen. Die Fehlermeldung nennt die eindeutigen
Formen `AUFLAGEN-ID/FAKT-ID`, die ebenfalls an `--fact` übergeben werden können.
Überholte Auflagen werden nicht still durch aktuelle Nachfolger ersetzt.

Für noch nicht strukturierte Texte:

```sh
python -B -m tools.classification_candidates search \
  --text-file auflage.txt --system jrc --backend lexical
python -B -m tools.classification_candidates search \
  --text 'Düngung ist verboten, ausgenommen Festmist.' --system jrc
```

Textdateien werden ausdrücklich als UTF-8 gelesen. Lange unstrukturierte Texte
werden nur für die Suche in Fenster bis 700 Unicode-Zeichen aufgeteilt, bevorzugt
an Zeilenumbrüchen, Semikola oder Leerraum. Jedes Fenster enthält seine exakten
`start`/`end`-Positionen und den unveränderten Ausschnitt; der vollständige Text
bleibt erhalten. Das Werkzeug behauptet keine fachliche Aufteilung und leitet
aus unstrukturiertem Text keine neue Modalität ab. Bei teilweise strukturierten
Auflagen kann der vollständige Text über `--text-file` separat untersucht werden.

## 3. Was das Prüfpaket enthält

Jedes Paket zeigt Suchtext, Fakt-/Auflagen-ID, JSON-Pointer, Textfingerabdruck und
verwendete Originalausschnitte. Die Suche verwendet ausgesuchte Faktfelder und
kurze Belegtexte; sie übernimmt keine Bestandsassertions, deren Begründungen oder
Reviewnotizen. Überlange Belegtexte werden nicht als undifferenzierter Suchtext
verwendet; entsprechende Auslassungen stehen unter `origin.search_omissions`.

Der Prüfkontext enthält dennoch den vollständigen Fakt, die unveränderte Auflage,
sämtliche Regelbäume, Ausnahmen, verknüpfte Fakten und Maßnahmen-/Variantenbezüge.
Er verwendet die produktiven Funktionen `review_packet`, `rule_context`,
`related_facts`, `fact_applies` und die Klassifikationskontextprojektion.
Negative, erlaubende oder ausnehmende Modalitäten unterdrücken keine Kandidaten.

`SourceContextReader` liefert gespeicherte Belege und überprüft lokale
PDF-Verfügbarkeit und Integrität. Mit `--pdf-context` werden zusätzlich lokale
Original-PDF-Zeilen gelesen; dafür ist optional PyMuPDF erforderlich. Gespeicherte
Annotationen und neu gelesene PDF-Zeilen bleiben getrennte Evidenzebenen.
Fehlende PDFs oder unklare Quellenbezüge stehen ausdrücklich in der Ausgabe.

Die Klassenliste enthält die qualifizierte Identität, System, offiziellen Code,
Labels, Definition beziehungsweise explizite Definitionslücke, Herkunft und
Version. Oberklassen und organisatorische Gruppen werden unterschieden. CAPRI
hat mehrfach denselben Kurzcode in unterschiedlichen Namensräumen; diese Klassen
werden nicht zusammengeführt. Gleichnamige Einträge und vorhandene fachliche
Abgrenzungen bleiben sichtbar. Die vollständige Quellenbehandlung steht im
Evaluationsbericht.

### Bestandszuordnung und Suchtreffer

`existing_assignments` ist zusätzlich eingeblendeter Kontext. Es enthält die
bestehenden Assertions mit `relation_to_query`, Herkunft und produktiv
projiziertem Kontext. Eine Zuordnung zu einem anderen Fakt derselben Auflage ist
keine Zuordnung zum abgefragten Fakt.

`systems[].candidates` enthält ausschließlich tatsächlich gefundene Treffer mit
Rang, Score und Suchherkunft. Ein unabhängig gefundener bereits zugeordneter
Treffer erhält `assignment_status: already_assigned_to_query`; neue Kandidaten
stehen zusätzlich unter `new_candidate_ids`. Bloß eingeblendeter Bestand zählt
bei der Evaluation niemals als Sucherfolg. Nachbarklassen werden nicht als
künstliche Treffer angehängt.

Im kombinierten Modus ist `score` die ursprüngliche Kosinusähnlichkeit, ausdrücklich
kein Mischscore. Die Reihenfolge folgt der abwechselnden Auswahl, nicht einem
Sortieren dieses Scores. `retrieval_origin.selected_by`, `component_ranks` und
`component_scores` zeigen, welcher Suchweg den Treffer einbrachte und wo er in
beiden Listen stand. Reine Wortsuche verwendet dagegen `score_type: bm25`.

### Fachliche Entscheidung bleibt offen

Die Ausgabe lässt `decision: null` und bietet ausdrücklich diese Ergebnisse:

- belegter Detailbezug mit bestimmter Modalität und Rolle;
- **keine passende Klasse gefunden**;
- ohne zusätzliche Belege nicht entscheidbar.

Prüffragen betreffen insbesondere Pflicht/Erlaubnis/Verbot/Ausnahme, Duldung oder
aktive Handlung, Teilfläche/Parzelle/Betrieb, Mistquelle oder tatsächliche
Tierhaltung und Naturschutzziel oder Bewirtschaftung. Eine modalitätsgebundene
Detailreferenz kann fachlich passen, obwohl sie kein positives Standardlabel
rechtfertigt. Die CLI schreibt auch nach einer Entscheidung keine Assertion.

Ein Kosinus- oder BM25-Score ist **keine Zuordnungswahrscheinlichkeit**. Der
Standard verwendet keinen fachlich unkalibrierten Scoregrenzwert. Optional
filtert `--min-score ZAHL` technisch; dann kann eine Liste leer sein. Auch eine
nichtleere Liste kann fachlich vollständig abzulehnen sein. Die Wortsuche liefert
ohne gemeinsame Tokens automatisch keine Kandidaten.
Bei kombinierter Suche wirkt der technische Cutoff auf die Kosinusähnlichkeit
beider Auswahllisten; er ist kein kalibrierter fachlicher Ablehnungstest.

## 4. Cache, Reproduzierbarkeit und Ressourcen

Der Cache enthält `vectors.npy` und ein UTF-8-Manifest. Identität und Reihenfolge
der Klassen, vollständiger Klasseninhalt, Suchtexte, Modellrevision und
Dateihashes, Vorverarbeitung, Dimension, Datentyp und Laufzeitversionen werden
geprüft. Auch geänderte Quellen- oder Oberklasseninformationen machen den Cache
ungültig. Fehlerhafte Vektoren, NaN, Nullvektoren und unpassende Dimensionen werden
abgewiesen. Nach einer Änderung ist `prepare-index` erneut auszuführen.

Die Standardausführung verwendet zwei CPU-Threads und acht Fenster pro Batch.
`--threads` und `--batch-size` sind ebenfalls Bestandteil der Cacheidentität und
müssen zwischen Vorbereitung und Suche übereinstimmen. Die konservative Bindung
verhindert, dass unterschiedliche Verarbeitungsbedingungen unbemerkt gemischt
werden. Auf unterschiedlichen Hardware-/Runtime-Versionen wird keine bitgenaue
Übereinstimmung versprochen.

E5 erhält `query: ` für Suchanfragen und `passage: ` für Klassen, auch bei
deutschen Texten. Maskiertes Mean-Pooling und L2-Normalisierung folgen dem
Modellvertrag. Lange Eingaben werden in überlappenden Fenstern mit 480 Bodytoken
und 64 Token Überlappung vollständig verarbeitet; die normalisierten
Fenstervektoren werden gemittelt und erneut normalisiert. Es gibt kein stilles
Abschneiden nach 512 Token. Die ursprünglichen Texte bleiben unverändert.

In den beiden Einzelranglisten werden gleiche Scores deterministisch nach
qualifizierter Klassen-ID sortiert; die kombinierte Auswahl behält diese Ordnung.
Die Rangbildung nutzt ungerundete Scores; die Ausgabe zeigt sechs Dezimalstellen.
JSON enthält keine wechselnden Zeitstempel. Derselbe Stand, dieselben Argumente
und dieselbe Runtime liefern reproduzierbare Ausgabe.

## 5. Evaluation wiederholen

```sh
python -B -m tools.evaluate_classification_candidates --split development > entwicklung.json
python -B -m tools.evaluate_classification_candidates --split holdout > holdout.json
python -B -m tools.evaluate_classification_candidates --lexical-only > wortsuche.json
```

`--model-dir`, `--cache-dir`, `--root`, `--threads` und `--batch-size` werden wie bei
der Suche unterstützt. Ein eigenes Prüfset ist über `--cases PFAD` möglich.
Erwartete Klassen stehen ausschließlich im Evaluator. Die Ausgabe enthält die
tatsächlich verwendeten Suchtexte, Ranglisten, Quellenprüfsummen sowie Makro-
Recall@5/@10 und Trefferquote bei mindestens einer akzeptablen Klasse. Negative
und nicht hinreichend primärbelegte Fälle werden separat ausgewiesen.

Die Zusammensetzung und Begründung des kleinen Prüfsets stehen in
[CLASSIFICATION_CANDIDATE_REFERENCE_CASES.md](CLASSIFICATION_CANDIDATE_REFERENCE_CASES.md),
tatsächliche Qualitätswerte, Befehle, Laufzeiten und Grenzen in
[CLASSIFICATION_CANDIDATES_EVALUATION.md](CLASSIFICATION_CANDIDATES_EVALUATION.md).

## Persistente Pruefliste

Die separate [Pruefliste](CANDIDATE_REVIEW_QUEUE.md) speichert Kandidaten und
begruendete Entscheidungen mit Inhaltsfingerabdruecken. `sync` erweitert die
Liste, `list` zeigt offene oder veraltete Faelle, `decide` protokolliert ein
Urteil. Kanonische Zuordnungen werden dabei nicht automatisch geaendert.

## VS-Code-Tasks fuer Embeddings

Unter `Tasks: Run Task` sind diese einzeln startbaren Schritte verfuegbar:

1. **Deja METT: Embedding-Pakete installieren** (explizite Netzinstallation).
2. **Deja METT: JRC-Klassendefinitionen vorbereiten** (lokales Original-PDF).
3. **Deja METT: Embedding-Modell herunterladen** (expliziter Download).
4. **Deja METT: Klassen-Embeddings berechnen** (lokal).
5. **Deja METT: Klassifikationskandidaten mit Embeddings suchen (Nachtlauf)**.

Die Embedding-Tasks verwenden `.venv-embeddings` mit Python 3.12; die
JRC-Quellenvorbereitung verwendet weiterhin `.venv`. Bereits vorbereitete Schritte
muessen nicht vor jedem Lauf erneut ausgefuehrt werden. Es gibt keine automatisch
verketteten Installationen oder Downloads. Paketinstallation und Modellbetrieb
setzen eine mit den gepinnten Abhaengigkeiten kompatible Python-Version voraus.
Der Embedding-Nachtlauf speichert Kandidaten in derselben SQLite-Pruefliste wie
die lexikalische Suche. Unveraenderte Suchanfragen derselben Konfiguration werden
uebersprungen. Er persistiert Klassenvektoren; Faktenvektoren werden bei der Suche
berechnet. Die lexikalische Suche bleibt der bisher evaluierte Standard.

### Gesamtlauf

**Deja METT: Gesamtlauf Embeddings und Textpruefung (inkl. Installation und Download)**
fuehrt die fuenf Embedding-Schritte und anschliessend **Lange Auflagentexte anzeigen**
in dieser Reihenfolge aus. Ein fehlgeschlagener Schritt stoppt die Kette.
Der Task beinhaltet ausdruecklich Paketinstallation und Modelldownload; er startet
nur auf manuellen Aufruf. VS Code fragt die gewuenschte Anzahl langer Texte ab.
Nach einem Abbruch laesst sich der Gesamtlauf erneut starten: Die Vorbereitung
wird erneut aufgerufen, die Kandidatensuche verwendet ihre gespeicherten
Fortschrittsmarker. Die Textlaengenpruefung ist davon unabhaengig und kann auch
allein ausgefuehrt werden. Fuer einen reinen Offline-Folgelauf die vorbereiteten
Berechnungs-/Such-Tasks direkt verwenden.

### Python-Version unter Windows

Die gepinnte ONNX Runtime 1.23.2 ist mit der hier verwendeten Python-3.14-Umgebung
nicht installierbar. Daher nutzen die Embedding-Tasks die separate, ignorierte
`.venv-embeddings` mit Python 3.12. Fuer eine neue Installation zuerst mit einem
Python-3.12-Interpreter `-m venv .venv-embeddings` ausfuehren; danach den Task
**Embedding-Pakete installieren** starten. Die normale `.venv` bleibt erhalten.
Auch direkte Embedding-Suchbefehle muessen diesen Interpreter verwenden:
`.\.venv-embeddings\Scripts\python.exe` (Linux: `.venv-embeddings/bin/python`).
