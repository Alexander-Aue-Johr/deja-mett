# Datenmodell und Pflege von Deja METT

Deja METT speichert Maßnahmen als nachvollziehbare Datensätze mit Verweisen auf die Original-PDFs. Der Wortlaut einer Auflage, ihre für Filter verwendeten Werte und ihre Fundstelle bleiben miteinander verbunden. Prämien, Varianten und Beziehungen erhalten eigene Belege. Dadurch lässt sich eine Angabe im Dashboard prüfen, ohne die gesamte PDF erneut durchsuchen zu müssen.

Die aktuelle Anwendungsversion ist `7.0.0`, gespeichert als `release_version`. Die additive V7-Erweiterung der Subjects, kontrollierte Rollen und die gemeinsame Filterlogik sind in [BEZUEGE_UND_FILTER_V7.md](BEZUEGE_UND_FILTER_V7.md) beschrieben; die folgenden Grundabschnitte dokumentieren außerdem die Entwicklung ab Version 3. Die grundlegende Katalogstruktur bleibt abwärtskompatibel bei `schema_version: "1.0.0"`; die erweiterte Auflagenstruktur behält ihre eigene `structured.schema_version: "2.0"`. Version 3 ergänzt dokumentierte Einzelprüfungen, nachvollziehbare Kontextreparaturen und den Zugriff auf die kanonischen JSON-Dateien. Maßgeblich sind das [JSON-Schema](../schema/catalog.schema.json), für die Suche und Berechnung [model.js](../web/js/model.js), für die Rekonstruktion [semantics.js](../web/js/semantics.js) und für die technischen Prüfungen [build_catalog.py](../tools/build_catalog.py). Ein Suchtreffer bedeutet, dass eine erfasste einzelne Bedingung zu den gewählten Suchbedingungen passt; die Anwendung trifft keine vollständige Förderentscheidung.

## 1. Kanonische Dateien und erzeugter Browserkatalog

Die bearbeitbaren Daten liegen in `data/`. Eine Maßnahme hat genau eine eigene JSON-Datei. Gemeinsam verwendete Auflagen, Fundstellen und Beziehungen werden über stabile IDs referenziert.

| Datei | Inhalt und Zuständigkeit |
| --- | --- |
| [data/metadata.json](../data/metadata.json) | Schema-Version, Titel, Angaben zum Datenstand und redaktionelle Hinweise. Eventuelle Statistiken sind Metadaten; der Katalogbau berechnet diese Felder nicht automatisch neu. |
| [data/regions.json](../data/regions.json) | Bundesländer mit `id` und `name`. Die Übersicht kann Bundesländer ohne zugeordnete Maßnahmen anzeigen. |
| [data/periods.json](../data/periods.json) | Förderperioden mit ID, Bezeichnung, Beginn, Ende und gegebenenfalls Übergangsjahren. Eine Periode darf zunächst leer bleiben. |
| [data/measures/](../data/measures/) | Pro Maßnahmenfassung eine Datei `<id>.json` mit Stammdaten, Auflagenverweisen, Prämien und Klassifikationen. |
| [data/requirements.json](../data/requirements.json) | Gemeinsamer Bestand aller Auflagentexte einschließlich typisierter Bedingungen und Quellenverweise. |
| [data/documents.json](../data/documents.json) | Originaldateien, Prüfsummen, physische Seiten und Seitengrößen sowie Hinweise auf unterschiedliche Dokumentfassungen. |
| [data/annotations.json](../data/annotations.json) | Fundstellen mit Dokument, Seite, Rechtecken, Zitat und Zuordnungen zu Maßnahmenfeldern. |
| [data/relations.json](../data/relations.json) | Beziehungen zwischen Maßnahmen, einschließlich Belegstatus, Geltungsbereich und gegebenenfalls Berechnungsregel. |
| [data/vocabularies.json](../data/vocabularies.json) | Zugelassene Klassifikationscodes für die Systeme `capri` und `jrc`. |
| [web/pdf/](../web/pdf/) | Die Original-PDFs, auf die `documents[].url` verweist. |
| [web/data/catalog.json](../web/data/catalog.json) | Erzeugte Projektion aller kanonischen Daten für den Browser. Diese Datei wird beim Katalogbau ersetzt. |
| [web/data/canonical/](../web/data/canonical/) | Beim Build erzeugte, byteidentische Kopien der freigegebenen kanonischen JSON-Dateien für den lesenden Quelleninspektor. |

Änderungen gehören in die kanonischen Dateien. Eine direkte Änderung an `web/data/catalog.json` geht beim nächsten Start oder Katalogbau verloren. Der Aufbau benötigt keine Datenbank: `build_catalog.py` liest die Einzeldateien, prüft ihre Verknüpfungen und schreibt die Projektion atomar über eine temporäre Datei. Im Browser löst `prepareCatalogue()` die Auflagen-IDs auf und erstellt Such- und Nachschlageindizes.

### 1.1 Kanonische Quelldateien und Prüfsummen

Der Katalogbau veröffentlicht die acht gemeinsamen JSON-Tabellen aus der obigen Dateiliste und jede Maßnahmen-JSON. `canonicalFiles` enthält ihre tatsächlichen, zur Projektwurzel relativen Pfade. Einträge sind beispielsweise `data/requirements.json` und `data/measures/by-2023-q05.json`. `data/review_v3_a.json` und `data/review_v3_b.json` sind Audit-Patches; sie sind keine weiteren fachlichen Tabellen und gehören nicht zu dieser Freigabeliste.

`canonicalFileIntegrity` enthält unter jedem dieser Pfade ein Objekt mit `sha256` und `bytes`. Der SHA-256 wird über die vollständigen unveränderten Dateibytes berechnet, einschließlich Einrückung und abschließendem Zeilenumbruch. Die Dateilisten beider Felder müssen übereinstimmen. Im Schema sind die beiden Felder gemeinsam optional, damit ältere Kataloge ohne Quelleninspektor weiterhin gültig sind; sobald eines vorhanden ist, ist auch das andere erforderlich. Diese Ausgabe erzeugt beide Felder bei jedem Build. Die Veröffentlichung ist in [publish_canonical_files()](../tools/build_catalog.py) implementiert.

Die Kopie von `data/requirements.json` liegt unter `web/data/canonical/requirements.json`, die einer Maßnahme entsprechend unter `web/data/canonical/measures/<id>.json`. Bei einer über `web/` bereitgestellten Anwendung lautet die HTTP-Adresse daher `data/canonical/requirements.json`. Angezeigt wird weiterhin der ursprüngliche kanonische Pfad `data/requirements.json`. Der JSON-Inspektor lädt diese freigegebene Datei und baut daraus einen lesbaren Baum. Seine Dateiauswahl verwendet `canonicalFiles`; das Integritätsmanifest dokumentiert die beim Build kopierten Bytes. Änderungen werden im Inspektor nicht gespeichert. Der Ablauf ist in [json-viewer.js](../web/js/json-viewer.js) beschrieben.

### 1.2 Eine Angabe in JSON adressieren

Eine Adresse besteht aus **Dateipfad und JSON Pointer**. Der Pointer bezieht sich auf die Wurzel der benannten kanonischen Datei. Die folgenden Beispiele zeigen gültige Adressformen für vorhandene Dateien:

| Angabe | Kanonische Datei | JSON Pointer |
| --- | --- | --- |
| Vollständige Maßnahme Q05 | `data/measures/by-2023-q05.json` | `""` |
| Titel dieser Maßnahme | `data/measures/by-2023-q05.json` | `/title` |
| Erste Prämienvariante dieser Maßnahme | `data/measures/by-2023-q05.json` | `/payments/0` |
| Text des ersten gemeinsamen Auflageneintrags | `data/requirements.json` | `/0/text` |
| Erster Fakt des ersten gemeinsamen Auflageneintrags | `data/requirements.json` | `/0/structured/facts/0` |
| Erster Beziehungseintrag | `data/relations.json` | `/0` |

Die gemeinsame Auflagendatei ist selbst ein Array; sie hat keinen vorgeschalteten Schlüssel `requirements`. Deshalb beginnt ihr Pointer direkt mit dem Arrayindex. Ein Pointer wie `/requirements/0` würde zum Browserkatalog gehören und wäre für `data/requirements.json` falsch. [detail-locator.js](../web/js/detail-locator.js) ermittelt die aktuellen Arraypositionen über die stabilen Datensatz-IDs. Nach einer Sortierung oder Zusammenführung kann sich der Pointer ändern, während die ID bestehen bleibt; Arrayindizes sind keine dauerhaften fachlichen Kennungen.

Die Umsetzung folgt der Zeichenkettenform von RFC 6901: Der leere String adressiert die Wurzel, `/` trennt die Pfadsegmente, Arrayindizes beginnen bei `0`, `~1` steht innerhalb eines Eigenschaftsnamens für `/` und `~0` für `~`. Für das Objekt `{"a/b":{"~name":[{"value":10}]}}` bezeichnet `/a~1b/~0name/0/value` den Wert `10`. Die URI-Fragmentform mit führendem `#` gehört nicht zum gespeicherten `pointer`. Der [JSON-Viewer](../web/js/json-viewer.js) prüft den Pointer gegen die tatsächlich geladene Datei und meldet fehlende Pfade.

## 2. Identität, Förderperiode und Dokumentfassung

Ein Maßnahmen-Datensatz steht für eine konkrete inhaltliche Fassung einer Maßnahme. Seine `id` ist eine technische, dauerhaft stabile Kennung. Der originale `code` darf fehlen (`null`) und ist allein kein eindeutiger Schlüssel: Derselbe Code kann in anderen Bundesländern, Perioden oder Fassungen andere Inhalte bezeichnen.

| Feld | Bedeutung |
| --- | --- |
| `id` | Eindeutige Kennung aus Kleinbuchstaben, Ziffern, Bindestrichen oder Unterstrichen; passender Dateiname empfohlen. |
| `title`, `code`, `program`, `summary` | Titel, Originalcode, Programm und redaktionelle Kurzbeschreibung. |
| `region` | Verweis auf ein Bundesland, beispielsweise `BY` oder `NW`. |
| `period_id` | Verweis auf die Förderperiode, beispielsweise `p2014`. |
| `edition` | Konkrete Quellfassung, einschließlich Datum oder dokumentierter Übergangsregel. |
| `commitment_period` | Optionaler Verpflichtungszeitraum, sofern gesondert bekannt. |
| `family_id` | Inhaltliche Maßnahmenfamilie für den Vergleich über Fassungen und Perioden. |
| `requirement_ids` | Verweise auf tatsächlich zugeordnete gemeinsame Auflagen. |
| `payments`, `classifications` | Eigenständige Prämienvarianten und Klassifikationszuordnungen. |
| `source_documents` | IDs der für diese Maßnahme verwendeten PDF-Dokumente. |
| `title_source_refs`, `code_source_refs`, `summary_source_refs` | Fundstellen der jeweiligen Angaben. |
| `extraction_status`, `quality_notes` | Erfassungsstand und konkrete Einschränkungen, beispielsweise fehlende ergänzende Belege. |

