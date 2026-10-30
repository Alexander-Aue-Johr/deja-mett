# Klassifikationskandidaten: Umsetzung und Evaluation

Stand: **30.10.2026**. Grundlage ist ausschließlich der SCE-Export
`27193b868a704c368efd2157a832a0f6`. Git-Historie oder nicht exportierte
Projektdateien wurden nicht benötigt.

## Ergebnis und Betriebsentscheidung

Ein benutzbares lokales Prüfwerkzeug ist implementiert: Fakten- oder Auflagen-ID
angeben, Systeme und Kandidatenzahl wählen, vollständiges JSON-Prüfpaket oder
kurze Textübersicht erhalten. Die Suche ändert keine kanonischen Daten,
Klassifikationsassertions oder globalen Definitionen.

**Lexikalische BM25-Suche ist der Standard.** Die tatsächlich ausgeführten
mehrsprachigen E5-Embeddings verbesserten die Kandidatensuche im Entwicklungsset,
bestätigten diesen Vorteil aber im zurückgehaltenen Set nicht. Dort erreichten
BM25 und die Kombination jeweils 5/10 positive Fälle mit mindestens einer
Referenzklasse unter den ersten zehn Treffern, E5 allein 4/10. Eine allgemeine
Überlegenheit von Embeddings ist damit nicht belegt. Die Wortsuche benötigt
keine Modellgewichte und keine Inferenzlaufzeit.

Die getesteten Modi `embedding` und `hybrid` bleiben ausdrücklich wählbare lokale
Alternativen. Ihre Implementierung ist betriebsfähig, keine Mock-Demonstration.
Die Kombination wechselt nachvollziehbar zwischen semantischen und lexikalischen
Rängen und entfernt Duplikate. Es gibt keinen weiteren Reranker, keine
Vektordatenbank, keinen Server und keinen externen Inferenzdienst.

Standard sind **zehn Kandidaten je System**. Fünf Plätze waren insbesondere für
die Kombination zu knapp. Der Grenzwert wurde anhand des Entwicklungssets vor
dem Holdout festgelegt. Ein fachlicher Mindestscore wurde nicht kalibriert und
wird nicht vorgegeben. Nach dem Holdout wurde ausschließlich der Standardmodus
von `hybrid` auf `lexical` umgestellt, ohne Suchlogik, Rangparameter,
Eingabeaufbereitung oder Referenzklassen erneut zu verändern.

## Analyse des gelieferten Bestands

Der aktuelle Export enthält **761 Maßnahmen, 6.810 Auflagen und 16.536 Fakten**.
Vier Fakt-IDs kommen jeweils in zwei Auflagen vor. Die CLI löst solche Identitäten
nicht stillschweigend auf, sondern verlangt `AUFLAGEN-ID/FAKT-ID`.

| System | Tatsächliche Klassen | Verfügbare Definitionsgrundlage |
|---|---:|---|
| JRC-Praktiken | 365 | Registry enthält gekürzte englische Definitionsauszüge; Originalbericht mit vollständigen Tabellen ist vorhanden |
| CAPRI | 435 | Qualifizierte Codes und Originaltabellenrollen; keine eigenen ausführlichen Beschreibungen in den Klassennodes |
| JRC-CSP | 14 | Gelieferte Instituts-Codeliste; keine eigenständigen Definitionen, Original-XLSX fehlt |
| Eurostat-Tiere | 213 | 165 offizielle erklärende Labels; bei 48 Klassen fehlt eine eigene Beschreibung; Gesamt-Scope separat vorhanden |

Die Suchidentität ist immer `(scheme, vollständige class_id)`. CAPRI-IDs mit
gleichem Kurzcode bleiben getrennt, etwa REGIO-GRAS, Landnutzungsaggregat-GRAS
und Supply-GRAS. Die Organisation einer Quellentabelle wird nicht in eine
fachliche Unterklassenbeziehung umgedeutet. Fehlende Definitionen werden weder
aus Klassennamen erfunden noch durch Modellwissen ergänzt.

Vorhandene Werkzeuge wurden gezielt wiederverwendet:

- `review_requirements.load_snapshot`, `review_index`, `review_packet` für
  kanonische Eingaben, stabile Identitäten und vollständige Prüfpakete;
- `classification_rules.rule_context`, `related_facts`, `fact_applies` für
  gespeicherte Regel- und Geltungsbezüge;
- `classification_context_index` für zusätzlich eingeblendete
  Bestandszuordnungen mit ihrer produktiven Kontextprojektion;
