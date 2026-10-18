# Bezugsmodell und Filtervokabular in V7

V7 ergänzt den vorhandenen `subject` um einen kleinen, typisierten Suchindex. Dadurch können die 1.939 unterschiedlichen Originalbezeichnungen der aktiven Fakten zunächst über 37 verständliche Gruppen erschlossen werden. Die ursprünglichen Bezeichnungen, Kontexte und Belege bleiben vollständig vorhanden und eignen sich weiterhin für eine genaue Eingrenzung.

Die Erweiterung ist bewusst additiv. **Kein ursprünglicher Auflagentext, Faktwert, Vergleichsoperator, Geltungsbereich, Quellenverweis oder bestehender Prüfstatus wird dabei geändert.** Auch die 65 in V6 abgelösten Einträge bleiben unverändert in der Datenhistorie. Die neue Gruppierung ist eine Hilfe zur Suche und keine neue fachliche Freigabe der zugrunde liegenden Auflage.

## Die Rollen haben feste Bedeutungen

Ein Fakt behält beispielsweise seine bisherige Form `subject: {id, label}`. Hinzu kommt `subject.normalized`. Die numerischen bzw. zeitlichen Suchfacetten unter `constraints` erhalten dasselbe Objekt als `subject_model`, weil ihr bisheriges `subject` ein Textfeld ist.

| Feld | Frage, die das Feld beantwortet | Beispiel |
|---|---|---|
| `topic` | In welche breite Suchgruppe gehört der Bezug? | `fertilisation` → Düngung und Nährstoffe |
| `action` | Was wird getan? | `fertilise` → Düngen |
| `object` | Welcher Gegenstand wird beschrieben oder bewirtschaftet? | `grass_strip` → Grünstreifen |
| `property` | Welche Eigenschaft wird gemessen? | `slope` → Hangneigung |
| `reference` | Auf welchen räumlichen Bezugspunkt bezieht sich die Eigenschaft? | `bank_top` → Böschungsoberkante |
| `aggregation` | Wird ein Mittelwert beschrieben? | `mean` → Durchschnitt |
| `qualifiers` | Welcher zusätzliche Messbereich oder Messort gilt? | Hangneigung innerhalb von 20 m zum Gewässer |
| `exceptions` | Welche ausdrücklich benannte Tätigkeit ist ausgenommen? | `lime` → Kalken |

Nicht jedes Feld muss vorhanden sein. Eine fehlende Rolle bedeutet, dass V7 sie nicht sicher aus der vorhandenen strukturierten Angabe ableitet. Sie wird nicht durch eine Vermutung ergänzt.

**Tätigkeit, Gegenstand, Eigenschaft und Bezugspunkt verwenden unterschiedliche, geschlossene ID-Listen.** `fallow` ist nur als Tätigkeit zulässig; `arable_land` nur als Gegenstand. Werden beide vertauscht, schlagen der Katalogprüfer und das JSON-Schema fehl. Auch zusätzliche unbekannte Felder werden innerhalb des neuen Modells abgelehnt. So können weder Menschen noch LLMs dieselbe Angabe unbemerkt in beliebige Felder verschieben.

Die IDs sind sprachunabhängige technische Bezeichner; ihre deutschen Anzeigenamen stehen zentral in `data/vocabularies.json`. Die Filter zeigen diese Anzeigenamen. Eine neue Rolle muss ausdrücklich in Vokabular und Schema aufgenommen werden.

## Beispiel: Grünstreifen düngen, außer Kalkung

Der ursprüngliche `subject` bleibt erhalten und erhält diese Ergänzung:

```json
{
  "id": "grunstreifen_dungen_ausser_kalkung",
  "label": "Grünstreifen düngen, außer Kalkung",
  "normalized": {
    "version": "1",
    "status": "decomposed",
    "topic": "fertilisation",
    "action": "fertilise",
    "object": "grass_strip",
    "exceptions": [{ "action": "lime" }]
  }
}
```