Eine Förderperiode ist eine fachliche Gruppierung. Ein Erlassdatum, ein Antragsjahr und ein Verpflichtungsende sind unterschiedliche Zeitangaben. So können Übergangsjahre als `transition_years` zur Periode gehören, während eine Verpflichtung darüber hinausläuft. Der Dateiname eines PDFs bestimmt weder die Förderperiode noch die Gültigkeit sämtlicher darin enthaltenen Anlagen.

Zusammengesetzte PDFs können Richtlinien, ältere Merkblätter und neuere Tabellen enthalten. `documents[].versions` kann deshalb Seitenbereiche mit eigenen Fassungsbezeichnungen festhalten. In Beziehungen werden `edition` oder `source_version` ebenfalls erhalten. Widersprechende Sätze aus verschiedenen Ausgaben dürfen nicht zu einer vermeintlich einheitlichen Prämie verschmolzen werden. Inhaltlich abweichende Maßnahmenfassungen erhalten getrennte Datensätze; gleichlautende zusätzliche Belege können auf denselben Datensatz verweisen, wenn ihre Geltung tatsächlich übereinstimmt.

Eine gemeinsame `family_id` macht die weitere Fassung auffindbar. Sie beweist keine unveränderten Auflagen und keine förmliche Rechtsnachfolge. Genauere, belegte oder ausdrücklich vorgeschlagene Verbindungen gehören zusätzlich in `relations.json`.

## 3. Gemeinsam gespeicherte Auflagen

Eine Auflage liegt einmal in `requirements.json` und kann von mehreren Maßnahmen über `requirement_ids` verwendet werden. Das vermeidet zahlreiche Kopien allgemeiner Förderbedingungen. `kind` beschreibt die fachliche Einordnung, etwa `general`, `eligibility` oder `management`. Der vollständige belegte Text bleibt auch dann erhalten, wenn er keine strukturierten Filterwerte hat; dafür ist `constraints: []` zulässig. `role: "source_context"` kennzeichnet davon unabhängig einen erhaltenen Quellenkontext ohne eigenständige nummerierte Auflage.

Der folgende Datensatz zeigt die Tierzahlauflage der bayerischen Maßnahme A27:

```json
{
  "id": "req-e5e1b87917e61888",
  "text": "Im Jahresdurchschnitt müssen mindestens 10 Mutterschafe/-ziegen im Betrieb gehalten werden.",
  "kind": "management",
  "source_refs": ["a-840058164e469d42"],
  "constraints": [
    {
      "dimension": "animal_count",
      "subject": "Mutterschafe/-ziegen",
      "operator": "gte",
      "value": 10,
      "unit": "head",
      "context": "Mutterschafe/-ziegen",
      "animal_types": ["sheep", "goat"],
      "animal_labels": ["Mutterschaf", "Mutterziege", "Ziege"],
      "aggregation": "Jahresdurchschnitt",
      "logic_group": "combined_sheep_goat_count"
    }
  ]
}
```

Die Maßnahme verweist auf diese ID zusammen mit ihren weiteren Auflagen. Eine Änderung eines gemeinsamen Auflagendatensatzes wirkt auf alle referenzierenden Maßnahmen. Bei inhaltlichen Abweichungen oder abweichender Geltung ist deshalb eine weitere Auflage mit eigener ID anzulegen.

Besondere Sorgfalt erfordern allgemeine Abschnitte mit Ausnahmen für einzelne Maßnahmen. Der Text kann als Kontext zu mehreren Maßnahmen gehören. Eine darin nur für einen bestimmten Code geltende Viehbesatzgrenze darf jedoch nicht als Bedingung sämtlicher Maßnahmen wirksam werden. Seit Version 2 kann der Absatz zusammenbleiben: Die einzelnen Fakten erhalten `applies_to.measure_codes` beziehungsweise `excluded_measure_codes`. Der Suchfilter prüft diese Zuordnung am tatsächlichen Maßnahmencode. Bei zusammengesetzten Codes wird geprüft, ob mindestens ein enthaltener Code passt und nicht sämtliche enthaltenen Codes ausgeschlossen sind. Weiterhin sind separate Auflagen sinnvoll, wenn die Quellabschnitte selbst fachlich eigenständig sind.

Zusammenhängende Quellabsätze werden nicht an einer festen Zeichenzahl getrennt. `source_segments` verbindet die Textpositionen des vollständigen Absatzes mit seinen ursprünglichen Fundstellen. `source_fragments` bewahrt bei reparierten Einträgen die vorherigen Teile einschließlich ihrer IDs und Texte. Ein solcher Absatz kann viele Fakten und mehrere logische Regeln tragen; die Anzahl der Fakten bestimmt nicht die Anzahl der Auflagen.

### 3.1 Einzelprüfung, semantische Abdeckung und Erfassungsunsicherheit

Version 3 trennt mehrere Prüfdimensionen. Ihr jeweiliger Status beantwortet eine andere Frage:

| Dimension | Felder | Aussage |
| --- | --- | --- |
| Dokumentierte Einzelprüfung | `requirement.review` | Wurde genau dieser Auflagentext geprüft, mit welchem Ergebnis und welcher Begründung? |
| Semantische Abdeckung | `structured.status`, `residual_spans`, `coverage_note`, Regelstatus | Welche Aussagen und Verknüpfungen sind bereits modelliert, und welche Bedeutung bleibt offen? |
| Erfassungsumfang der Quellen | `measure.extraction_status`, `quality_notes` | Sind die relevanten Quellabschnitte und ergänzenden Unterlagen für diese Maßnahme erfasst? |
| Sicherheit der Einzelableitung und Fundstelle | `fact.extraction`, `evidence.locator_status`, `alignment_coverage` | Wie sicher ist die Ableitung beziehungsweise wie genau konnte sie PDF-Zeilen zugeordnet werden? |

Eine einzeln geprüfte Auflage kann weiterhin `structured.status: "partial"` tragen. Umgekehrt beweisen vorhandene Fakten oder `curated` keine dokumentierte Einzelprüfung. Ohne `review` zeigt die Anwendung `unreviewed` an; damit bleibt eine noch nicht dokumentierte Detailprüfung erkennbar, auch wenn eine frühere Extraktion bereits Fakten geliefert hat. Auch der Klassifikationsstatus von CAPRI/JRC bleibt eine eigene Prüfdimension.

| `review.status` | Bedeutung |
| --- | --- |
| `unreviewed` | Noch keine abgeschlossene Einzelprüfung dokumentiert. |
| `reviewed_structured` | Der Text wurde einzeln geprüft; belegte Aussagen sind als Fakten oder Regeln zugeordnet. Verbleibende Grenzen stehen in der Begründung und den semantischen Restangaben. |
| `reviewed_no_fact` | Nach Einzelprüfung enthält die Passage keinen eigenständig zu modellierenden Bewirtschaftungsfakt, beispielsweise ausschließlich einen Prämiensatz, Sanktionsparameter, Umrechnungsfaktor oder Verweis. Die konkrete Begründung ist erforderlich. |
| `reviewed_ambiguous` | Die Passage wurde geprüft, lässt aber wegen eines benannten Text-, Bezugs- oder Interpretationsproblems keine belastbare Zuordnung zu. |
| `reviewed_context` | Der Eintrag ist eine Einleitung, Überschrift oder sonstiger Quellenkontext. Er wird als Kontext erhalten oder mit seinen zugehörigen Einzelpunkten verbunden. |

`reviewed_no_fact` ist ein begründetes Prüfergebnis. Es bedeutet weder „unbearbeitet“ noch eine allgemeine Feststellung, dass die Quelle fachlich irrelevant wäre. Eine im Titel enthaltene eigenständige Bedingung, etwa mindestens 5 km einfache Anfahrt, bleibt dagegen als Fakt erhalten. Die Zahl leerer `facts`-Listen ist daher kein Maß für die Zahl ungeprüfter Texte.

Ein abgeschlossener Review enthält `status`, `method`, `reviewer`, `reviewed_at` und eine eintragsspezifische `reason`. `reviewer: "ChatGPT"` benennt das prüfende Assistenzsystem; daraus folgt keine menschliche, behördliche oder rechtliche Freigabe. `method: "individual_text_review_v3"` bezeichnet die dokumentierte Einzelprüfung des ursprünglichen Textes. Dafür ist `input_sha256` verpflichtend: der SHA-256 der UTF-8-Bytes dieses Textes. Bei einer zusätzlichen Kontextprüfung mit `method: "source_context_review_v3"` kann ein ursprünglich bereits strukturierter Eintrag ohne diesen Baseline-Reviewhash ergänzt werden; seine Textrevisionen halten den jeweiligen Vorgängerhash fest. Das [V3-Anwendungsskript](../tools/apply_revision_v3.py) prüft die Eingabehashes vor dem erstmaligen Übernehmen der Review-Patches.

Der initiale Review-Bericht REVIEW_V3.json (Git-Historie) bezieht sich auf die 1.191 zuvor faktenfreien V2-Einträge. Er bleibt ein Audit dieses Ausgangsbestands. Spätere Zusammenführungen können einzelne Kontext-IDs aus dem aktiven Auflagenbestand entfernen und einzelne zunächst unklare Fälle auflösen. Die Zahl und Verteilung der aktuell sichtbaren Einträge muss daher aus den aktuellen Daten bestimmt werden.

### 3.2 Einleitungen, Einzelpunkte und nachvollziehbare Textrevisionen

Ein Listenpunkt wie „die Antragsfläche in Bayern liegt“ trägt erst mit seiner Einleitung eine vollständige Bedeutung. Bei einer geprüften Zusammenführung wird die tatsächlich belegte Einleitung im aktuellen `text` wiederholt. `context_prefixes` dokumentiert ihren Wortlaut, ihre `source_refs`, die `original_requirement_id` sowie `relation: "introductory_context"`; optional kann eine `heading` hinzukommen. Der entsprechende Eintrag in `source_segments` hat `role: "context"`. Die übrigen Segmente ordnen den Einzelpunkt seinen eigenen Fundstellen zu.

`source_revisions` protokolliert jeden unmittelbar vorherigen Textstand mit folgenden Angaben:

| Feld | Bedeutung |
| --- | --- |
| `version` | Anwendungsversion der Änderung, hier `3.0.0`. |
| `original_text`, `original_sha256` | Text unmittelbar vor dieser Änderung und SHA-256 seiner UTF-8-Bytes. |
| `source_refs`, `source_segments` | Quellenverweise und Segmentpositionen dieses vorherigen Standes. |
| `reason` | Begründung der Änderung, beispielsweise Wiederherstellung einer im PDF sichtbaren Einleitung oder eines verlorenen Unterzeichens. |

Die Spannen in einer Revision beziehen sich auf deren `original_text`. Die aktuellen `source_segments`, Fakten- und Regelbelege beziehen sich dagegen auf den aktuellen `requirement.text`. Textspannen sind Zeichenpositionen als halb offenes Intervall `[start, end)`; sie sind keine UTF-8-Bytepositionen. `evidence.quote` muss genau dem aktuellen Ausschnitt entsprechen. Bei einer Änderung werden die erhaltenen Textstellen neu zugeordnet und die Spannen samt Zitaten angepasst. Der ursprüngliche `review.input_sha256` bleibt als Bezug auf die Baseline-Prüfung erhalten und wird nicht nachträglich zum Hash des umformatierten Textes geändert.

