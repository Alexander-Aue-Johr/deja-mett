# Nachtrag zu Katalogversion 0.10

Dieser Stand ergänzt Maßnahmenversionen, eine sichtbare Versionshistorie und technische Filter. Außerdem bereinigt er redundante Fakten innerhalb zusammenhängender Auflagen. Die **Katalogversion bleibt `0.10`**; die technische Paketfassung lautet `10.1.0`.

## Versionsfeld und Changelog

Alle **458 Maßnahmen-JSONs** besitzen ein neues Feld auf oberster Ebene:

```json
"version": "0.10"
```

Die Version ist ein Textwert. Dadurch bleiben `0.1` und `0.10` unterscheidbar. Sie beschreibt den bearbeiteten Katalogstand und ist unabhängig von Förderperiode, Maßnahmencode und Ausgabe des Quelldokuments.

Die neue Seite **Changelog** unter „Nachvollziehen“ zeigt die Entwicklung von **0.1 bis 0.10**. Grundlage sind die bisherigen Änderungs- und Prüfberichte. Der erste Stand wird ausdrücklich als Rekonstruktion aus dem ursprünglichen Auftrag und den frühen Erfassungsunterlagen bezeichnet. Dieser Nachtrag steht gesondert innerhalb von 0.10. Die Historie erfindet keine Veröffentlichungsdaten und legt keine Kopien sämtlicher Maßnahmen für frühere Versionen an.

Die Daten der Seite stehen in [data/changelog.json](../data/changelog.json); die auch außerhalb der Anwendung lesbare Fassung steht in [CHANGELOG.md](CHANGELOG.md).

## Entwicklermodus

Der Schalter sitzt in der oberen Leiste und zusätzlich auf der Changelog-Seite. Die Auswahl bleibt lokal im Browser gespeichert. Ein geteilter Entwicklerlink aktiviert den Modus sichtbar. Beim Ausschalten werden die zusätzlichen Filter zurückgesetzt.

Bei **Maßnahmen** und **Kombinationen** kommen drei Filter hinzu:

| Filter | Verhalten |
|---|---|
| Katalogversion | Exakter Vergleich mit `measure.version`; aktuell ist ausschließlich `0.10` vorhanden. |
| Subject-ID | Durchsuchbare Liste der tatsächlichen `subject.id`-Werte, einschließlich der Einträge in `subject.items`; beispielsweise `plot_area`. |
| Coverage-Notiz | Durchsuchbare Auswahl der gespeicherten `structured.coverage_note`-Texte. Fehlende und leere Felder werden getrennt angeboten, wenn sie vorkommen. |

Die Auswahlwerte und Anzahlen berücksichtigen die übrigen Filter. Subject-ID und Coverage-Notiz müssen gemeinsam in derselben aktiven Auflage vorkommen. Abgelöste Auflagen und `fact_history` werden nicht als aktuelle Fakten durchsucht. Faktbezogene Beschränkungen auf einzelne Maßnahmencodes bleiben wirksam.

Alle bisherigen Filter bleiben erhalten. Die neuen Filter wirken auch auf beide Achsen der Kombinationsmatrix und auf den vollständigen CSV-Export. Der CSV behält seine kurzen tabellarischen Felder; er enthält keine langen Coverage-Notizen oder verschachtelten Fakten.

Im geprüften aktuellen Bestand liefert `plot_area` **93 Maßnahmen**. Im Kontext **Bayern / 2023–2027 / VNP** reduziert derselbe Filter die Kombinationenauswahl von **77 auf 11 Maßnahmen**. Diese Zahlen sind ein Prüfbeispiel für diesen Datenstand und keine fest eingebauten Obergrenzen.

## Bereinigung der Fakten

Alle JSON-Dateien wurden nach `facts`-Listen durchsucht. Aktuelle Daten, archivierte Auflagen, eingebettete Vorherstände, eingefrorene Importe und erzeugte Kopien haben getrennte Inventare. Die inhaltliche Paarprüfung umfasst sämtliche **801 aktiven Listen mit mindestens zwei Fakten**, also **4.151 Binnenpaare**, sowie **191 Paare in bereits archivierten Auflagen**.

| Ergebnis | Anzahl |
|---|---:|
| Geänderte aktive Auflagen | 123 |
| Zusammengeführte Dublettengruppen | 159 |
| Redundante aktive Fakten entfernt | 167 |
| Weitere Korrekturen an eigenständigen Sachverhalten | 13 |
| Aktive Fakten vorher | 3.599 |
| Aktive Fakten nachher | 3.432 |
| Erhaltene strukturierte Regeln | 410 |

Ein gleicher Zahlenwert oder eine gemeinsame Quellenbox war kein ausreichender Grund zum Zusammenführen. Geprüft wurden Gegenstand, Vergleich, Einheit, Bezugsfläche, Modalität, Zeitraum, Varianten und Bedingungen. So bleiben beispielsweise erster und zweiter Schnitt, Kapital- und Stimmrechtsanteile sowie verschiedene Greening-Streifen getrennt.

### Beispiel: Mindestgröße eines beantragten Feldstücks