- `SourceContextReader` für getrennte gespeicherte Belege, PDF-Verfügbarkeit,
  Integritätsprüfung und optional zusätzlich gelesene Originalzeilen.

`build_catalog.load_catalogue` und die Validatoren wurden analysiert; die CLI
benötigt keinen Browserkatalogbau. Das vorhandene `fact_search` stellt kontrollierte
Faktbegriffe und Qualitätskennzeichen bereit, ist aber keine semantische
Klassenretrieval-Engine. Vorhandene Prüfkennzeichen werden im Kontext gezeigt;
sie werden nicht als automatisch fehlerfreie Referenzmenge oder als Ausschluss
ungeprüfter Suchanfragen verwendet.

## Suchtexte, Originaldefinitionen und Kontext

Ein strukturierter Fakt bildet die bevorzugte Suchanfrage. Der Suchtext enthält
sein Label, passende fachliche Felder, Modalität, Umfang und Zeitbezug sowie
ausdrücklich verknüpfte Fakten. Geeignete kurze Originalausschnitte kommen hinzu.
Bestehende Assertions, deren Begründungen und Reviewnotizen gelangen nicht in
den Suchtext. Die fachlichen Referenzklassen sind nur dem Evaluator bekannt.

Die erste Development-Messung zeigte, dass breite gemeinsame Quellenabsätze
mehrere Themen in dieselbe Faktquery ziehen. Beispielsweise enthielt die Query
zu Entwässerung gleichzeitig Bodenbearbeitung, Beregnung, Melioration und
Bodenrelief. Die generische Korrektur erkennt von mehreren Fakten gemeinsam
benutzte Spans beziehungsweise Zitate und belässt diese im vollständigen
Prüfkontext. Sie werden nicht als ein undifferenzierter Suchtext verwendet.
Der ausgelassene Suchanteil und die anderen Fakt-IDs stehen ausdrücklich in
`origin.search_omissions`. Auch überlange Einzelbelege bleiben vollständig im
Kontext. Eigene Klassendefinitionen werden vollständig durchsucht; die
Beschreibungen aller Vorfahren werden angezeigt, für die Suche genügen deren
Labels. Das vermeidet, dass lange allgemeine Oberklassentexte jedes Blatt dominieren.

Diese Änderung wurde **am Entwicklungsset** begründet. Der erste Durchlauf mit
breiten Belegen/Registry-Auszügen ergab Hit@10 von 3/9 für BM25 und 5/9 für E5.
Nach der allgemeinen Fokuskorrektur und der unabhängig bereits begonnenen
Quellenvervollständigung waren es 5/9 beziehungsweise 7/9. Beide Änderungen
wirkten zusammen; ein isolierter kausaler Effekt der einen Änderung wurde nicht
gemessen. Anschließend erreichte die einfache Kombination 8/9. Es wurden keine
fall- oder klassenspezifischen Bonusregeln, Stopplisten oder manuellen
Modellübersetzungen eingeführt.

Die vollständige Auflage, der vollständige Fakt, alle Regelbäume und Ausnahmen,
Maßnahmen-/Variantenbezüge, Anwendbarkeit und Originalanker bleiben erhalten.
Erlaubnis, Ausnahme, Duldung und Teilflächenbezug werden nicht positiv
umgeschrieben. Die LLM-Fragen unterscheiden diese Rollen ausdrücklich.
Ein passender Detailbezug rechtfertigt für sich weder eine Praxispflicht noch
ein prägendes Standardlabel.

Für unstrukturierte Texte existieren exakte Suchfenster bis 700 Unicode-Zeichen
mit Anfangs-/Endposition, Originalhash und vollständigem unverändertem Text.
Die Segmentierung behauptet keine fachliche Teilung kanonischer Anforderungen.

### JRC-Quellenvorbereitung

Der neue Offline-Extraktor liest das vorhandene JRC133862-Original
`sources/pdf/doc-supp-csp-methodology.pdf`, SHA-256
`b75dcda34c762e70beefbe0f5a3b0b4ebe11f59f12a6c6730601f26f39a38b35`.
Er verbindet Tabellenzellen anhand ihrer Spaltengeometrie und ursprünglichen
Titel/Codes. Alle **365 vorhandenen Klassen** wurden gewonnen; 35 reichen über
mehrere Seiten. Die zuvor fehlenden Abgrenzungssätze bei G21, G221 und W172
sind dadurch Teil des Suchbestands.