Reine Einleitungen können nach der Verbindung aus `requirements` und den Maßnahmenverweisen entfernt werden. CONTEXT_REPAIRS_V3.json (Git-Historie) bewahrt unter `retired` ihre ursprünglichen IDs, Texte, Quellen, Reviews und Ziel-IDs. Deshalb muss eine `context_prefixes[].original_requirement_id` nicht mehr im aktiven Auflagenarray stehen. Erhaltener `role: "source_context"` wird als Quellenkontext angezeigt und zählt nicht als nummerierte Auflage. Die ursprünglichen PDF-Annotationen bleiben für weiterhin gültige Feldzuordnungen verfügbar; Eigentümerverweise werden auf die tatsächlich zugehörigen Zielangaben angepasst.

## 4. Typisierte Mengen, Tierarten und Zeitangaben

### 4.1 Aufbau einer Bedingung

Jede Bedingung in `constraints` hat ein Merkmal (`dimension`), einen verständlichen Gegenstand (`subject`), Vergleichsoperator, Wert und Einheit. `context` bezeichnet den Bezug für die Suche, beispielsweise „erster Schnitt“, „Betriebsfläche“ oder „Mutterschafe/-ziegen“. `aggregation` bewahrt Angaben wie „Jahresdurchschnitt“ oder „je Betrieb“. Eine solche Angabe darf bei der Interpretation des Zahlenwerts nicht verloren gehen.

| Merkmal | Typischer Inhalt | Beispiele für Einheiten |
| --- | --- | --- |
| `animal_count` | Stückzahl eines Tierbestands | `head`, `animal` |
| `animal_equivalent` | Gewichteter Tierbestand ohne Flächenbezug | ausdrücklich `gv` oder `rgv` |
| `area` | Mindestfläche oder maximale Fläche | `ha`, `ar`, `m2` |
| `stocking_density` | Besatz bezogen auf eine Fläche | `gv/ha`, `rgv/ha`, `head/ha`, `head/100m2`, `tree/ha` |
| `date` | Termin oder Zeitraum eines Vorgangs | `date` |
| `duration` | Dauer einer Verpflichtung oder Tätigkeit | `day`, `working_day`, `month`, `year`, `hour` |
| `percentage` | Anteil | `percent` |
| `length`, `distance` | Länge, Breite oder Abstand mit konkret bezeichnetem Bezug | `mm`, `cm`, `m`, `km` |
| `count` | Anzahl anderer Objekte | `count`, `tree` |
| `frequency` | Häufigkeit einer Tätigkeit mit beschriebenem Bezug | passende Zähleinheit und `aggregation` |
| `nutrient` | Stoffmenge oder flächenbezogene Ausbringungsmenge | `kg`, `kg/ha`, `kgN/ha`, `t/ha` |

Ein Zahlenwert aus einem Erlassdatum, einem Paragraphenverweis oder einem Prämiensatz ist keine Flächen- oder Tierzahlauflage. Typisierung setzt voraus, dass Gegenstand, Einheit und Geltung im Quelltext bestimmbar sind. Geldbeträge werden in `payments` erfasst; die Fläche, auf die sich ein Eurobetrag bezieht, erzeugt nicht automatisch eine Flächengrenze.

| `operator` | Bedeutung im Erfüllungsmodus |
| --- | --- |
| `gte` | Eingabewert ist mindestens `value`. |
| `gt` | Eingabewert ist größer als `value`. |
| `lte` | Eingabewert ist höchstens `value`. |
| `lt` | Eingabewert ist kleiner als `value`. |
| `eq` | Eingabewert entspricht `value`. |
| `between` | Eingabewert liegt einschließlich beider Grenzen zwischen `value` und `max_value`. |

Zahlen werden als JSON-Zahlen mit Dezimalpunkt gespeichert. Die Eingabe im Dashboard akzeptiert auch ein Dezimalkomma. Für Zahlenvergleiche verwendet die Anwendung eine kleine Toleranz gegen Rundungseffekte.

### 4.2 Warum 12 Tiere die Auflage „mindestens 10“ finden

Im Modus **„Wert erfüllt die einzelne Bedingung“** wird der eingegebene Wert in die gespeicherte Regel eingesetzt. Bei A27 passen `12 head` zu `gte 10 head`; `9 head` passen nicht. Der Suchmodus verlangt nicht, dass die Zahl 12 wörtlich im PDF vorkommt.

Tierart, Merkmal, Bezug, Einheit und Zahlenwert einer Filterbedingung müssen gemeinsam zu derselben gespeicherten Bedingung passen. Eine Mindestzahl für Rinder darf daher keinen zahlenbezogenen Treffer für Ziegen erzeugen. Mehrere hinzugefügte Filterbedingungen werden auf Maßnahmenebene mit UND verknüpft; jede darf durch eine andere Auflage erfüllt sein.

Die weiteren Modi suchen nach dem **gespeicherten Grenzwert**: `threshold_eq`, `threshold_gte` und `threshold_lte` vergleichen `value` mit der Eingabe. Bei einer Spanne ist dies der untere gespeicherte Wert, nicht eine umfassende Prüfung des gesamten Intervalls.

Im A27-Beispiel handelt es sich um eine gemeinsame Mindestzahl für Mutterschafe und Mutterziegen. Es werden keine zwei voneinander unabhängigen Mindestbestände von jeweils zehn Tieren modelliert. `logic_group` hält diese Zusammengehörigkeit fest. Das aktuelle Modell rechnet jedoch keine vollständigen Tierbestandsaufstellungen aus und wertet keine beliebigen logischen Gruppen automatisch aus. Auch „Jahresdurchschnitt“ wird dokumentiert; eine Zeitreihe zur Berechnung dieses Durchschnitts ist nicht Teil des Filters.

### 4.3 Tierart ohne Zahlenwert

Die reine Auswahl einer Tierart soll auch Maßnahmen finden, deren Text diese Tierart nennt, ohne eine Mindestanzahl festzulegen. Dafür gibt es neben `constraints[].animal_types` und `animal_labels` zwei weitere Erfassungswege:

- Auf einer Auflage: `animals`, beispielsweise `[{"id":"goat","label":"Ziege"}]`.
- Auf einer Maßnahme: `animal_types: ["goat"]`, optionale `animal_labels` und `animal_source_refs`, beispielsweise `{"goat":["a-…"]}` für den dazugehörigen Beleg.

`animal_types` verwendet normalisierte IDs wie `sheep`, `goat` oder `cattle`. `animal_labels` bewahrt konkrete Bezeichnungen wie „Mutterschaf“ oder „Mutterkuh“. Die Anwendung stellt vorhandene IDs und Bezeichnungen als Auswahlmöglichkeiten bereit und kennt einige ausdrücklich hinterlegte Zuordnungen von Bezeichnungen zu Tiergruppen. Sie ist keine vollständige biologische Taxonomie mit automatischer Vererbung aller Oberbegriffe.

Bei Auflagen ist `animals` der unterstützte zusätzliche Weg für reine Tierarttreffer; alleinige zusätzliche Felder `animal_types` oder `animal_labels` direkt auf der Auflage ersetzen dieses Feld nicht. Ohne belegte Zahl darf keine künstliche Bedingung wie „mindestens 0 Tiere“ angelegt werden. Sobald eine Zahl eingegeben wird, benötigt die Suche eine dazu passende typisierte Bedingung.

### 4.4 Maßeinheiten bleiben fachlich getrennt

Für Mengenfilter sind folgende Umrechnungen implementiert:

- `ha`, `ar` und `m2` werden ineinander umgerechnet: 1 ha = 100 ar = 10.000 m².
- `head` und `animal` werden als gleichwertige Tierzahleinheiten behandelt.
- `mm`, `cm`, `m` und `km` werden über ihre metrischen Faktoren umgerechnet.
- `kg` und `t`, `l` und `m3` sowie `kg/ha`, `t/ha` und `g/m2` haben jeweils eigene kompatible Umrechnungsgruppen.
- `minute`, `hour`, `day` und `week` werden mit festen Faktoren umgerechnet. Eine Woche entspricht sieben Tagen.
- Gleiche Einheiten können unmittelbar verglichen werden.

Andere unterschiedliche Einheiten werden nicht automatisch umgerechnet. Insbesondere bleiben GV und RGV, Tiere und Großvieheinheiten, Bäume und Tiere sowie Bestandszahlen und Besatzdichten getrennt. `tree/ha` ist weder `tree` noch `head`; `gv/ha` ist nicht `rgv/ha`. Kalendermonate und Kalenderjahre werden wegen ihrer unterschiedlichen tatsächlichen Länge nicht in Tage umgerechnet. Neue Einheiten erfordern bewusst ergänzte Anzeige- und Vergleichsregeln in `model.js`.

`working_day` bezeichnet **Werktage**. Diese Einheit bleibt von `day` für Tage getrennt und wird auch nicht in Wochen, Stunden oder Minuten umgerechnet. Eine Ausnahme „höchstens fünf Werktage vor dem Tabellentermin“ trägt deshalb `kind: "duration"`, `operator: "lte"`, `value: 5` und `unit: "working_day"`, verbunden mit ihrem relativen Termin und den Genehmigungsbedingungen. Ein Kalenderdatum wird daraus nur dann ableitbar, wenn die für den konkreten Fall maßgeblichen Kalenderregeln zusätzlich bestimmt sind; der Mengenfilter führt diese Kalenderberechnung nicht durch.

### 4.5 Wiederkehrende und absolute Termine

Ein jährlicher Schnitttermin wird als `MM-DD` gespeichert, beispielsweise `06-15`; ein konkretes Antrags- oder Verpflichtungsdatum als `YYYY-MM-DD`, beispielsweise `2023-05-15`. Beide verwenden `dimension: "date"` und `unit: "date"`. `subject` und `context` unterscheiden den Vorgang, auf den sich das Datum bezieht.

Bei einem wiederkehrenden Termin verwendet die Suche Monat und Tag der Datumseingabe; das eingegebene Jahr wird für diese Bedingung ignoriert. Ein absolutes Datum verlangt eine vollständige Datumseingabe. `gte` und `lte` bedeuten entsprechend „am oder nach“ beziehungsweise „am oder vor“ dem gespeicherten Termin. Ein jährliches `between`-Intervall kann über den Jahreswechsel reichen, beispielsweise `11-01` bis `02-15`; beide Grenzen sind eingeschlossen. Relative Regeln wie „sechs Wochen nach dem ersten Schnitt“ benötigen weiterhin ihren vollständigen Text und werden nicht allein durch ein Kalenderdatum berechnet.

## 5. Prämien, Varianten und Prämienfilter

Eine Maßnahme kann mehrere Prämieneinträge haben. Jeder Eintrag besitzt eine katalogweit eindeutige `id` und eigene `source_refs`. `amount`, `unit`, `basis` und `period` beschreiben zusammen die Bedeutung des Satzes. Beispielsweise bedeutet `amount: 110`, `basis: "area"`, `unit: "ha"`, `period: "year"` eine jährliche flächenbezogene Prämie von 110 Euro je Hektar.

