# Bezüge, Rollen und Filter ab V7

## Warum eine additive Struktur?

Der bisherige Subject-Text ist nützlich: Er erhält die konkrete Aussage einschließlich Einschränkungen. Für ein Auswahlfeld sind fast zweitausend unterschiedliche Texte jedoch zu fein. „Abstandszone 3 bis 10 m“ und „Abstandszone 10 bis 20 m“ sollten unter einem gemeinsamen Thema erreichbar sein, ohne ihre Werte zusammenzulegen. Eine Tätigkeit und ihr Gegenstand dürfen zugleich nicht austauschbar werden.

Deshalb erhält das vorhandene Subject einen zusätzlichen typisierten Index. `id` und `label` bleiben erhalten. Der Index hilft beim Finden und Ordnen. Die eigentliche Aussage bleibt weiterhin aus dem vollständigen Fakt, seiner Modalität, seinen Zahlenwerten, seinem Geltungsbereich und gegebenenfalls den AST-Regeln zusammengesetzt. Ein Gruppenname allein ersetzt diese Aussage nicht.

## Die wenigen festen Rollen

| Feld in `subject.normalized` | Bedeutung | Beispiel |
|---|---|---|
| `version` | Version dieser Erweiterung | `"1"` |
| `status` | Grad der sicheren Zerlegung | `decomposed`, `grouped`, `verbatim` |
| `topic` | Breite Suchgruppe | `fertilisation` → Düngung und Nährstoffe |
| `action` | Welche Tätigkeit ist gemeint? | `fertilise` → Düngen |
| `object` | Welcher Gegenstand ist betroffen? | `grass_strip` → Grünstreifen |
| `property` | Welche Eigenschaft wird beschrieben? | `slope` → Hangneigung |
| `reference` | Wovon wird ein räumlicher Bezug gemessen? | `bank_top` → Böschungsoberkante |
| `aggregation` | Wie wird eine gemessene Eigenschaft zusammengefasst? | `mean` → Durchschnitt |
| `qualifiers` | Zusätzliche Werte mit ausdrücklich festgelegter Rolle | Messbereich von höchstens 20 m |
| `exceptions` | Ausgenommene Tätigkeiten innerhalb dieses Subjects | `lime` → Kalken |
| `display_label` | Ausdrücklicher deutscher Anzeigename für einen übernommenen technischen Text | `date` → Datum |

Nicht benötigte Felder fehlen. Es gibt keine beliebige Liste unbenannter Positionswerte. Themen und Rollen verwenden getrennte kontrollierte Vokabulare unter `data/vocabularies.json#/subject_model`. Die Oberfläche zeigt die deutschen Beschriftungen; die JSON-Dateien verwenden stabile Kennungen.

`decomposed` heißt, dass mindestens eine eindeutig zuordenbare Rolle erfasst ist. Es bescheinigt keine vollständige formale Modellierung der gesamten Auflage. `grouped` hält eine breite Themenzuordnung fest. `verbatim` lässt einen nicht sicher zuordenbaren Text unter **Weitere Originalbezüge** erreichbar. Diese Angaben ändern den fachlichen `review.status` der Auflage nicht.

## Beispiel: Grünstreifen düngen, außer Kalkung

Der vollständige ursprüngliche Text bleibt stehen. Seine ergänzende Struktur lautet:

```json
{
  "subject": {
    "id": "grunstreifen_dungen_ausser_kalkung",
    "label": "Grünstreifen düngen, außer Kalkung",
    "normalized": {
      "version": "1",
      "status": "decomposed",
      "topic": "fertilisation",
      "action": "fertilise",
      "object": "grass_strip",
      "exceptions": [{"action": "lime"}]
    }
  }
}
```

Die Bedeutung **Verbot** steht weiterhin im Fakt unter `modality: "prohibition"`. Sie wird nicht als Bestandteil des Tätigkeitsnamens gespeichert. Der Tätigkeitsfilter „Düngen“ findet damit die Hauptaussage; die Ausnahme macht „Kalken“ nicht zu einer ebenfalls verbotenen Tätigkeit.

Das Muster lässt sich auch auf **Ackerfläche brachlegen** anwenden: `action: "fallow"`, `object: "arable_land"`. `arable_land` ist im Tätigkeitsvokabular nicht erlaubt und `fallow` im Gegenstandsvokabular nicht erlaubt. Ein bloßes Vertauschen dieser Werte wird deshalb als Datenfehler erkannt.