Eine unabhängige Kontrolle von fünf kritischen und 15 weiteren Definitionen
deckte echte Bildtextlücken auf. Der anschließende geometrische Scan fand sieben
sichtbare Bildzeilen bei sechs Klassen. Diese wurden am Originalbild gelesen,
mit Seite/Koordinaten/Quellhash belegt und über die gemeinsame Extraktion
integriert. Das kleine Transkript ist eine belegte Quellenhilfe, keine neu
erfundene Definition. Unbekannte Bilder in Tabellenzellen führen zum Abbruch.

**Keine visuelle Vollabnahme aller 365 Definitionen wird behauptet.** Status und
Extraktionsgrenzen bleiben sichtbar. Einzelheiten stehen in
[CLASSIFICATION_CANDIDATE_REFERENCE_CASES.md](CLASSIFICATION_CANDIDATE_REFERENCE_CASES.md).
Das erzeugte Vollbestands-JSON bleibt unter `var/` und ist nicht Patchbestandteil.
Ohne Vorbereitung verwendet die CLI gekennzeichnete Registry-Auszüge und nennt
den erforderlichen Befehl. Die folgenden Qualitätswerte gelten für den
vorbereiteten Primärtextbestand.

## Modellvergleich und Kompatibilität

Die technische Vorauswahl verglich zwei praktikable kleine mehrsprachige Modelle
an ihren Primärquellen. Nur E5 wurde anschließend tatsächlich auf dem Projektset
ausgeführt; eine gemessene Überlegenheit gegenüber MiniLM wird nicht behauptet.

| Merkmal | multilingual-e5-small | paraphrase-multilingual-MiniLM-L12-v2 |
|---|---|---|
| Lizenz laut Modellkarte | MIT | Apache-2.0 |
| Dimensionen | 384 | 384 |
| Dokumentierte Eingabelänge | 512 Token | 128 Token in SentenceTransformer-Konfiguration |
| Aufgabenverarbeitung | `query:`/`passage:` für asymmetrische Suche | Symmetrische Satzverarbeitung ohne diese Rollenpräfixe |
| Öffentliches int8-ONNX-Artefakt | 118.346.824 Bytes | 118.412.398 Bytes |
| Projektqualität ausgeführt | Ja | Nein |