Die Bedeutung `prohibition` bleibt am bestehenden Fakt. Damit lautet die gefundene Kombination **Verbot + Düngen + Grünstreifen**, einschließlich der erhaltenen Ausnahme Kalkung. Aus der Ausnahme wird kein eigener Verbotsfakt „Kalken“ erzeugt. Dieselbe Ergänzung ist auch bei den beiden älteren, gleichbedeutenden Fakten vorhanden, deren Bezeichnung nur „Grünstreifen düngen“ und deren bestehender Kontext „Ausgenommen Kalkung“ lautet.

Bei **„Ackerfläche brachlegen“** entstehen entsprechend `action: "fallow"` und `object: "arable_land"`. Für diesen kurzen Satz ist die Trennung eindeutig. Eine automatische Zerlegung beliebiger Verben und Substantive findet nicht statt.

## Zahlen stehen an genau einer Stelle

Die vorhandenen Fakten haben bereits einen Vergleichsoperator, einen Wert, bei einer Spanne einen zweiten Wert und eine Einheit. Diese Angaben werden nicht zusätzlich in `subject.normalized` kopiert. Eine zusätzliche Kopie könnte später von der ursprünglichen Zahl abweichen.

Für **„Abstandszone 3 bis 10 m“** ergibt sich deshalb beispielsweise:

```json
{
  "subject": {
    "id": "middle_band",
    "label": "Abstandszone 3 bis 10 m",
    "normalized": {
      "version": "1",
      "status": "decomposed",
      "topic": "spatial_distances",
      "object": "distance_zone",
      "property": "distance",
      "reference": "bank_top"
    }
  },
  "operator": "between",
  "value": 3,
  "max_value": 10,
  "unit": "m"
}
```

Das Beispiel zeigt den relevanten Ausschnitt des Fakts. ID, Bedeutung, Belege und weitere bestehende Felder stehen weiterhin am vollständigen Fakt. Die Zone von 10 bis 20 m verwendet dieselben Rollen und ihre eigenen vorhandenen Grenzen. Damit lässt sich allgemein nach Abstandszonen suchen, ohne beide Bezeichnungen einzeln kennen zu müssen. Über die Werte bleiben die Zonen unterscheidbar.

Beim vorhandenen Eintrag **„Abstand bis 3 m zur Böschungsoberkante“** steht im V6-Fakt `operator: "lt"`. V7 erhält diesen Vergleich unverändert. Der Unterschied zwischen dem Wort „bis“ und der bereits gespeicherten strikten Grenze ist dokumentiert; die Gruppierung ist keine erneute Auslegung dieser Quellenstelle.

## Hangneigung und Messentfernung sind verschiedene Größen

Bei **„Durchschnittliche Hangneigung zum Gewässer innerhalb 20 m“** bleibt die bestehende Hauptbedingung `gt 10 percent` erhalten. Die Entfernung von 20 m beschreibt den Bereich der Beurteilung und erhält deshalb eine eigene, benannte Rolle:

```json
{
  "version": "1",
  "status": "decomposed",
  "topic": "terrain",
  "property": "slope",
  "reference": "water_body",
  "aggregation": "mean",
  "qualifiers": [{
    "role": "assessment_distance",
    "operator": "lte",
    "value": 20,
    "unit": "m",
    "reference": "water_body"
  }]
}
```

Diese Entfernung wird aus dem bereits vorhandenen Feld `scope.assessment_distance_m` übernommen. Sie ist keine neu geschätzte Grenze. Der Validator akzeptiert für diese Rolle nur Längeneinheiten und einen Gewässerbezug; die Rolle muss eine Hangneigung näher bestimmen. `20 percent` an dieser Stelle oder `property: "distance"` statt der Hangneigung wird abgelehnt.

