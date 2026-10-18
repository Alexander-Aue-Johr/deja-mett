# Datenmodell und Pflege des Deja METT

Der Deja METT speichert Maßnahmen als nachvollziehbare Datensätze mit Verweisen auf die Original-PDFs. Der Wortlaut einer Auflage, ihre für Filter verwendeten Werte und ihre Fundstelle bleiben miteinander verbunden. Prämien, Varianten und Beziehungen erhalten eigene Belege. Dadurch lässt sich eine Angabe im Dashboard prüfen, ohne die gesamte PDF erneut durchsuchen zu müssen.

Dieses Dokument beschreibt den Datenvertrag der Version `1.0.0` und das Verhalten der mitgelieferten Anwendung. Maßgeblich für die Struktur sind das [JSON-Schema](../schema/catalog.schema.json), für die Suche und Berechnung [model.js](../web/js/model.js) und für die technischen Prüfungen [build_catalog.py](../tools/build_catalog.py). Es beschreibt keine vollständige automatisierte Prüfung eines Förderantrags: Ein Suchtreffer bedeutet, dass eine erfasste einzelne Auflage zu den gewählten Suchbedingungen passt.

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

Änderungen gehören in die kanonischen Dateien. Eine direkte Änderung an `web/data/catalog.json` geht beim nächsten Start oder Katalogbau verloren. Der Aufbau benötigt keine Datenbank: `build_catalog.py` liest die Einzeldateien, prüft ihre Verknüpfungen und schreibt die Projektion atomar über eine temporäre Datei. Im Browser löst `prepareCatalogue()` die Auflagen-IDs auf und erstellt Such- und Nachschlageindizes.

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

Eine Auflage liegt einmal in `requirements.json` und kann von mehreren Maßnahmen über `requirement_ids` verwendet werden. Das vermeidet zahlreiche Kopien allgemeiner Förderbedingungen. `kind` beschreibt die Rolle, etwa `general`, `eligibility` oder `management`. Der vollständige Text bleibt auch dann erhalten, wenn er noch keine strukturierten Filterwerte hat; dafür ist `constraints: []` zulässig.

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

Besondere Sorgfalt erfordern allgemeine Abschnitte mit Ausnahmen für einzelne Maßnahmen. Der Text kann als Kontext zu mehreren Maßnahmen gehören. Eine darin nur für einen bestimmten Code geltende Viehbesatzgrenze darf jedoch nicht als typisierte Bedingung sämtlicher Maßnahmen wirksam werden. In diesem Fall bleibt der gemeinsame Kontext untypisiert; die konkrete Bedingung erhält eine gesonderte, passend zugeordnete Auflage. Entsprechendes gilt für Betragsgrenzen, Mindestflächen und zeitliche Ausnahmen.

## 4. Typisierte Mengen, Tierarten und Zeitangaben

### 4.1 Aufbau einer Bedingung

Jede Bedingung in `constraints` hat ein Merkmal (`dimension`), einen verständlichen Gegenstand (`subject`), Vergleichsoperator, Wert und Einheit. `context` bezeichnet den Bezug für die Suche, beispielsweise „erster Schnitt“, „Betriebsfläche“ oder „Mutterschafe/-ziegen“. `aggregation` bewahrt Angaben wie „Jahresdurchschnitt“ oder „je Betrieb“. Eine solche Angabe darf bei der Interpretation des Zahlenwerts nicht verloren gehen.

| Merkmal | Typischer Inhalt | Beispiele für Einheiten |
| --- | --- | --- |
| `animal_count` | Anzahl oder Umfang eines Tierbestands | `head`, `animal`, gegebenenfalls ausdrücklich `gv` oder `rgv` |
| `area` | Mindestfläche oder maximale Fläche | `ha`, `ar`, `m2` |
| `stocking_density` | Besatz bezogen auf eine Fläche | `gv/ha`, `rgv/ha`, `head/ha`, `head/100m2`, `tree/ha` |
| `date` | Termin oder Zeitraum eines Vorgangs | `date` |
| `duration` | Dauer einer Verpflichtung oder Tätigkeit | `day`, `month`, `year`, `hour` |
| `percentage` | Anteil | `percent` |
| `length` | Länge, Breite oder Abstand | `m` |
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
- Gleiche Einheiten können unmittelbar verglichen werden.

Andere unterschiedliche Einheiten werden nicht automatisch umgerechnet. Insbesondere bleiben GV und RGV, Tiere und Großvieheinheiten, Bäume und Tiere sowie Bestandszahlen und Besatzdichten getrennt. `tree/ha` ist weder `tree` noch `head`; `gv/ha` ist nicht `rgv/ha`. Auch eine Umrechnung zwischen Kilogramm und Tonnen oder zwischen Zeitdauern erfolgt nicht automatisch. Neue Einheiten erfordern bewusst ergänzte Anzeige- und Vergleichsregeln in `model.js`, falls mehr als ein Vergleich identischer Einheiten gewünscht ist.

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
node --test tests/query.test.mjs
```

Ein eigenständiger statischer Export kann in ein separates leeres Zielverzeichnis geschrieben werden:

```sh
python tools/export_static.py export-neu
```

Der Export enthält den erzeugten Browserkatalog, die PDFs und die lokalen Webressourcen. Er benötigt zur Anzeige einen statischen HTTP-Server und keine Laufzeit-API oder CDN-Verbindung. Die kanonischen Bearbeitungsdateien bleiben Bestandteil des vollständigen Projekts; sie werden nicht durch den Export ersetzt.

## 10. Was die Validierung absichert

Der mitgelieferte Validator prüft insbesondere eindeutige IDs, existierende Maßnahmen-, Auflagen-, Dokument- und Quellenverweise, bekannte Klassifikationscodes, vorhandene Prämieneinheiten und unterstützte Vergleichsoperatoren. Er kontrolliert physische Seiten, nichtleere Rechtecklisten, endliche Koordinaten innerhalb der Seitengrenzen sowie bekannte Maßnahmenzuordnungen. Bei Beziehungen werden Ziele, referenzierte Prämien-IDs und die nichtnegative Schreibweise von Kürzungen geprüft. Mit `--verify-pdfs` werden außerdem die SHA-256-Prüfsummen der Originaldateien verglichen.

Das JSON-Schema beschreibt zusätzlich den strukturellen Vertrag und kann mit einem geeigneten JSON-Schema-Werkzeug oder einer Editorintegration verwendet werden. Der mitgelieferte Python-Validator führt keine vollständige Prüfung sämtlicher Schema-Schlüsselwörter durch. Er ersetzt deshalb weder die Sichtprüfung einer Fundstelle noch die fachliche Kontrolle, dass ein Zahlenwert zur richtigen Maßnahme gehört, dass Varianten rechtlich zusammenpassen oder dass eine Klassifikation zutreffend ist.

Für eine redaktionelle Prüfung sind die wirksamen Grenzen besonders aussagekräftig: beispielsweise 9, 10 und 12 Tiere bei einer Mindestzahl von 10; Termine unmittelbar vor und auf einer Schnittgrenze; dieselbe Fläche in ha und m²; getrennte GV-/RGV-Fälle; sowie eine zulässige und eine nicht gedeckte Prämienvariante derselben Kombination. Auf diese Weise werden tatsächliche Bedeutungsfehler sichtbar, die syntaktisch gültiges JSON allein nicht erkennen kann.