E5 wurde wegen seiner für Retrieval vorgesehenen Rollen und längeren Eingabe
gewählt, nicht aufgrund von Bekanntheit oder einer erfundenen Benchmarküberlegenheit.
Die empirischen Grenzen führten ausdrücklich dazu, es **nicht** zum Standard
zu machen. Quellen: [E5-Modellkarte](https://huggingface.co/intfloat/multilingual-e5-small),
[E5-Technikbericht](https://arxiv.org/abs/2402.05672),
[MiniLM-Modellkarte](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2).

Verwendet wurde Revision
`614241f622f53c4eeff9890bdc4f31cfecc418b3`, offizielles Artefakt
`onnx/model_qint8_avx512_vnni.onnx`, SHA-256
`dd476dd0c2514e9b9be83aeb3853fac0763e0bdf4a71645407587d77c48a2d88`.
Der Tokenizer hat SHA-256
`0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39`.
Beide Dateien wurden tatsächlich heruntergeladen und geprüft. Keine Gewichte
werden mit dem Patch ausgeliefert.

Query und Dokument verwenden dasselbe Modell mit ihren jeweils vorgesehenen
Präfixen, auch bei Deutsch. Maskiertes Mean-Pooling und L2-Normalisierung folgen
dem Modellvertrag. Lange Texte werden vollständig in Fenstern aus 480 Bodytoken
mit 64 Token Überlappung verarbeitet; die normalisierten Fenstervektoren werden
gemittelt und erneut normalisiert. Dieser zusätzliche Umgang mit langen
Dokumenten ist als Vorverarbeitung festgehalten. Die Tokenfolge des separaten
Präfixes wurde gegen die direkte Tokenisierung von Präfix plus Text kontrolliert.

Der lokale Vektorcache bindet Modellrevision und Artefakthashes, gesamte
Klasseninhalte, IDs und Reihenfolge, Suchtextfingerabdrücke, Vorverarbeitung,
Dimension, Datentyp und Runtimeparameter. Geänderte oder inkompatible Eingaben
führen zum Fehler. Es gibt keine stillen API-Aufrufe, Downloads oder Fallbacks
bei ausdrücklich angefordertem Embeddingbetrieb.

## Prüfset und gemessene Retrievalergebnisse

Das vor Modellresultaten festgelegte Set umfasst **24 Fälle für 21 Zielobjekte**:
12 Entwicklung und 12 Holdout. Die Hauptkennzahl umfasst **19 positive Fälle**
mit zugänglichen und direkt geprüften Primärreferenzen: 9 Entwicklung und
10 Holdout. Vier Fälle ohne eindeutigen Zielcode und ein CSP-Zusatzfall ohne
Original-XLSX werden nicht in den Recall-Nenner aufgenommen. Die Hauptfälle
betreffen JRC und CAPRI; Eurostat ist mit einem Negativfall vertreten.

Es wurden Original-PDFs aus HE, SH, BW und TH sowie die JRC-Originaltabellen,
CAPRI-Original-HTML-Tabellen und die Eurostat-SDMX-Beschreibung geprüft. Bestehende
Assertions sind keine Referenzbeweise. Die genaue Zusammensetzung, Quellen und
Abgrenzungen stehen in der Referenzdokumentation und im JSON-Fixture.

**Makro-Recall@k** ist der Mittelwert des Anteils der aufgelisteten akzeptablen
Klassen unter den ersten k Treffern je Fall. **Hit@k** zählt Fälle mit mindestens
einer akzeptablen Klasse. CAPRI-Fälle können mehrere vertretbare Tabellenrollen
haben; deshalb unterscheiden sich beide Kennzahlen. Zusätzlich eingeblendete
Bestandsklassen zählen in keiner Kennzahl als Suchtreffer.

| Teilmenge | Methode | Makro-Recall@5 | Makro-Recall@10 | Hit@5 | Hit@10 |
|---|---|---:|---:|---:|---:|
| Entwicklung, n=9 | BM25 | 50,0 % | 50,0 % | 5/9 | 5/9 |
| Entwicklung, n=9 | E5 | 51,9 % | 68,5 % | 5/9 | 7/9 |
| Entwicklung, n=9 | Kombination | 38,9 % | 83,3 % | 4/9 | 8/9 |
| **Holdout, n=10** | **BM25** | **30,0 %** | **50,0 %** | **3/10** | **5/10** |
| Holdout, n=10 | E5 | 20,0 % | 40,0 % | 2/10 | 4/10 |
| Holdout, n=10 | Kombination | 30,0 % | 50,0 % | 3/10 | 5/10 |
| Gesamt, n=19 | BM25 | 39,5 % | 50,0 % | 8/19 | 10/19 |
| Gesamt, n=19 | E5 | 35,1 % | 53,5 % | 7/19 | 11/19 |
| Gesamt, n=19 | Kombination | 34,2 % | 65,8 % | 7/19 | 13/19 |

Die Gesamttabelle enthält optimierungsrelevante Entwicklungsfälle. Ihr scheinbar
größerer Kombinationsgewinn ist **kein unabhängiger Generalisierungsnachweis**.
Der Holdout ist klein, thematisch verwandt und kein vollständiger Länder- oder
Dokument-Split. Die Referenzmenge annotiert ausgewählte fachliche Ankerklassen,
nicht jede denkbare vertretbare Ober-/Nachbarklasse. Keine Kennzahl ist eine
allgemeine fachliche Klassifikationsgenauigkeit.

### Konkrete Ergebnisse und verbleibende Schwächen

| Prüfpunkt | Beobachtetes Ergebnis |
|---|---|
| G21 statt bloßer G221-Zeitgrenze, D01 | BM25 Rang 2, E5 Rang 2, Kombination Rang 3; ODER-Mahdzweig bleibt im Kontext |
| G221-Erlaubnis/Zeitgrenze, D02 | BM25 Rang 1, E5 Rang 9, Kombination Rang 2 |
| Festmist-Ausnahme F421, D05 | BM25 Rang 4, E5 nicht unter 10, Kombination Rang 8; keine Ausbringungspflicht behauptet |
| Unterhaltungserlaubnis W173, D04 | BM25 nicht unter 10, E5 Rang 4, Kombination Rang 7 |
| W172 versus W171, D03 und H04 | **W172 in keinem der drei Verfahren unter den ersten 10**; bekannte relevante Retrievallücke |
| Schonfläche G223, H03 | In keinem Verfahren unter 10; Anteil und ganze Parzelle bleiben im Kontext unterscheidbar |
| Tatsächliche Schaf-/Ziegenhaltung SHGO, H08 | BM25 Rang 1, E5 Rang 9, Kombination Rang 2 |
| CAPRI Ackerland bei Kleegras, H12 | Beide akzeptierten ARAB-Tabellenrollen in keinem Verfahren unter 10 |

Der Festmist-Herkunftsfall hat keinen eindeutigen CAPRI-Tiercode; er wird nicht
zum Tierhaltungsnachweis. Die vier Negativfälle erzeugten dennoch thematische
Treffer. Ihre höchsten E5-Kosinuswerte lagen zwischen **0,8220 und 0,8499**.
Das veranschaulicht, warum ein hoher Score keine fachliche Zuordnung bestätigt.
Es wurde keine automatische Abstention oder Genauigkeit bei Ablehnungen gemessen.
„Keine passende Klasse“ bleibt ausdrücklich eine mögliche LLM-Entscheidung.

Ein positiv belegter W171-Fall mit vollständigem Entwässerungsverzicht
einschließlich Aufgabe der Unterhaltung wurde für dieses Set nicht gefunden und
nicht erfunden. W171 ist eine ausdrücklich geprüfte Verwechslungsalternative.
Der CSP-Fall SHGT erschien bei allen Methoden auf Rang 1, bleibt wegen fehlender
Original-XLSX trotzdem außerhalb der Hauptkennzahl.

## Tatsächliche Ausführung und Ressourcen

Umfeld: Linux x86_64, Python 3.12.14, PyMuPDF 1.26.6,
ONNX Runtime 1.23.2, tokenizers 0.22.1, NumPy 2.5.4. CPU-Ausführung mit zwei
Intra-Op-Threads, einem Inter-Op-Thread und acht Fenstern pro Batch; keine GPU.
Laufzeiten sind Messungen dieses Containers, keine kontrollierte Hardwarestudie.
Zeitweise liefen andere Prüfaufgaben parallel.

| Tatsächlicher Lauf | Ergebnis | Zeit | Peak-RSS |
|---|---|---:|---:|
| JRC-Quellenvorbereitung | 365 Klassen, 405.207 Bytes | 10,770 s | 140,9 MiB |
| Klassenindex vorbereiten | 1.027 × 384 float32-Vektoren | 23,148 s | 921,3 MiB |
| Development, alle drei Verfahren | 12 Fälle | 5,828 s | 835,5 MiB |
| Holdout, alle drei Verfahren | 12 Fälle | 4,713 s | 835,4 MiB |
| Wiederholte reale BM25-Einzelfrage | Zwei byteidentische JSON-Ausgaben | 3,180 / 3,262 s | siehe unten |
| Wiederholte reale E5-Einzelfrage | Zwei byteidentische JSON-Ausgaben | 5,321 / 4,143 s | siehe unten |
| Wiederholte reale Kombination | Zwei byteidentische JSON-Ausgaben | 4,075 / 4,680 s | siehe unten |

Die sechs Wiederholungsprüfungen liefen in einem Prozess; dessen gemeinsame
RSS-Spitze lag bei 887,2 MiB. Netzwerkverbindungen, `create_connection` und
`urlopen` wurden dabei vor den regulären Suchen blockiert. Alle drei Verfahren
liefen erfolgreich; ihre jeweiligen JSON-Ausgaben waren pro Wiederholung
byteidentisch. Die vollständigen Einzelfrage-Pakete hatten rund 188–195 KB,
einschließlich vollständiger Quellen- und Bestandskontexte.

Der Vektorcache umfasst rund 1,8 MB einschließlich Manifest, die beiden
Modelldateien rund 135,4 MB. Weder Cache noch Gewichte werden mitgeliefert.
Die regulären Befehle benötigen keine Netzwerkverbindung.

Tatsächliche Kernbefehle, jeweils im Projektordner:

```sh
python -B -m tools.extract_candidate_definitions --output var/classification-candidates/jrc-definitions.json

PYTHONPATH=/tmp/deja-mett-embedding-tools:. python -B -m tools.classification_candidates prepare-index \
  --model-dir /tmp/deja-mett-models/e5-small --cache-dir /tmp/deja-mett-candidate-cache-final

PYTHONPATH=/tmp/deja-mett-embedding-tools:. python -B -m tools.evaluate_classification_candidates \
  --split development --model-dir /tmp/deja-mett-models/e5-small --cache-dir /tmp/deja-mett-candidate-cache-final

PYTHONPATH=/tmp/deja-mett-embedding-tools:. python -B -m tools.evaluate_classification_candidates \
  --split holdout --model-dir /tmp/deja-mett-models/e5-small --cache-dir /tmp/deja-mett-candidate-cache-final
```

Für Zeit und RSS umschloss ein temporärer Python-Helfer diese Module mit
`time.monotonic()` und `resource.getrusage()`. Der anfänglich versuchte Aufruf von
`/usr/bin/time` war hier nicht verfügbar und führte nicht zu einer Messung.
Die temporären `/tmp`-Pfade sind Arbeitsumgebungspfade, keine Produktvoraussetzung;
die Bedienungsanleitung verwendet die vorgesehenen `var/`-Standardpfade.
Die fertige `prepare-model --download`-Funktion wurde zusätzlich tatsächlich mit
vorhandenem Modell und fehlendem Tokenizer ausgeführt: Download und Hashprüfung
erfolgreich. Reguläre Fehlmodell- und Altcachelaufpfade wurden mit Exit 2 und
leerem Erfolgs-stdout geprüft.

Die vollständigen Ranglisten und genaue Metrikdefinitionen stehen in
[audits/classification-candidates-2026-10-30.json](audits/classification-candidates-2026-10-30.json).
Dieses JSON aggregiert die unveränderten tatsächlichen Development- und
Holdout-Ausgaben. Die Test-/Betriebsnachweise stehen in
[audits/classification-candidates-verification-2026-10-30.json](audits/classification-candidates-verification-2026-10-30.json).

## Tests, Ausgangsfehler und Lieferumfang

**50 neue Tests bestehen im finalen Stand.** Sie prüfen IDs/Mehrdeutigkeit,
unveränderten Kontext, Modalitäten und Regelzweige, fehlende Definitionen,
System-/Namespace-Trennung, Unicode-Offsets, Assertion-Isolation, vorbereitete
Quellenfingerabdrücke, Bildzeilen und Seitenfortsetzung, Modellausfall,
Cachekompatibilität, defekte Vektoren, deterministische Rangbildung,
Kombinationsherkunft und getrennte Evaluationsnenner/Splits. Doubles testen den
Vertrag; die oben dokumentierten echten Modellläufe testen die Modellqualität.

Zusätzlich wurden **138 vorhandene relevante Tests** im integrativen Lauf
durchlaufen: 137 erfolgreich, ein Test wegen fehlender optionaler
`jsonschema`-Entwicklungsabhängigkeit übersprungen. Der integrative Lauf vor
Ergänzung des Kombinations-Tests umfasste 187 Tests, Exit 0, 30,100 s
Unittest-Zeit. Anschließend wurden alle 50 neuen Tests mit dem endgültigen
Kombinationspfad erneut ausgeführt: Exit 0, 0,074 s. Das sind 188 unterschiedliche
Tests insgesamt, davon einer ausdrücklich nicht ausgeführt. Keine Tests oder
Validatoren wurden abgeschwächt.

Ein read-only Ausgangslauf `load_catalogue(); validate(data)` meldete **21 Fehler
wegen nicht exportierter 3D-Tierassets und ihrer Manifeste**. Diese Dateien sind
im Auswahlbestand als ohne Inhalt exportiert markiert. Die neue CLI benötigt
sie nicht. Der volle Katalogvalidator wird deshalb nicht als grün behauptet.
Das ist von den erfolgreichen gezielten Tests zu trennen.

Alle **1.410 in request.json verzeichneten Originaldateien** sind weiterhin
byteidentisch zu ihren SCE-Prüfsummen. Es wurden keine bestehenden Quelldateien,
kanonischen Daten, Zuordnungen oder Validatoren geändert. Keine PDF-Doppelkopien,
Modellgewichte, erzeugten Vollbestands-Caches oder temporären Binärdateien sind
Teil des Patches. Es wurden keine Commits und kein Push ausgeführt.

Nicht ausgeführt: Windows-/ARM-Betrieb, Browser-/Weboberflächentests, eine
visuelle Vollprüfung aller JRC-Definitionen, ein zweites Embeddingmodell auf dem
Prüfset und eine fachliche Vollabnahme aller Auflagen. Die inverse Suche
Klasse → Fakten ist optional und wurde nicht eingebaut. Es bestehen keine
unerledigten notwendigen Implementierungsschritte; dokumentierte Retrievallücken
und Quellenlücken sind keine automatisch korrigierten Fachdaten.

Für eine spätere Qualitätsverbesserung wäre ein neues, unabhängig ausgewähltes
Prüfset nötig, bevor weiter an Wortzerlegung, strukturierten Suchbegriffen oder
Modellen optimiert wird. Die bereits betrachteten Holdout-Fälle dürfen dabei
nicht erneut als ungesehenes Testset ausgegeben werden.