Bei `req-12ef3449befb4c87` wurden „Beantragtes Feldstück“ und „Feldstückgröße“ zu einem Fakt mit dem vorhandenen Subject `plot_area` zusammengeführt:

```json
{
  "subject": {
    "id": "plot_area",
    "label": "Feldstückgröße"
  },
  "operator": "gte",
  "value": 0.05,
  "unit": "ha"
}
```

Dies ist ein verkürzter Ausschnitt des gespeicherten Fakts. Seine vereinigten Quellenbelege bleiben enthalten. Der Zahlenfilter und der Constraint-Spiegel führen dieselbe Mindestgröße ebenfalls einmal. Quelle: **BY23_27.pdf, physische Seite 30**.

Weitere Beispiele sind vollständige Spannen mit zusätzlich erfassten Einzelgrenzen, äquivalente Längen in Metern und Zentimetern sowie derselbe Termin unter verschiedenen Bezeichnungen. Im Zuge der Prüfung wurden auch ungenaue Gegenstände und Vergleichsrichtungen korrigiert: „nicht über 60 %“ bedeutet `lte: 60`; der Raufuttergemengeanteil an der Ackerfläche ist keine Tierhaltungsgröße und kein Leguminosenanteil innerhalb einer Saatmischung.

### Nachvollziehbare Historie

Jeder entfernte Fakt steht mit seinem unveränderten Originalobjekt in `structured.fact_history`. Der Eintrag enthält ursprünglichen Arrayindex, erhaltene Nachfolger-ID, Version, Herkunftsrelease und Begründung. Alle Auflagen-IDs, Originaltexte und Quellenstellen bleiben erhalten.

Die Anwendung leitet frühere Fakt-ID-Links auf den aktiven Nachfolger weiter. Aktuelle JSON-Pointer werden aus der bereinigten Datei bestimmt; alte numerische Arraypositionen werden nicht als dauerhaft stabile IDs behandelt. Das Original lässt sich weiterhin über die Historie nachvollziehen. Die PDF-Auswahl erzeugt durch die alten Fakt-IDs keine doppelten aktuellen Treffer.

## Klassifikationen und Quellen

Der Klassifikationsindex wurde aus den bereinigten Fakten neu erzeugt und unabhängig mit dem ursprünglichen V10-Archiv verglichen. Die Hauptklassifikationen sämtlicher Maßnahmen bleiben gleich. Auch sämtliche **1.233 Maßnahme/System/Klasse-Kombinationen des Faktenindex** und die **1.453 Kombinationen einschließlich Hauptzuordnungen** stimmen vor und nach der Bereinigung überein.

Auf Detailebene sinkt die Anzahl der Klassifikationsbelege von **3.975 auf 3.719**. Genauere Subjects und vereinigte Belege ersetzen bisherige doppelte Bindungen. Die zeitlichen Mahdbeschränkungen von K16/K17, Kulturartenanteile und ein ausdrücklich auf Weidefläche bezogener Tierbesatz behalten ihre fachlichen Filterbezüge auch dann, wenn ein alter Wortlaut entfällt.

Der reine Rechnungsbeleg-Meldetermin von K54 wird nicht mehr als Bewirtschaftungsdetail von Ackerland geführt. Die Maßnahme selbst bleibt ihrer Kategorie zugeordnet. Zwei mögliche neue Dauerkultur-Facetten aus einer ausdrücklich auf Ackerland bezogenen Greening-Saatmischung wurden ausgeschlossen. Bedingungen bleiben Bedingungen; Verbote werden nicht in positive Verpflichtungen umgedeutet.

Die Quellenprüfung der geänderten Auflagen umfasst **503 Quellenanker aus zehn PDFs auf 68 physischen Seiten**. Die Anker wurden mit dem Text der unveränderten Original-PDFs abgeglichen; zwei Tabellen wurden zusätzlich gezielt visuell geprüft. Dies ist keine neue vollständige visuelle Prüfung aller 306 Seiten.

## Berichte und Prüfung

- [Lesbarer Dublettenbericht mit Einzelentscheidungen](audit_v10_1/duplicate_review.md)
- [Vollständige Vorher-/Nachher-Daten und Paarentscheidungen](audit_v10_1/duplicate_review_proposal.json)
- [PDF-Quellenabgleich](audit_v10_1/duplicate_review_sources.json)
- [Unabhängiger Klassifikationsvergleich](audit_v10_1/classification_delta_review.json)
- [Reversibler Änderungsnachweis](audit_v10_1/corrections.json)
- Aktueller technischer Prüfstand (Git-Historie)

Die Prüfungen verwenden den tatsächlichen Python-Starter, echte HTTP-Dateien sowie die Originalfunktionen und Ereignishandler der Anwendung in einer DOM-Testumgebung. Alle Detailseiten und Quellen-/JSON-Verweise werden geprüft. Das Verfahren ersetzt keine native visuelle Browserabnahme und keinen tatsächlich auf Windows ausgeführten Start. Die ursprünglichen Auditbelege bleiben erhalten und lassen sich über die unveränderten historischen Generatoren reproduzieren.