| Feld | Bedeutung |
| --- | --- |
| `label`, `conditions` | Name der Variante und Voraussetzungen ihrer Anwendung. |
| `amount` | Bezifferter Satz als Zahl; `null` bei unbekanntem oder nicht eindeutig beziffertem Betrag. Eine echte Null bedeutet ausdrücklich null. |
| `amount_max` | Obere Grenze einer Spanne beziehungsweise ein dokumentierter Höchstwert. |
| `currency` | Im Schema `EUR`. |
| `basis` | Bezugsgröße, beispielsweise `area`, `animal`, `tree`, `length`, `volume`, `operation` oder `cost`. |
| `unit` | Einheit der Bezugsgröße, etwa `ha`, `head`, `rgv`, `tree`, `m`, `m3` oder `operation`. |
| `period` | Zahlungszeitraum, insbesondere `year` oder `once`. |
| `kind` | Fachliche Rolle des Eintrags. |

Die Rollen unterscheiden `base` als Grundprämie, `variant` als Alternative, `addon` als Zusatzprämie, `cap` als Förderhöchstbetrag sowie `deduction` oder `reduction` als Abzug. Für Kostenförderungen werden `unit: "percent"` oder `unit: "cost"` als Prozent der förderfähigen Kosten angezeigt; sie sind kein Eurobetrag je Fläche.

Ein unbekannter Betrag mit lediglich `amount_max` wird als möglicher Einzelfall-Höchstbetrag angezeigt. Er wird nicht als sicher bezifferte Prämie im Betragsfilter behandelt. Auch Förderhöchstbeträge und Abzüge erzeugen keine gewöhnlichen Prämientreffer.

Für Übersichtsangaben und Prämienfilter verwendet `mainPayments()` bezifferte Grundprämien und Varianten. Zusätze werden dabei ausgeklammert, wenn die Maßnahme eine eigene Grundprämie oder Variante hat. Besteht eine eigenständige Ergänzungsmaßnahme ausschließlich aus Zusätzen, kann deren eigener Satz gefunden werden. Eine kleine Zusatzprämie zu einer vorhandenen Grundprämie erscheint somit nicht irreführend als niedrigste Gesamtprämie der Maßnahme.

Die Betragsuche verlangt, dass mindestens ein solcher Eintrag zu Bezugsgröße, Einheit und Zahlungszeitraum passt und sich mit der gewählten Betragsspanne überschneidet. Die Einheiten werden im Prämienfilter exakt ausgewählt; die Umrechnung von Flächenmengen aus Abschnitt 4 wird hier nicht auf Prämiensätze angewandt. Die Übersicht kann eine Spanne über alternative Sätze derselben Einheit und desselben Zahlungszeitraums zeigen. Diese Spanne stellt keine Summe aller Varianten dar.

## 6. Beziehungen und sichere Kombinationsberechnung

### 6.1 Richtung, Geltung und Belegstatus

Eine Beziehung hat `id`, `from`, `to`, `type`, `status`, `description` und `source_refs`. Sie kann zusätzlich den Geltungsbereich (`scope`), die Dokumentfassung und eine Berechnungsregel enthalten. Ihre Quellen müssen die konkrete Beziehung tragen; allein die Existenz beider Maßnahmen in derselben PDF genügt dafür nicht.

| `type` | Bedeutung und Richtung |
| --- | --- |
| `combinable` | Dokumentierte oder zu prüfende Kombination des Paares. Der gespeicherte Geltungsbereich bleibt entscheidend. |
| `incompatible` | Ausschluss der Kombination unter den beschriebenen Bedingungen. |
| `extends` | `from` ist die Ergänzung; `to` ist die ergänzte Grundmaßnahme. |
| `modifies` | `from` passt die unter `to` bezeichnete Maßnahme an. |
| `requires` | `from` setzt die unter `to` bezeichnete Maßnahme voraus. |
| `same_measure` | Verknüpfte weitere Erscheinung derselben fachlichen Maßnahme. |
| `successor` | `from` ist die spätere, `to` die frühere Maßnahme. Eine fachliche Vermutung erhält keinen dokumentierten Rechtsnachfolgestatus. |

`status: "documented"` bezeichnet einen Quellenbeleg; `inferred` einen fachlichen Zuordnungsvorschlag; `unresolved` eine offene Zuordnung. `scope` unterscheidet insbesondere `same_area`, `same_operation`, `same_animal` und `unspecified`. Kombinierbarkeit im selben Betrieb ist keine pauschale Freigabe auf derselben Fläche.

Wird auf eine noch nicht als Datensatz vorhandene Maßnahme verwiesen, sind `to: null` und `target_external` mit Code, Titel und gegebenenfalls Programm vorgesehen. Beim späteren Ergänzen kann der Verweis auf die neue ID umgestellt werden. Das Fehlen einer Beziehung bedeutet weder „erlaubt“ noch „ausgeschlossen“.

Alternativgruppen können über `logic_group` und `group_rule` dokumentiert werden; beispielsweise kann eine von mehreren Voraussetzungen genügen. Die einzelnen Gruppenverweise dürfen nicht als kumulative Verpflichtung gelesen werden. Die Anwendung zeigt solche Hinweise, besitzt aber keinen allgemeinen Regelinterpreten für beliebig verschachtelte Gruppen.

Für widersprüchliche Quellen bleiben getrennte Relationen mit `edition`, `source_version`, Quellenbelegen und gegebenenfalls `conflict_group` erhalten. Die Kombinationsübersicht stellt dokumentierte Erlaubnis und Ausschluss für dasselbe Paar als bedingten Fall dar. Eine fachliche Auflösung des Konflikts erfolgt nicht automatisch.

### 6.2 Berechnungsmodi

`combination` beschreibt ausschließlich eine belegte Berechnungsregel. Ein Matrixsymbol ist nach der Legende seiner konkreten Tabelle auszulegen. Ein Kürzungssymbol ohne bezifferten Abzug reicht nicht aus, um eine Gesamtprämie zu errechnen.

| `combination.mode` | Rechenverhalten |
| --- | --- |
| `sum` | Zwei passende ausgewählte Sätze addieren, wenn die Addition dokumentiert ist. |
| `deduction` | Zwei passende Sätze addieren und `adjustment` abziehen. |
| `higher_only`, `only_higher`, `max` | Nur den höheren der beiden Sätze verwenden. |
| `explicit_total` | Einen in der Quelle ausdrücklich genannten Gesamtbetrag aus `total`, `unit` und `period` anzeigen. |
| `not_determined` | Keine gesicherte Gesamtprämie berechnen. |

Bei `deduction` wird `adjustment` als **positiver abzuziehender Betrag** gespeichert. Ein Abzug von 30 Euro ist `adjustment: 30`, nicht `-30`. So ergibt ein ausdrücklich belegtes Rechenbeispiel mit 273 und 70 Euro je Hektar und Jahr bei einem Abzug von 30 einen Gesamtsatz von 313 Euro je Hektar und Jahr. Ein optionales `source_adjustment` kann eine Schreibweise aus der Quelle für die Nachvollziehbarkeit bewahren; die Berechnung verwendet `adjustment`.

Außer beim ausdrücklich gespeicherten Gesamtbetrag setzt die Berechnung zwei bezifferte, eindeutige Prämiensätze voraus. Einheit, Zahlungszeitraum und Währung müssen übereinstimmen. Echte Betragsspannen erzeugen keinen scheinbar exakten Gesamtbetrag. Nicht bestätigte Beziehungen und nicht bezifferte Kürzungen liefern einen entsprechenden Hinweis anstelle einer Zahl.

`combination.payment_ids` begrenzt die Regel auf zulässige Prämieneinträge. Beide ausgewählten IDs müssen in dieser Liste stehen. Das verhindert etwa, dass ein bereits reduzierter Öko-Kombinationssatz erneut gekürzt oder eine nur für Talflächen belegte Regel auf eine Almvariante angewandt wird. Die Liste ist eine Freigabe einzelner IDs, keine vollständige Tabelle beliebiger zulässiger Variantenpaare. Bei komplexeren Variantenabhängigkeiten sind getrennte, eng beschriebene Regeln oder ein Verzicht auf automatische Berechnung erforderlich.

Die automatische Vergleichbarkeitsprüfung ersetzt nicht die fachliche Prüfung von `conditions`, `scope`, `basis` und Fassung. Insbesondere dürfen kostenbezogene Prozentwerte nicht als Eurobeträge addiert werden. Unterschiede, die sich nicht bereits in Einheit oder Zahlungszeitraum zeigen, müssen bei der Erfassung durch passende Variantenfreigaben und eine hinreichend enge Regel berücksichtigt werden. `explicit_total` wird direkt aus der Relation angezeigt und muss deshalb den belegten Fall eindeutig beschreiben.

Das Rechenmodell behandelt einzelne Paare. Es summiert weder automatisch alle Aufschläge noch prüft es die Zulässigkeit eines beliebigen Pakets aus mehreren Maßnahmen. Reicht der Beleg nur für die Kombinierbarkeit, bleibt `mode: "not_determined"` sachgerecht.

## 7. Quellenverweise, Annotationen und Bounding Boxes

### 7.1 Vom Feld zur Originalstelle

`source_refs` enthält Annotation-IDs. Eine Annotation verbindet eine Angabe mit einer physischen PDF-Seite und einem oder mehreren Rechtecken. Beispielsweise liegt der Beleg der A27-Tierzahl in folgendem Ausschnitt der Annotationsstruktur:

```json
{
  "id": "a-840058164e469d42",
  "doc": "doc-02",
  "page": 6,
  "boxes": [[297.58, 671.84, 533.3, 694.12]],
  "quote": "Im Jahresdurchschnitt müssen mindestens 10 Mutterschafe/-ziegen im Betrieb gehalten werden.",
  "owners": [
    {
      "measure_id": "by-2007-a27-2012",
      "field_id": "req-e5e1b87917e61888",
      "kind": "requirement",
      "label": "Mindestbestand im Jahresdurchschnitt"
    }
  ]
}
```

Das Beispiel ist für die Lesbarkeit gekürzt; insbesondere können tatsächliche PDF-Zeilenumbrüche und weitere Eigentümerzuordnungen im Originaldatensatz enthalten sein. `quote` dient der Nachvollziehbarkeit. Zur Positionierung verwendet die Anwendung die gespeicherten Rechtecke und führt keine erneute Textsuche aus.

`owners` ordnet die Fundstelle einem oder mehreren Maßnahmenfeldern zu. `field_id` kann etwa `title`, eine Auflagen-ID, eine Prämien-ID oder eine Beziehungs-ID sein. `kind` beschreibt die Art. Eine gemeinsame Tabellenzelle oder allgemeine Bedingung kann mehrere Zuordnungen besitzen. Beim Ergänzen eines Quellenverweises sind deshalb sowohl die Referenz am Feld als auch die passenden Zuordnungen in der Annotation zu pflegen.

Eine Angabe kann mehrere `source_refs` besitzen. Sie werden weder auf den ersten Treffer reduziert noch allein wegen gleicher Zitate zusammengelegt: Einleitung, Tabellenkopf, Einzelpunkt, Fußnote oder alternative Dokumentfassung können getrennte Belegstellen beitragen. Ob ihre Inhalte gemeinsam gelten oder alternative Fassungen darstellen, muss durch Text, Geltungsbereich und Regeln geklärt sein; mehrere Referenzen erzeugen keine automatische UND-Verpflichtung.