## Beispiel: Abstandszonen und Zahlenwerte

Der eigentliche Zahlenwert wird nur an der bereits vorhandenen Stelle gespeichert. Ein gekürzter Fakt für die erste Zone sieht so aus:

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

Die zweite Zone hat dieselben Suchrollen und weiterhin ihre eigenen Grenzen `10` und `20`. Die Zahlen werden nicht zusätzlich noch einmal in `normalized` kopiert. Eine Suche mit dem exakten Originalbezug und dem Wert 5 findet die erste Zone, aber nicht die zweite.

Der vorhandene Nachbarfakt mit dem Label **Abstand bis 3 m zur Böschungsoberkante** enthält in V6 bereits `operator: "lt"`, `value: 3`, `unit: "m"`. V7 verändert diese vorhandene Grenzinterpretation nicht zu `lte`. Der neue Index ergänzt die Eigenschaft Abstand und den Bezugspunkt Böschungsoberkante. Eine fachliche Neubewertung dieser Grenze ist eine andere Aufgabe als die hier vorgenommene Gruppierung.

## Beispiel: durchschnittliche Hangneigung innerhalb 20 m

Hier gibt es zwei verschiedene Größen. Die Hangneigung wird in Prozent verglichen; der 20-m-Bereich sagt, wo die Hangneigung beurteilt wird. Eine gekürzte Darstellung des vorhandenen Faktums lautet:

```json
{
  "subject": {
    "id": "slope",
    "label": "Durchschnittliche Hangneigung zum Gewässer innerhalb 20 m",
    "normalized": {
      "version": "1",
      "status": "decomposed",
      "topic": "terrain",
      "property": "slope",
      "aggregation": "mean",
      "qualifiers": [{
        "role": "assessment_distance",
        "operator": "lte",
        "value": 20,
        "unit": "m",
        "reference": "water_body"
      }]
    }
  },
  "operator": "gt",
  "value": 10,
  "unit": "percent"
}
```

Die zusätzliche Rolle `assessment_distance` verhindert, dass die 20 m mit dem eigentlichen Neigungsgrenzwert verwechselt werden. Sie ist nur bei einer Hangneigung zulässig und benötigt eine Längeneinheit sowie einen Gewässerbezug. Die zusätzliche Rolle `measurement_height` bezeichnet dagegen eine konkrete Messhöhe über der Bodenoberfläche. Ein bloßes generisches Feld wie `details: 20` wäre für diese Fälle zu unbestimmt.

Die Beispiele sind zur Erklärung gekürzt. Die echten Datensätze enthalten weiterhin IDs, Modalitäten, Geltungsbereiche, Belege und andere vorhandene Angaben.

## Komplexe Formulierungen behalten ihren Zusammenhang

Formulierungen wie **Grundleistung mit spezieller Mähtechnik kombiniert**, **Wendende oder lockernde Bodenbearbeitung durchführen** oder **Spezielle Mähtechnik auch beim Zusatzschnitt verwenden** werden nicht durch eine frei kombinierbare Auswahl vermeintlicher Einzelwörter ersetzt. Sie erhalten eine passende Suchgruppe; die vollständige ursprüngliche Aussage bleibt als genauer Originalbezug verfügbar.

Die vorhandene WENN/DANN-Regel zur speziellen Mähtechnik bleibt in ihrem AST erhalten. Eine Zuordnung zur Gruppe Mahd oder Kombinationen macht daraus keine unbedingte Pflicht. Auch mehrere Fakten mit gleichem Subject, aber unterschiedlichen Zeiten, Varianten oder Geltungsbereichen bleiben eigenständig.

## Validierung und Pflege

Das JSON-Schema in [schema/catalog.schema.json](../schema/catalog.schema.json) beschreibt die Rollen und zulässigen Zusatzfelder. [validate_subject_model.py](../tools/validate_subject_model.py) prüft sie zusätzlich beim normalen Katalogaufbau. Unter anderem werden unbekannte Rollen, vertauschte Tätigkeit/Gegenstand-Kennungen, falsche Maßeinheiten für einen Messbereich, unvollständige Intervalle und nicht übereinstimmende Fakt-/Facettendarstellungen zurückgewiesen.