Eine Messhöhe, etwa die vorhandene Messposition des Stammumfangs, verwendet die andere Rolle `measurement_height` und den Bezug `ground_level`. Auch diese Rolle übernimmt ausschließlich bereits explizit strukturierte Messangaben. Vergleich, Wert und Einheit bleiben damit eindeutig ihrer jeweiligen Größe zugeordnet.

Der bestehende Begriff „Jahresdurchschnitt“ wird zusätzlich als `aggregation: "mean"` indexiert; sein Jahresbezug bleibt im Originalfeld erhalten. **„Jährlich“ wird nicht als Mittelwert interpretiert:** Eine Wiederholung und eine Mittelwertbildung sind unterschiedliche Angaben.

## Komplexe Bezeichnungen bleiben zusammen

Folgende Beispiele werden einer Suchgruppe zugewiesen, aber nicht in scheinbar vollständige Teilrollen zerlegt:

- „Grundleistung mit spezieller Mähtechnik kombiniert“
- „Wendende oder lockernde Bodenbearbeitung durchführen“
- „Spezielle Mähtechnik auch beim Zusatzschnitt verwenden“

Die Alternative „wendend oder lockernd“, die Bedingung einer Kombination und der Geltungsbereich eines Zusatzschnitts bleiben in den vorhandenen Fakten, Regelverknüpfungen und Kontexten erhalten. Die Detailansicht zeigt weiterhin diese Originalangaben.

Die drei neuen Indexzustände beschreiben ausschließlich den Umfang der Gruppierung:

| Zustand | Bedeutung | Aktive Fakten |
|---|---|---:|
| `decomposed` | Mindestens eine sichere, typisierte Rolle ergänzt | 1.528 |
| `grouped` | Einer Suchgruppe zugeordnet; genaue Bedeutung bleibt im Originalbezug | 1.891 |
| `verbatim` | Keine belastbare Gruppierung; unter „Weitere Originalbezüge“ erhalten | 151 |
| **Gesamt** | | **3.570** |

`decomposed` bedeutet nicht, dass sämtliche Bedingungen einer langen Quellenpassage allein aus diesem Index rekonstruiert werden können. Der Index ergänzt das vorhandene Fakt- und Regelmodell. Der bestehende fachliche Prüfstatus der Auflage wird nicht durch einen dieser Zustände ersetzt.

## Doppelte Dropdown-Einträge werden über echte Synonyme zusammengeführt

Das neue `filter_vocabulary` enthält deutsche Namen und ausdrücklich festgelegte Aliaswerte. Es wird für die Darstellung und Suche genutzt; ursprüngliche Datensätze behalten ihre bisherigen Werte.

| Vorhandene Werte | Gemeinsamer Filtereintrag bzw. Behandlung |
|---|---|
| `water_buffalo`, `buffalo`, „Wasserbüffel“ | Ein Eintrag „Wasserbüffel“; alle vier betreffenden Maßnahmen nennen dieselbe Tierart |
| `cattle`, „Rind“, „Rinder“ | Ein Eintrag „Rind“ |
| `sheep`, „Schaf“, „Schafe“ | Ein Eintrag „Schaf“ |
| „Mutterschaf“ und „Mutterziege“ | Eigene Untergruppen; ihre Eltern sind Schaf bzw. Ziege |
| `crop_count`, `crop_species_count` | Ein Eintrag „Zahl der Hauptfruchtarten“; beide vorhandenen Fakten bezeichnen denselben Typ einer Fünf-Hauptfruchtarten-Bedingung |
| `animal_equivalent`, `livestock_units` | Ein Eintrag „Großvieheinheiten“ |
| `legal_penalty_amount` | „Geldbußenschwelle für Förderausschluss“ |
| `legal_penalty_duration` | „Dauer einer Freiheitsstrafe als Ausschlussgrenze“ |
| `legal_penalty_count` | „Anzahl Tagessätze als Ausschlussgrenze“ |