Bei strukturierten Fakten und Regeln unterscheiden sich drei Quellenfelder: `evidence.source_refs` bezeichnet die zum Aufruf verwendeten Belege, `parent_source_refs` bewahrt die übergeordneten Ausgangsannotationen und `context_source_refs` kennzeichnet zusätzlich benötigte Einleitungen oder Überschriften. Die [Faktenverankerung](../tools/anchor_semantic_facts.py) führt spezifische Faktenanker und `context_source_refs` in der aktiven Quellenliste zusammen. Dadurch bleiben Einzelpunkt und einleitender Verpflichtungs- oder Erlaubniskontext gemeinsam erreichbar, auch wenn sie auf unterschiedlichen Seiten liegen. Der gezielte Textausschnitt des Fakts bleibt weiterhin durch `source_span` und `quote` bestimmt.

### 7.2 Koordinatensystem

`page` zählt die physischen PDF-Seiten ab 1. Eine aufgedruckte Seitenzahl kann davon abweichen. Ein Rechteck wird als `[x0, y0, x1, y1]` in PDF-Punkten gespeichert, passend zu `documents[].pages[].width` und `height`:

- Ursprung ist die linke obere Ecke der dargestellten Seite.
- x wächst nach rechts, y nach unten.
- Es gilt `0 ≤ x0 < x1 ≤ width` und `0 ≤ y0 < y1 ≤ height`.
- Mehrere getrennte Zeilen oder Tabellenzellen können mehrere Rechtecke derselben Annotation auf derselben Seite erhalten.
- Fundstellen über mehrere Seiten erhalten separate Annotationen, auf die dasselbe Feld gemeinsam verweist.

Rechtecke sollten die tatsächlich belegende Information eng umfassen. Ein großes Rechteck über zwei Spalten hinweg ordnet sonst auch fremde oder noch nicht erfasste Informationen scheinbar derselben Maßnahme zu.

Der [PDF-Viewer](../web/js/pdf-viewer.js) rendert das Original mit der lokal mitgelieferten PDF.js-Bibliothek und legt die Rechtecke proportional zur gespeicherten Seitengröße darüber. Sie bleiben dadurch beim Zoomen an der Stelle. Die Original-PDF wird nicht umgeschrieben. Für gedrehte neue PDFs müssen Koordinaten und gespeicherte Seitengröße zur dargestellten Ausrichtung passen; eine aus dem Extraktionswerkzeug übernommene Rotation ersetzt keine visuelle Prüfung beziehungsweise nötige Koordinatentransformation.

Ein Klick auf eine belegte Angabe öffnet die PDF, springt zur ersten Fundstelle und markiert ihre Annotationen. Bei mehreren Quellen kann „Weitere Fundstelle“ zur nächsten springen, gegebenenfalls in einem anderen Dokument. Fehlt ein Beleg, lässt sich keine präzise Fundstelle vortäuschen.

### 7.3 Farben und Mehrfachzuordnungen

| Kategorie | Farbe | Bedeutung aus Sicht der geöffneten Maßnahme |
| --- | --- | --- |
| `selected` | Gelb/Orange | Die gerade ausgewählte Angabe. |
| `current` | Blau | Andere Angaben der aktuellen Maßnahme. |
| `extends` | Violett | Angaben einer Maßnahme, die die aktuelle Maßnahme ergänzt oder ändert. |
| `base` | Rosa | Angaben einer Maßnahme, die durch die aktuelle Maßnahme ergänzt oder geändert wird. |
| `compatible` | Grün | Angaben einer dokumentiert kombinierbaren Maßnahme, ohne gleichzeitig dokumentierten Ausschluss des Paares. |
| `other` | Grau | Angaben anderer zugeordneter Maßnahmen. |

Hat dieselbe Annotation mehrere Zuordnungen, gilt die Priorität `selected`, `current`, `extends`, `base`, `compatible`, `other`. Ein Klick auf die Markierung zeigt ihre Eigentümerzuordnungen. Beziehungsspezifische Farben verwenden dokumentierte Beziehungen; fachliche Vermutungen erhalten diese Farben nicht.

Bei vollständig eingeschalteter Legende zeigen unmarkierte Bereiche, dass dafür keine sichtbare Annotation im aktuellen Datenbestand vorliegt. Sie beweisen weder die Irrelevanz der Passage noch die Vollständigkeit der übrigen Erfassung. Ausgeschaltete Kategorien können ebenfalls unmarkiert erscheinen.

## 8. CAPRI- und JRC-Klassifikationen

Klassifikationen werden getrennt vom Quellwortlaut gepflegt. Ein Eintrag in `classifications` benennt `scheme` (`capri` oder `jrc`), `class_ids`, `status`, `rationale` und `source_refs`. Mehrfachzuordnungen sind zulässig. `taxonomy_url` und `taxonomy_version` benennen die verwendete Codeliste beziehungsweise deren Stand. Jeder zugeordnete Code muss in der entsprechenden Liste in `vocabularies.json` vorkommen; für die Darstellung enthält ein Vokabulareintrag neben seiner `id` eine verständliche `label`.

| Status | Verwendung |
| --- | --- |
| `source` | Die Klassifikation ist ausdrücklich in der Quelle angegeben. |
| `proposed` | Aus belegten Inhalten abgeleiteter, noch nicht freigegebener Vorschlag. |
| `mapped-verified` | Fachlich geprüfte Zuordnung. |
| `mapped-uncertain` | Unsichere Zuordnung. |
| `mapped-added` | Ergänzte Zuordnung mit dokumentierter Begründung. |
| `unresolved` | Keine belastbare Zuordnung; `class_ids` kann leer bleiben. |
| `not_applicable` | Die Klassifikation ist für den betreffenden Fall nicht anwendbar. |

Die Begründung muss erklären, welche belegte Bewirtschaftung oder Landnutzung die Zuordnung trägt. Bei einem Vorschlag belegt der PDF-Verweis diese fachliche Grundlage; er behauptet nicht, dass der CAPRI- oder JRC-Code selbst in der Förderrichtlinie steht. Die Herkunft der Taxonomie und die Herkunft der Maßnahmeninformation sind getrennte Nachweise.

Bei mehreren Codes kann `evidence_by_class` gezieltere Belege enthalten, beispielsweise `[{"class_id":"CODE_A","source_refs":["a-…"]}]`. Der Klick auf den jeweiligen Code verwendet dann dessen eigene Belege; sonst werden die gemeinsamen `source_refs` der Klassifikation verwendet. Die referenzierte `class_id` muss bereits in `class_ids` zugeordnet sein.

Optionale `classification_hints` halten Vorarbeiten wie Praxisbegriffe oder Landnutzungshinweise fest. Sie sind keine freigegebenen Klassifikationen und werden nicht als eigenständige Codezuordnungen gefiltert. Die Codefilter verwenden ausschließlich `classifications[].class_ids`; der Statusfilter ermöglicht eine weitere Einschränkung. Ohne Statusauswahl können auch ausdrücklich gekennzeichnete Vorschläge Treffer liefern. Neue Codes oder Taxonomiefassungen sind deshalb kontrolliert und mit nachvollziehbarer Begründung zu ergänzen.

## 9. Weitere PDFs, Maßnahmen und Perioden ergänzen

Die folgenden Schritte erfolgen im vollständig entpackten Projekt. Befehle werden aus dessen Wurzelverzeichnis ausgeführt.

1. **Quellumfang und Fassung bestimmen.** Bundesland, Förderperiode, Dokumentstand und gegebenenfalls getrennte Anlagen feststellen. Vorhandene Einträge in `regions.json` und `periods.json` verwenden oder ergänzen. Eine neue leere Periode benötigt noch keine künstlichen Maßnahmen-Datensätze.
2. **Original-PDF ablegen.** Die unveränderte Datei unter `web/pdf/` mit stabiler Dokument-ID speichern. In `documents.json` Titel, Originalname, relative URL, SHA-256-Prüfsumme, Seitenzahl und die Geometrie jeder physischen Seite ergänzen. Seitenbereiche unterschiedlicher Fassungen beschreiben.
3. **Fundstellen vorbereiten.** Text- und Zeilenrechtecke extrahieren, ihre Position im PDF prüfen und daraus gezielte Annotationen erstellen. Pro Fundstelle die passenden `owners` und pro Datenfeld die passenden `source_refs` pflegen.
4. **Maßnahmenfassung erfassen.** Eine neue Datei in `data/measures/` anlegen. Quellennahe Titel, Codes, Fassung, Programm und Prämienvarianten verwenden. Abweichende historische Fassungen erhalten eigene IDs. Bestehende gemeinsame Auflagen nur dann wiederverwenden, wenn Text und Geltung passen.
5. **Auflagen typisieren.** Vollständigen Text erhalten; Mengen, Tierarten, Einheiten, Termine, Operatoren und Bezüge nur bei belegter Bedeutung strukturieren. Tierarten ohne Zahl als Tierartangaben erfassen. Numerische Ausnahmen nicht auf unbetroffene Maßnahmen übertragen.
6. **Beziehungen und Klassifikationen ergänzen.** Richtung, Geltungsbereich, Belegstatus und Fassung festhalten. Variantenfreigaben und positive Kürzungsbeträge prüfen. Klassifikationscodes zunächst als begründeten Vorschlag kennzeichnen, sofern keine entsprechende Prüfung oder ausdrückliche Quellenangabe vorliegt.
7. **Validieren und im Dashboard prüfen.** Erst Referenzen und Geometrie prüfen, danach den Katalog aufbauen. Neue Quellenaufrufe, relevante Grenzwerte und Kombinationen in der Anwendung ansehen. Bei veränderter Filter- oder Rechenlogik die vorhandenen Entwicklungstests ausführen und gezielt um den neuen fachlichen Fall ergänzen.

### Optionales Werkzeug für die PDF-Erfassung

Das Dashboard benötigt keine zusätzliche Python-Bibliothek. Für die redaktionelle Erfassung neuer PDFs kann das Werkzeug [index_pdf.py](../tools/index_pdf.py) optional PyMuPDF verwenden:

```sh
python -m pip install pymupdf
python tools/index_pdf.py web/pdf/doc-neu.pdf work/doc-neu-index.json
```

Das Werkzeug liefert physische Seitennummern, Seitengrößen, Rotation sowie Textzeilen und Wörter mit Rechtecken. Die Ausgabedatei muss neu sein; eine bestehende Datei wird nicht überschrieben. Dieser Index ist eine Arbeitshilfe, kein zusätzlicher kanonischer Datenbestand. Das Werkzeug erkennt keine verlässlichen Maßnahmengrenzen, interpretiert keine Prämientabellen und ordnet keine Klassifikationen automatisch zu.

### Prüfen, aufbauen und starten

Nur die kanonischen Daten prüfen:

```sh
python tools/build_catalog.py --check
```

Zusätzlich die Original-PDF-Prüfsummen prüfen, ohne den Browserkatalog zu ändern:

```sh
python tools/build_catalog.py --check --verify-pdfs
```

Prüfen und den Browserkatalog neu erzeugen:

```sh
python tools/build_catalog.py --verify-pdfs
```

Das gesamte Projekt lokal starten:

```sh
python start.py
```