Für jedes aktive strukturierte Faktum liegt die Erweiterung unter `subject.normalized`. Eine numerische Filterfacette verweist über `fact_id` auf ihr Faktum und erhält dieselbe Struktur unter `subject_model`. Diese zweite Darstellung ist eine überprüfte Projektion; sie soll nicht als unabhängige alternative Bedeutung bearbeitet werden.

Die Anreicherung unter [enrich_subjects_v7.py](../tools/enrich_subjects_v7.py) ist eine einmalige, an den V6-Ausgangsbestand gebundene Migration. Ihr Prüfmodus ist lesend:

```bash
python3 tools/enrich_subjects_v7.py --check
python3 start.py --check
```

Die Migration verifiziert die vollständige Gleichheit des bisherigen Anforderungenbestands nach dem Entfernen ausschließlich der beiden neuen Pfade. Historische Datensätze werden weder angereichert noch umsortiert. Ein erneutes `--apply` auf demselben Stand ist idempotent; ein nachträglich fachlich geänderter Bestand wird durch die Ausgangsprüfsumme geschützt und nicht still überschrieben.

Bei späterer Datenerfassung bleiben die ursprüngliche Aussage, ihre Quellen und die fachliche Prüfung erforderlich. Ein kontrolliertes Vokabular kann ungültige Rollenbelegungen verhindern; es kann nicht beweisen, dass ein Mensch den richtigen zulässigen Begriff ausgewählt hat. Neue Begriffe sollten deshalb mit Rollen und deutscher Beschriftung in das passende Vokabular aufgenommen werden. Wenn eine sichere Zuordnung fehlt, bleibt der ursprüngliche Text erhalten.

## UND/ODER in der Suchoberfläche

Jede Zeile ist eine Suche nach mindestens einem passenden Fakt einer Maßnahme. Innerhalb dieser Zeile gehören alle Einschränkungen zum selben Fakt. Verschiedene Zeilen dürfen unterschiedliche Fakten derselben Maßnahme treffen.

`connector` einer Zeile verbindet sie mit der vorherigen wirksamen Zeile. Ohne Angabe gilt UND. UND bindet stärker als ODER:

- `A UND B ODER C` bedeutet `(A UND B) ODER C`.
- `A ODER B UND C` bedeutet `A ODER (B UND C)`.
- Leere Zeilen werden ausgelassen und erzeugen keine immer wahre Alternative.

Die Oberfläche zeigt die entstehenden Gruppen und die Formel. Frei verschachtelte benutzerdefinierte Klammern sind kein Bestandteil dieses einfachen Editors. Übergeordnete Filter wie Bundesland, CAPRI oder Prämienbereich gelten für das Gesamtergebnis. Dieselbe Suche wird auf Maßnahmenliste, beide Matrixachsen und Kombinationsregelliste angewandt.

## Abhängige Felder und Fundstellen

Die Auswahlreihenfolge Bedeutung → Merkmal → Tierart → Einheit → Bezug → Tätigkeit → Gegenstand → genauer Originalbezug ist bewusst gerichtet. Ein Feld zeigt Werte, die zu den vorangehenden Auswahlen und mindestens einer tatsächlich passenden, für die Maßnahme geltenden Aussage gehören. Das Umstellen eines früheren Felds kann unpassende spätere Werte zurücksetzen.

Die Auswahl einer Tätigkeit betrachtet die Haupttätigkeit, nicht die ausgenommenen Tätigkeiten. Die Tierhierarchie wird nur von einer spezifischen Art zur allgemeineren Gruppe erweitert. Ein Zahlenwert passt ausschließlich zu einer tatsächlich gespeicherten quantitativen Aussage; eine bloße Tiernennung erzeugt keine neue Mindesttierzahl.

Alte Kontext-URLs behalten ihre Suche im Subject- und Kontexttext. Neu ausgewählte genaue Bezüge verwenden eine exakte Kennzeichnung `@exact:`. Ausdrücklich gepflegte deutsche Anzeigenamen sind zusätzliche Suchaliase; die bisherigen Wörter und JSON-Fundstellen bleiben erreichbar. Die neuen Rollen werden in den Maßnahmendetails innerhalb der strukturierten Bedeutung angezeigt, und der bestehende JSON-Viewer zeigt die tatsächlich gespeicherten Felder.