Die Tierhierarchie wirkt in eine Richtung: Eine Suche nach Schafen kann Mutterschafe einschließen. Eine nur allgemein als „Schaf“ belegte Angabe beweist umgekehrt keine Muttertier-Bedingung. Fisch kann Karpfen und Schleie einschließen; die Arten bleiben eigenständig auswählbar.

**GV und RGV bleiben getrennt.** Ebenso werden Stückzahl und Tierzahl nicht global gleichgesetzt. Die bestehende sachbezogene Umrechnung bei einer Tierzahl kann Stück und Tiere weiterhin gemeinsam behandeln. Arbeitstage, Kalendertage, Kalenderjahre und Datumsangaben ohne Jahr erhalten eigene Namen und bleiben unterschiedliche Konzepte.

Die Themenzuordnung wurde zusätzlich auf fehleranfällige Wortbestandteile geprüft. So darf „Schaf“ nicht in „Bewirtschaftung“ oder „Landwirtschaft“ gefunden werden; „Reis“ nicht in „Kreisstelle“ oder „Freischneider“. Auch „Durchschnitt“ wird nicht als „Schnitt“ indexiert, „stammt“ nicht als Baumstamm und eine Dammkrone nicht als Baumkrone. Für diese konkreten Fehlerklassen gibt es Regressionstests.

## Speicherung, Reproduktion und Prüfung

Die Ergänzungen liegen an zwei eindeutig festgelegten Stellen:

1. `requirements[*].structured.facts[*].subject.normalized` für aktive Fakten.
2. `requirements[*].constraints[*].subject_model` für aktive Suchfacetten.

Bei einer verknüpften Facette muss das Modell exakt dem Modell ihres Fakts entsprechen. An allen anderen Stellen ist eine Änderung durch das Ergänzungsskript ausgeschlossen. Die Funktion `strip_subject_extensions` entfernt zum Vergleich nur diese beiden Ergänzungen aus aktiven Einträgen; historische Einträge und alte Quellenrevisionen werden dabei nicht angefasst.

Die SHA-256-Prüfsumme über den so wiederhergestellten, kanonisch serialisierten V6-Datenkern lautet:

`62029c86bb52cbc19bd37dcaf712008fe568b3d0b56c51c42460d9786e9893e3`

Das ist ein semantischer JSON-Prüfwert mit stabil sortierten Objektschlüsseln, kein Dateiprüfwert. Er schützt auch ursprüngliche Werte, Arrays, IDs, Reihenfolgen, Quellbelege, Prüfstände und historische Fassungen. Stimmen sie nicht mehr mit dem V6-Ausgangsstand überein, stoppt das Ergänzungsskript und verlangt eine gesonderte Prüfung dieser Änderung.

```bash
python3 tools/enrich_subjects_v7.py --check
python3 -m unittest tests.test_subject_model_v7 -v
python3 tools/build_catalog.py --check --verify-pdfs
```

`--check` liest und prüft; `--apply` ergänzt den freigegebenen Ausgangsstand oder bestätigt einen identischen V7-Stand. Wiederholtes Anwenden erzeugt keine weiteren Felder oder Duplikate. Die frühere V6-Migration muss nicht erneut angewendet werden. Ihr eingefrorener Eingangsvergleich bleibt bewusst bestehen.

Die Vokabulare sind in `tools/subject_vocabulary_v7.py` definiert. Das JSON-Schema steht in `schema/catalog.schema.json`; seine neuen Definitionen werden in `tools/subject_schema_v7.py` beschrieben. `tools/validate_subject_model.py` prüft zusätzlich Beziehungen, die reines JSON-Schema nicht ausdrücken kann, beispielsweise die Reihenfolge von Intervallgrenzen, eindeutige Aliase und unvertauschte Rollen bei verknüpften Facetten.

Die maschinenlesbare Zusammenfassung mit Beispielen, Zählungen und Grenzen dieser Ergänzung steht in `docs/audit_v7/subject_enrichment.json`.