Der Start baut den Katalog neu auf, prüft die PDF-Prüfsummen und öffnet einen lokalen HTTP-Server. `python start.py --check` führt nur die Daten- und PDF-Prüfung aus. Die Anwendung wird über HTTP aufgerufen; ein direktes Öffnen von `web/index.html` über `file://` ist für Module, Datenabruf und PDF-Worker nicht vorgesehen.

Für die Entwicklungstests ist Node.js entsprechend [package.json](../package.json) erforderlich; für den normalen Python-Start nicht:

```sh
node --test tests/*.test.mjs
python -m unittest discover -s tests -p 'test_*.py'
```

Ein eigenständiger statischer Export kann in ein separates leeres Zielverzeichnis geschrieben werden:

```sh
python tools/export_static.py export-neu
```

Der Export enthält den erzeugten Browserkatalog, die unveränderten JSON-Quellenkopien unter `data/canonical/`, die PDFs und die lokalen Webressourcen. Er benötigt zur Anzeige einen statischen HTTP-Server und keine Laufzeit-API oder CDN-Verbindung. Die kanonischen Bearbeitungsdateien bleiben Bestandteil des vollständigen Projekts; sie werden nicht durch den Export ersetzt.

## 10. Was die Validierung absichert

Der mitgelieferte Validator prüft insbesondere eindeutige IDs, existierende Maßnahmen-, Auflagen-, Dokument- und Quellenverweise, bekannte Klassifikationscodes, vorhandene Prämieneinheiten und unterstützte Vergleichsoperatoren. Er kontrolliert physische Seiten, nichtleere Rechtecklisten, endliche Koordinaten innerhalb der Seitengrenzen sowie bekannte Maßnahmenzuordnungen. Bei Beziehungen werden Ziele, referenzierte Prämien-IDs und die nichtnegative Schreibweise von Kürzungen geprüft. Mit `--verify-pdfs` werden außerdem die SHA-256-Prüfsummen der Originaldateien verglichen.

Das JSON-Schema beschreibt zusätzlich den strukturellen Vertrag und kann mit einem geeigneten JSON-Schema-Werkzeug oder einer Editorintegration verwendet werden. Der mitgelieferte Python-Validator führt keine vollständige Prüfung sämtlicher Schema-Schlüsselwörter durch. Er ersetzt deshalb weder die Sichtprüfung einer Fundstelle noch die fachliche Kontrolle, dass ein Zahlenwert zur richtigen Maßnahme gehört, dass Varianten rechtlich zusammenpassen oder dass eine Klassifikation zutreffend ist.

Für eine redaktionelle Prüfung sind die wirksamen Grenzen besonders aussagekräftig: beispielsweise 9, 10 und 12 Tiere bei einer Mindestzahl von 10; Termine unmittelbar vor und auf einer Schnittgrenze; dieselbe Fläche in ha und m²; getrennte GV-/RGV-Fälle; sowie eine zulässige und eine nicht gedeckte Prämienvariante derselben Kombination. Auf diese Weise werden tatsächliche Bedeutungsfehler sichtbar, die syntaktisch gültiges JSON allein nicht erkennen kann.

Seit Version 2 prüft der Katalogbau außerdem Fakten- und Regel-IDs, alle AST-Faktverweise, zulässige Faktenarten und Modalitäten, erforderliche Vergleichswerte, die Verknüpfung der Suchfacetten sowie Textspannen und ihre Belegzitate. Das Zitat muss genau dem durch `source_span.start/end` beschriebenen Ausschnitt des vollständigen Auflagentextes entsprechen. Der Test der Rekonstruktion entfernt den Quelltext und alle Belegzitate des EA-Beispiels und prüft die weiterhin darstellbare Bedeutung.

Version 3 ergänzt im Katalogbau die Prüfung bekannter Reviewstatus, nichtleerer Prüfmethoden und Gründe sowie der Quellenverweise übernommener Kontextpräfixe und `evidence.context_source_refs`. Die vollständigen Reviewfelder und die Struktur von Revisionen und Dateimanifest sind zusätzlich im JSON-Schema beschrieben. Die Review-Patches prüfen ursprüngliche Text-Hashes, eindeutige Abdeckung des Ausgangsbestands und exakte Evidenzspannen. Der Kontextbericht dokumentiert Zusammenführungen und entfernte Kontext-IDs. Diese Prüfungen haben unterschiedliche Aufgaben: Ein korrekter SHA-256 bestätigt den Bezug auf denselben Text beziehungsweise dieselben Dateibytes; die fachliche Richtigkeit einer Interpretation folgt daraus allein nicht.

## 11. Strukturierte Fakten und Regeln ab Version 2

### 11.1 Drei miteinander verbundene Ebenen

Die vollständige Auflage bleibt die redaktionelle Einheit. In ihr liegen drei getrennte, über stabile IDs und Textpositionen verbundene Ebenen:

| Ebene | Inhalt | Zweck |
| --- | --- | --- |
| `text`, `source_refs`, `source_segments` | Vollständiger belegter Auflagentext, gegebenenfalls mit zugeordneter Quelleinleitung, und seine PDF-Stellen | Nachprüfen und spätere fachliche Ergänzung |
| `structured.facts`, `structured.rules` | Typisierte Aussagen und ihre Verknüpfung | Bedeutung ohne erneute Auswertung des Quelltextes darstellen |
| `constraints` mit `fact_id` | Suchbare Projektionen der Mengen-, Zeit- und Tierfakten | Bestehende Filter weiterverwenden und präzise Quellen öffnen |

`structured` besitzt `schema_version: "2.0"`, einen Erfassungsstatus, `facts`, `rules`, `residual_spans` und einen `coverage_note`. `partial` bedeutet teilweise strukturiert. `curated` bezeichnet einen gezielt modellierten Abschnitt; es ist keine fachliche Freigabe. Wenn noch Restspannen vorliegen, zeigt die Anwendung auch bei `curated` weiterhin **Teilweise strukturiert** an. So wird eine ausführliche Modellierung nicht versehentlich als vollständig dargestellt.

Eine Restspanne nennt `start`, `end` und `reason`. Sie kann auf noch nicht modellierte Bedeutung, externe Voraussetzungen oder nicht auflösbare Rückverweise hinweisen. Quelltextabdeckung und semantische Vollständigkeit sind verschieden: Eine vollständig zitierte Textspanne beweist nicht, dass jede Bedingung darin bereits formalisiert ist.

`review` ergänzt diese Ebenen um den Stand der Einzelprüfung. Das Ergebnis `reviewed_structured` wird nicht in `curated` umbenannt und löscht keine Restspannen. Ebenso kann ein begründet mit `reviewed_no_fact` abgeschlossener Text bei einer leeren Faktliste bleiben. Die Gründe in `review.reason` und die semantischen Restangaben sind gemeinsam zu lesen; ihre Felder haben unterschiedliche Bedeutungen.

### 11.2 Vertrag eines Fakts

| Feld | Bedeutung |
| --- | --- |
| `id` | Innerhalb der Auflage eindeutige, stabile Faktenkennung |
| `kind` | `quantity`, `date`, `duration`, `frequency`, `action` oder `category` |
| `subject: {id, label}` | Fachlicher Gegenstand, etwa ungemähter Flächenanteil oder Meldetermin |
| `operator` | Vergleich oder Tätigkeit: etwa `gte`, `gt`, `between`, `required`, `prohibited`, `permitted` |
| `value`, `max_value`, `unit`, `dimension` | Grenze, Spanne und Maßeinheit; Datum als `MM-DD` oder `YYYY-MM-DD` |
| `value_label` | Lesbare Bezeichnung eines kategorialen Codes; der Code bleibt in `value` erhalten |
| `modality` | `obligation`, `prohibition`, `permission`, `condition`, `consequence`, `definition` oder `exception` |
| `context`, `aggregation` | Suchbarer Bezug und Angaben wie Jahresdurchschnitt |
| `animal_types`, `animal_labels` | Normierte Tiergruppen und quellnahe Tierbezeichnungen |
| `temporal` | Wiederholung, Jahresversatz, Bezugszeitraum, relative Tätigkeit oder Beginn/Ende durch ein Ereignis |
| `scope` | Betrieb, Bezugsfläche, ausgeschlossene Flächenteile sowie Zähler und Nenner eines Anteils |
| `applies_to` | Geltung für bestimmte Maßnahmencodes oder ausdrücklich ausgenommene Codes |
| `actor`, `recipient`, `communication` | Zuständigkeit, Meldungsempfänger und beispielsweise Schriftform |
| `legal_basis`, `legal_basis_logic` | Typisierte Rechtsverweise und deren UND-/ODER-Verknüpfung |
| `affects_fact_ids` | Andere Fakten, deren Inhalt durch eine Handlung verändert wird, etwa die betroffene Frist |
| `evidence` | Exakte Textspanne, wörtliches Zitat, PDF-Referenzen und gegebenenfalls zusätzliche `context_source_refs` |
| `extraction` | Extraktionsverfahren und Einschätzung seiner Verlässlichkeit |

Die Felder `temporal.period: {value, unit}` und `temporal.recurrence` sind unabhängig. Beispielsweise bedeutet eine Mindesthäufigkeit von zwei Jahren innerhalb eines Fünfjahreszeitraums etwas anderes als zwei Schnitte jährlich. `year_offset: 1` bewahrt einen Termin im Folgejahr. `scope.numerator: "unmown_enrolled_area"` und `denominator: "entire_plot_area"` halten fest, dass 20 Prozent an der gesamten Feldstücksfläche gemessen werden.

Codes, Zahlen und kurze Begriffe sind die inhaltlichen Bestandteile. `evidence.quote` dient nur als Beleg. Die Rekonstruktion in `web/js/semantics.js` verwendet weder `requirement.text` noch Belegzitate und fällt bei einer Modelllücke auch nicht heimlich auf diese Texte zurück.

### 11.3 Logik wird ausdrücklich gespeichert

Die Ausdrucksknoten sind:

```json
{"op": "fact", "fact_id": "fact-id"}
{"op": "all", "args": [{"op": "fact", "fact_id": "a"}, {"op": "fact", "fact_id": "b"}]}
{"op": "any", "args": [{"op": "fact", "fact_id": "a"}, {"op": "fact", "fact_id": "b"}]}
{"op": "not", "arg": {"op": "fact", "fact_id": "a"}}
```

Darauf bauen Regeln mit `kind: "if"` und `condition`/`then`, `kind: "unless"` und `body`/`exception` oder `kind: "require"` mit `body` auf. Jede Regel hat eine eigene ID und einen Beleg. Eine Anordnung mehrerer Chips erzeugt noch keine UND-Verknüpfung; diese muss als Ausdruck hinterlegt sein.

Eine notwendige Bedingung wie „nur dann ist eine Zuwendung möglich“ wird in Richtung **Zuwendung möglich ⇒ Bedingung erforderlich** gespeichert, gekennzeichnet durch `implication: "necessary_condition"`. Die Umkehrung wäre eine unzulässige Förderzusage. Eine Ausnahme muss außerdem in den zugehörigen Regelpfaden erhalten bleiben; eine parallel hinzugefügte unbedingte Pflicht darf sie nicht wieder aufheben. Unbekannte Inhalte, etwa eine im Einzelfall von der Behörde verschobene Ersatzfrist, erhalten keinen erfundenen Wert.

`evaluateAst()` kann vorgegebene Wahrheitswerte einzelner Fakten mit UND, ODER und NICHT verknüpfen. Ein unbekannter Wert bleibt `null`: `wahr UND unbekannt` ist unbekannt, `falsch UND unbekannt` falsch, `wahr ODER unbekannt` wahr. Diese Hilfsfunktion berechnet weder Betriebsdaten noch Bewilligungen. Die Suchoberfläche prüft weiterhin die ausgewählten Einzelmerkmale und zeigt die zugehörigen Regeln zur Einordnung an.

### 11.4 Suchfacetten und Verbotszeiträume

Neue Facetten tragen `fact_id`; gegebenenfalls nennen `condition_rule_ids` die Regeln, in denen der Fakt verwendet wird. Zwei gleich hohe Zahlen mit verschiedenen Bezügen bleiben verschieden: Mahderfüllungsfrist und Meldetermin am 14.03. sind zwei Fakten und zwei suchbare Kontexte.

Der Filter **Bedeutung** berücksichtigt die Modalität. Ohne Auswahl werden alle erfassten Rollen durchsucht. `applies_to` wird auch beim reinen Tierartfilter berücksichtigt, soweit dieser auf einen strukturierten Fakt zugreift. Ein bloßes, untypisiertes Tierwort belegt keine ausgewählte Pflicht oder Erlaubnis.

Bei einem ausdrücklich **verbotenen** Zeitfenster steht `predicate_role: "prohibited_window"` am Fakt beziehungsweise seiner Facette. Im Erfüllungsmodus passt ein Nutzungstermin außerhalb des verbotenen Fensters. Im Grenzwertmodus wird weiterhin nach der tatsächlich im Text genannten Grenze gesucht. Eine Zahl mit Modalität „Verbot“ wird nicht pauschal negiert: Beispielsweise bleiben null erlaubte Anwendungen eine normale Mengengrenze. Ein erlaubter Zeitraum und ein verbotenes Zeitfenster dürfen nicht ihre Bedeutung tauschen.

### 11.5 Quellengeometrie und Faktenanker

Die PDF-Koordinaten bleiben in PDF-Punkten mit Ursprung links oben gespeichert. `boxes` kann viele enge Textrechtecke enthalten. `original_boxes` bewahrt bei verfeinerten Altannotationen den vorherigen Stand; `text_runs` verbindet jedes neue Rechteck mit dem zugehörigen tatsächlichen PDF-Text. Die Geometrie folgt den gedruckten Zeichen und Zeilen statt dem umspannenden Absatzrechteck.

Für einen Fakt gleicht `tools/anchor_semantic_facts.py` den vollständigen Auflagentext mit den gespeicherten PDF-Textsegmenten ab. Es bestimmt danach über die exakte Textspanne die beteiligten Quellzeilen. Ein sicher zugeordnetes Ergebnis erhält `locator_status: "aligned_source_lines"` und eigene Quellenannotation-IDs. Bei unzureichender Übereinstimmung bleibt `locator_status: "parent_source"`: Der belegte Quellabschnitt wird geöffnet und die geringere Genauigkeit im Audit festgehalten. Es wird keine Position geschätzt.

Die Fundstelle eines langen Absatzes darf über mehrere Seiten reichen. Eine Faktquelle darf kleiner als die gesamte Auflagenquelle sein. Beides bleibt auf dieselbe Auflage und ihre Maßnahmen zurückführbar. Die PDF-Farben richten sich weiterhin nach der ausgewählten Angabe und den Beziehungen zur aktuell geöffneten Maßnahme.

### 11.6 Erneute Verarbeitung und V3-Audit

Ein normaler Start führt den Katalogbau aus: Er validiert die vorhandenen Daten und erzeugt Browserprojektion sowie kanonische Quellenkopien. Er führt keine neue Einzelprüfung durch. Die redaktionellen Schritte besitzen eigene Berichte und dürfen mit diesem normalen Start nicht gleichgesetzt werden.

Die V3-Revision wird auf dem vorgesehenen V2-Ausgangsbestand in dieser Reihenfolge angewandt:

```bash
# Geschriebene Einzelreviews anhand ihrer ursprünglichen Text-Hashes übernehmen.
python tools/apply_revision_v3.py --reviews

# Belegte Einleitungen, Fortsetzungen und Textreparaturen verbinden.
python tools/apply_revision_v3.py --contexts

# Numerische und zeitliche Suchfacetten aus den geprüften Fakten ergänzen.
python tools/apply_revision_v3.py --facets

# Fakten und Kontextstellen mit den vorhandenen PDF-Zeilen verbinden.
python tools/anchor_semantic_facts.py --dry-run
python tools/anchor_semantic_facts.py --apply

# Aktuelle Daten prüfen und Browserdateien samt Quellenkopien erzeugen.
python tools/build_catalog.py --verify-pdfs
```

Die erstmalige Quellenkontext-Migration mit `--contexts` benötigt PyMuPDF, um zwei nachweislich fehlende Original-PDF-Textstellen exakt zu ergänzen. Im ausgelieferten V3-Projekt ist dieser Schritt bereits angewendet; der normale Starter und der JSON-Katalogbau benötigen weiterhin nur die Python-Standardbibliothek.

[apply_revision_v3.py](../tools/apply_revision_v3.py) übernimmt die bereits geschriebenen Entscheidungen aus `data/review_v3_a.json` und `data/review_v3_b.json`. Es prüft vor der ersten Übernahme den ursprünglichen Texthash und überschreibt keine bereits vorhandenen Fakten. Bereits übernommene Reviews und dokumentierte Kontextreparaturen werden bei Wiederholung nicht nochmals angewandt. Die Hash- und Quellenprüfung ersetzt keine erneute inhaltliche Beurteilung später veränderter Absätze.

| Bericht oder Arbeitsbestand | Zweck |
| --- | --- |
| REVIEW_V3.json (Git-Historie) | Einzelentscheidungen zum ursprünglichen Bestand der zuvor faktenfreien V2-Auflagen. |
| CONTEXT_REPAIRS_V3.json (Git-Historie) | Durchgeführte Textänderungen und aus dem aktiven Bestand entfernte Kontext-IDs mit Zielzuordnung. |
| `data/review_v3_a.json`, `data/review_v3_b.json` | Unveränderte Review-Patches mit ursprünglichen IDs, Hashes, Gründen, Fakten und Regeln. |
| `analysis/review_v3_b/inventory.json` | Original-Snapshot für die Reproduktion des ausdrücklich verfassten Gruppe-B-Patches. |

Die V2-Werkzeuge `refine_sources.py` und `structure_requirements.py` dokumentieren die vorausgehende Geometrie- und Musterextraktion. Eine vollständige erneute Musterextraktion mit `structure_requirements.py --apply` ist kein Aktualisierungsschritt für die geprüfte V3-Semantik: Sie kann Fakten- und Regelstrukturen neu erzeugen, ohne die spätere Einzelprüfung selbst zu wiederholen. Neue fachliche Änderungen werden deshalb gezielt in den kanonischen Auflagen samt Review, Herkunft, Belegen und Regelverknüpfungen gepflegt. Ein geänderter Text benötigt einen neuen dokumentierten Prüfbezug; ein früherer Reviewhash wird nicht als Beleg für einen ungeprüften neuen Wortlaut verwendet.

Nach einer gezielten semantischen Änderung können die Suchfacetten, Faktenanker und Browserdateien erneut erstellt und geprüft werden. Nach einer reinen Anzeigeänderung genügt die technische Prüfung der betroffenen Darstellung. Welche Grenze erneut geprüft werden muss, richtet sich nach der tatsächlichen Änderung, etwa nach einer veränderten Ausnahmeklausel, einem neuen Datumsbezug oder einer korrigierten Einheit.

## Ergänzungen in Version 4

### Quellprüfung und Einzelprüfung bleiben getrennt

`metadata.source_audit` fasst die dokumentierte Seitensichtung zusammen; `documents[].audit` enthält deren Umfang pro PDF. Die physischen Seiten werden ab 1 gezählt. `docs/audit_v4/page_ledger.json` enthält für jede Seite Lesestatus, zusätzliche visuelle Kontrolle, Befunde und Grenzen. Ein gelesener Absatz erhält dadurch nicht automatisch einen anderen `requirements[].review.status`.

Eine V4-Einzelprüfung verwendet `review.method: "pdf_source_audit_v4"`, ein Datum, den Bearbeiter und eine konkrete Begründung. `reviewed_ambiguous` kann trotz sorgfältiger Quellenprüfung bestehen bleiben, beispielsweise bei einem unklaren Flächenbezug oder einer widersprüchlichen Fußnote. `structured.status` beschreibt unabhängig davon den Umfang der Formalisierung.

### Mehrere Fassungen und allgemeine Referenzen

Eine neue Teilfassung erhält eine eigene Maßnahmen-ID und die belegte Ausgabe. `record_scope: "program_group"` kennzeichnet allgemeine Programmbestimmungen, die im vorliegenden Dokument keiner einzelnen codierten Maßnahme entsprechen. Eine solche Gruppe bekommt keinen erfundenen Einzelcode.

`record_scope: "external_program_reference"` kennzeichnet beispielsweise eine bundesweite Ökoregelung, die in einer BY-Kombinationstabelle genannt wird. `geographic_scope: "federal"` hält ihre bundesweite Geltung fest. `region: "BY"` beschreibt hier den Quellen- und Katalogkontext; es bedeutet keine ausschließlich bayerische Förderung. Teilbelege und fehlende Einzelmerkblätter stehen in `extraction_status` und `quality_notes`. Verweise aus verschiedenen Ausgaben bleiben als getrennte Quellenregeln mit sichtbarer Ausgabe erhalten.

Eine leere `payments`-Liste bedeutet, dass kein eigenständiger Fördersatz belegt ist. Mindestzuwendungen, Höchstbeträge oder Werte aus älteren Fassungen füllen diese Lücke nicht. `payment_information` kann den Grund und die zugehörigen Belege festhalten. Eine bloße Titelreferenz begründet keine vollständige Förderfähigkeitsregel.

### Historische Fundstellen

Eine Annotation mit `historical_only: true` und `owners: []` bewahrt eine überholte ursprüngliche Fundstelle für `source_revisions` oder andere Herkunftsverweise. Sie bleibt in der kanonischen JSON-Datei, wird aber weder im PDF gezeichnet noch bei aktiven Zuordnungen mitgezählt. Eine aktive Annotation benötigt mindestens einen existierenden Besitzer; eine historische Annotation darf keinen aktiven Besitzer haben.

`source_revisions` bleibt eine fortlaufende Historie. Jede Revision bewahrt `version`, `original_text`, dessen `original_sha256`, die ursprünglichen `source_refs` und `source_segments` sowie den Änderungsgrund. Segmentgrenzen einer alten Revision beziehen sich auf ihren eigenen Originaltext, nicht auf den heutigen Absatz. Vorherstände und explizite Ersetzungszuordnungen der V4-Prüfung stehen zusätzlich im Auditprotokoll. Stillgelegte Auflagen dürfen nicht weiter als aktive PDF-Besitzer vorkommen.

### Zahlen, Bezugsgrößen und Logik

Die Quellenprüfung erweitert die vorhandenen Muster; das Faktenmodell bleibt Version 2.0. `dimension` unterscheidet beispielsweise tatsächlichen Viehbesatz und die aufgenommene Wirtschaftsdüngermenge. Derselbe Wert mit Einheit `gv/ha` kann unterschiedliche Bezugsflächen haben. `scope.area_basis` erhält diese Fläche, etwa `main_fodder_area` oder `agricultural_area`.

`scope` kann außerdem Messhöhe, Empfänger, Flächenstaffel, Entfernungszone, Unternehmensart oder Geltung für eine Tätigkeit festhalten. `temporal` trennt festen oder wiederkehrenden Termin, Beginn/Ende und relativen Bezug. `working_day` bedeutet **Arbeitstage** und wird nicht in Kalendertage umgerechnet. Nährstoffmengen behalten den genannten Stoff und Zeitbezug in der Einheit, etwa `kg_P2O5/ha/year`.

Alternativen werden ausdrücklich verknüpft. Die belegte KMU-Voraussetzung der historischen Teich-Unterlagen lautet beispielsweise: Beschäftigte unter 250 **UND** (Jahresumsatz höchstens 50 Millionen Euro **ODER** Jahresbilanzsumme höchstens 43 Millionen Euro). Die drei Zahlen allein ersetzen diese Regel nicht. Quellen mit unklarer sprachlicher Negation werden nicht durch eine vermutete logische Fassung überschrieben.

Für Zahlungen bleibt `kind: "cap"` vom regulären Fördersatz getrennt. Im Dashboard ist der Höchstbetrag über **Betragsart → Förderhöchstbeträge** suchbar. `isPayable` schließt Höchstbeträge und Abzüge weiterhin von einer automatischen Addition aus.

### Reproduzierbare Pflege

Die V4-Autorenwerkzeuge liegen unter `tools/audit_v4_*.py`. Sie enthalten die anhand der unveränderten PDF-Ausgaben geprüften Korrekturen und schützen bereits angewendete Patches gegen ein erneutes Überschreiben der Vorherstände. Sie sind keine allgemeine automatische Prüfung später ergänzter Quellen.

Nach einer geprüften Änderung werden die Faktenanker mit `tools/anchor_semantic_facts.py --apply` neu erzeugt. Mehrdeutige Textausrichtungen bleiben als Absatzbeleg erhalten. `tools/finalize_v4.py` konsolidiert ausschließlich die vorhandenen V4-Seitenprotokolle und Zählungen; es prüft keine neue PDF-Ausgabe. `tools/build_catalog.py --verify-pdfs` validiert die Verweise, veröffentlicht die kanonischen JSON-Kopien und schreibt den Browserkatalog. Ein späterer neuer Prüflauf muss sein eigenes Seitenprotokoll erhalten.

Ein unnummerierter `source_context` kann ausdrücklich zugewiesene Behördenfakten enthalten. Dann lautet sein Einzelprüfstatus `reviewed_structured`, und das Dashboard zeigt dessen Fakten/Regeln einschließlich ihrer Sprunganker im Kontextblock. Zuständiger Akteur und Gegenstand bleiben sichtbar; daraus wird keine Bewirtschaftungspflicht des Antragstellers. `reviewed_context` bezeichnet dagegen einen Quellenkontext ohne zugewiesene Fakten.

Absolute Jahresgrenzen verwenden `kind: "date"`, `dimension: "calendar_year"` und numerische Jahre. Sie sind keine Dauereinheit. Die Datumsdarstellung unterscheidet sie von `unit: "year"` bei einer Dauer. `temporal.non_leap_date` hält eine ausdrücklich genannte Alternative für Jahre ohne 29. Februar fest.

## Version 5: Geltungsbereich getrennt vom Auflagentyp

`data/requirement_applicability.json` ergänzt die kanonischen Tabellen um eine explizite Zuordnung. `requirements[].kind` beschreibt weiterhin die inhaltliche Art, beispielsweise `management` oder `eligibility`. Daraus wird keine Sichtbarkeit als eigene oder gemeinsame Auflage abgeleitet.

Die Datei enthält `schema_version: "1.0"`, den Zuordnungsstatus `status`, `groups` und `assignments`. Eine Zuordnung nennt `requirement_id`, die ausdrücklich betroffenen `measure_ids`, `scope`, eine Begründung `reason`, die Methode `method` und `source_refs`. `scope` ist `direct`, `parent`, `common` oder `unresolved`. `group_id` verbindet die Zuordnung mit einem benannten Quellenabschnitt oder einer Basismaßnahme. Die Reichweite ist pro Verknüpfung modelliert: Ein identischer Auflagentext kann zur Basismaßnahme direkt gehören und bei deren Zusatzoption als Parent-Auflage erscheinen.

Eine Gruppe hat eine stabile `id`, einen lesbaren `label`, `kind` und Quellenbelege. `source_parent` benennt einen unmittelbar übergeordneten Abschnitt der Quelle. `measure_parent` benennt eine konkrete Basismaßnahme mit `parent_measure_id`. Andere Gruppenarten kennzeichnen ein Programm, mehrere Programme, einen gemeinsam verwendeten Quellabschnitt, die Maßnahme selbst oder einen ungeklärten Bezug. Der Gruppenname enthält bei Bedarf die Ausgabe; verschiedene Fassungen werden nicht stillschweigend vereinheitlicht.

Bei `status: "complete"` muss jede tatsächliche Verknüpfung aus `measure.requirement_ids` exakt einer Zuordnung entsprechen. Das bezeichnet die Vollständigkeit der **Geltungsbereichszuordnung im vorhandenen Katalog**, nicht die Vollständigkeit der PDF-Erfassung oder der fachlichen Formalisierung. Der Validator weist doppelte, verwaiste oder unbelegte Zuordnungen zurück. Eine konkret benannte Parent-Maßnahme muss dieselbe Auflage besitzen und mit einer dokumentierten gerichteten Basisbeziehung verknüpft sein. Kombinierbarkeit allein genügt nicht. Eine dokumentierte gerichtete Beziehung wird außerdem nicht automatisch zur Pflicht, alle Auflagen aller möglichen Kombinationspartner zu übernehmen.

Die Browserprojektion hält alle zugeordneten Auflagen weiterhin für Suche und Filter bereit. Sie zeigt sie jedoch in getrennten Reitern. Ein Einzelfakt behält seinen JSON Pointer unter `data/requirements.json`; die Zuordnungsaktion verweist zusätzlich auf `data/requirement_applicability.json#/assignments/...`. PDF-Rücksprünge öffnen den Reiter des jeweiligen Feldes und danach eventuell geschlossene Details. Die Zuordnung wird nicht durch eine Kopie des Auflagentextes hergestellt.

Die V5-Quellenprüfung erhält eigene Berichte unter `docs/audit_v5/`. Frühere Prüfungen und Originaltexte bleiben als Historie erhalten. Ein erneuter Quellenabgleich und eine Scope-Zuordnung ersetzen weder eine fehlende fachliche Einzelprüfung eines Altfakts noch eine fehlende Quelle. Neue Absätze tragen eigene Prüfbegründungen; unbekannte oder ausgabenabhängige Details werden nicht aus anderen Fassungen ergänzt.
# Redaktionelle Ablösung und Quellenwortlaut ab V6

`data/requirements.json` bleibt die kanonische Gesamtliste. Ein Datensatz ohne `lifecycle` gilt als aktiv. Eine geprüfte redaktionelle Ablösung wird mit `lifecycle.status = "superseded"` gespeichert. Ihre `replaced_by`-IDs, `reason`, `method`, `reviewed_at`, `evidence_source_refs` und `affected_measure_ids` beschreiben die Entscheidung. Bestehende Datensätze werden dabei weder aus dem Array entfernt noch umsortiert. IDs und JSON-Pointer bleiben stabil.

Die Maßnahmen-Dateien verknüpfen ausschließlich aktive `requirement_ids`. Frühere Scope-Zeilen behalten ihre Position und erhalten ebenfalls `lifecycle.status = "superseded"`; sie zählen nicht mehr zu den aktiven Zuordnungen. Neue Verknüpfungen werden ausdrücklich angelegt. Der Validator verhindert aktive Links auf abgelöste Einträge, fehlende oder zyklische Nachfolger und einen Nachfolger, der zu keinem aktiven Ersatz des früheren Maßnahmenbesitzers führt.

Ein früherer Sammeltext kann mehrere Nachfolger besitzen. Für die Anzeige und Weiterleitung werden nur die zur jeweiligen Maßnahme tatsächlich verknüpften Nachfolger verwendet. Daraus entsteht keine Vererbung alternativer Tabellenzeilen oder anderer Förderfassungen.

`source_fidelity` speichert die geprüfte Textform:

| Status | Bedeutung |
| --- | --- |
| `source_transcription` | Am Original überprüfter Quellenwortlaut. |
| `contextual_transcription` | Zusammengehöriger Originaltext mit ebenfalls belegter Einleitung oder Fortsetzung. |
| `table_transcription` | Belegte Tabellenzellen einschließlich notwendiger, belegter Zeilen-/Spaltenköpfe. |

`source_fidelity`, der fachliche Prüfstatus `review` und der Formalisierungsgrad `structured.status` bleiben unabhängig. Eine präzise Abschrift klärt nicht automatisch alle fachlichen Alternativen oder Ausnahmen. Redaktionelle Erläuterungen werden außerhalb des Quellenwortlauts gespeichert.

In der Browserprojektion bezeichnet `requirements` weiterhin die vollständige kanonische Liste. `activeRequirements` ist die aktive Auswahlliste. Die Anforderungen einer vorbereiteten Maßnahme, ihre Volltextsuche, Filterfacetten und PDF-Detailziele enthalten keine abgelösten Einträge. Die Datenhistorie einer Nachfolgerauflage besitzt gesonderte JSON-Deskriptoren mit `kind = "requirement_history"` und ohne aktive PDF-Quellenreferenzen.

Bei Annotationen werden ausschließlich abgelöste Besitzer in `historical_owners` verschoben. Solange andere aktive Besitzer vorhanden sind, bleibt die Annotation aktiv. Ohne aktive Besitzer erhält sie `historical_only = true`. Die unveränderte PDF-Stelle kann weiterhin durch ihre aktive Nachfolgerannotation abgedeckt sein. `historical_only` und `lifecycle` bedeuten redaktionelle Historie; sie erklären eine historische Fördermaßnahme nicht für rechtlich unwirksam.

Die überprüften Entscheidungen liegen unter `docs/audit_v6/`. `python3 tools/reconcile_requirements_v6.py --check` prüft den integrierten Stand. `--apply` verwendet ausschließlich das eingefrorene Manifest und seine Prüfsummen; es führt keine heuristische Massenzusammenführung aus. `--prepare` ist für den ursprünglichen V5-Ausgangsstand gedacht und verweigert einen bereits migrierten Bestand. Neue Quellen sollten zunächst über eine Kandidatenliste mit Fundstelle, Geltungsbereich und Inhaltsvergleich geprüft werden; ein abweichender Einleitungstext allein begründet keine neue Auflage.

Der optionale Anker-Generator schützt abgelöste Anforderungen und die in V6 geprüften Quellenabschriften samt ihren belegten Annotationen. Der normale Start erzeugt nur den Browserkatalog und die bytegleichen kanonischen Lesekopien; er führt keine erneute Extraktion aus.

