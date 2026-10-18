# Deja METT – Änderungen in Version 3

Diese Fassung setzt den bereitgestellten V2-Projektstand fort. Start und lokaler Betrieb bleiben gleich: ZIP vollständig entpacken, unter Windows `START.bat`, sonst `python3 start.py` ausführen. Alle 18 Original-PDFs sind unverändert enthalten.

## Navigation zwischen Dashboard, PDF und JSON

PDF-Markierungen öffnen eine Liste der zugehörigen Maßnahmen **und konkreten Felder**. Die Auswahl führt zum betreffenden Dashboarddetail, öffnet auch verschachtelte eingeklappte Bereiche, scrollt die Angabe in den sichtbaren Bereich und hebt sie für etwa 2,4 Sekunden blau hervor. Bei aktivierter Einstellung für reduzierte Bewegung erfolgt der Sprung ohne Animation. Bleibt die Maßnahme dieselbe, geht die PDF-Auswahl nicht verloren.

Jeder belegte Detailbereich hat zusätzlich einen JSON-Knopf. Dieser öffnet den tatsächlich gespeicherten Datensatz mit Dateipfad und JSON Pointer. Beispielsweise adressiert `/42/structured/facts/0` das erste strukturierte Faktobjekt im 43. Eintrag von `data/requirements.json`. Der Viewer zeigt die reale Datei und keinen aus dem Dashboard rekonstruierten Ersatz. Auch Prämien, Klassifikationscodes, Regeln und einzelne Beziehungen haben eigene Adressen. Die Feld-ID disambiguiert Beziehungen, deren Text und PDF-Beleg identisch sind.

Der Quellenbereich besitzt unabhängig schaltbare PDF- und JSON-Ansichten. Sind beide geöffnet, steht PDF oben und JSON unten. Der horizontale Anfasser verteilt die Höhe; der vertikale Anfasser steuert weiterhin die Breite von Dashboard und Quellenbereich. Beide sind auch per Tastatur bedienbar. Ein- und Ausblenden erhält Kontext und Lesestand. JSON wird lesend angezeigt; große Listen öffnen ihre Äste in Abschnitten. Ein Knopf führt zur gewählten JSON-Stelle zurück.

Der JSON-Viewer nutzt die explizite Liste kanonischer Dateien. Der Katalogbau kopiert diese Dateien bytegleich nach `web/data/canonical/` und veröffentlicht ihre SHA-256-Prüfsummen. Deshalb funktioniert die Funktion auch beim statischen Export ohne zusätzlichen API-Server. Die bearbeitbare Grundlage bleibt `data/`.

## Gestaltung und Orientierung

Die Sidebar hat eine dunkle Schieferoberfläche, helle Kreideschrift und das neue, lokal eingebundene Vektorwortzeichen **Deja METT**. Deja ist weiß und geschwungen; METT besteht aus roten Schablonenbuchstaben. Das F-Zeichen entfällt. Die Fußzeile lautet „Dreimal gewolft. Frischer denn je.“

Die bisherigen hellgrünen Akzente sind durch helle und satte Emailleblautöne ersetzt. Die PDF-Farbgruppen bleiben unterscheidbar: Gelb für die Auswahl, Blau für die aktuelle Maßnahme, Türkis für kombinierbare Maßnahmen, Violett bzw. Rosa für die beiden Erweiterungsrichtungen und Grau für andere Zuordnungen.

Die Kopfzeile bleibt beim Scrollen des Dashboards sichtbar. Sie zeigt Bundesland, Förderperiode, Maßnahmencode und Titel. Aufklapppfeile verwenden kodierungsunabhängige CSS-Escapes; der lokale Server liefert Text, JavaScript, JSON und SVG ausdrücklich als UTF-8 aus.

## Einzelprüfung zuvor faktfreier Absätze

Alle **1.191 eindeutigen V2-Einträge ohne strukturierte Fakten** wurden vollständig einzeln gelesen. Die ursprünglichen Texte, IDs und Text-Hashes sind in zwei eingefrorenen Inventaren erhalten. Die Entscheidungen sind explizit verfasst und reproduzierbar; eine pauschale Regex-Klassifizierung wurde nicht als Einzelprüfung ausgegeben.

Die ursprünglichen Prüfentscheidungen vor der anschließenden Kontextzusammenführung verteilen sich wie folgt:

| Prüfentscheidung | Einträge |
| --- | ---: |
| Geprüft – Fakten zugeordnet | 774 |
| Geprüft – keine eigenständigen Fakten | 247 |
| Geprüft – Quellenkontext | 160 |
| Geprüft – Zuordnung unsicher | 10 |
| **Gesamt** | **1.191** |

Diese Prüfung ergab **1.120 zusätzliche Fakten und 118 zusätzliche Regeln**. Weitere gezielte Quellenreparaturen ergänzten bzw. ersetzten Aussagen in den betroffenen Absätzen. Der endgültige Bestand enthält:

| Kennzahl | V3 |
| --- | ---: |
| Maßnahmenfassungen im regulären Katalog | 382 |
| Gesonderte Platzhalter | 5 |
| Auflagen- und Kontexteinträge | 1.927 |
| Davon unnummerierte Quellenkontexte | 141 |
| Absätze mit strukturierten Fakten | 1.534 |
| Strukturierte Fakten | 2.756 |
| Logische Regeln | 165 |
| Absätze mit numerischen oder zeitlichen Suchfacetten | 622 |
| Numerische oder zeitliche Suchfacetten | 1.297 |
| Quellenannotationen | 8.390 |
| Zugeordnete Textrechtecke | 19.494 |

Kein aktiver faktfreier Eintrag bleibt ohne dokumentierten Prüfstatus. Die 754 bereits zuvor strukturierten, in dieser Revision nicht vollständig nachgeprüften Einträge erhalten keine pauschale neue Einzelprüfungsbestätigung. Sie bleiben als „Detailprüfung offen“ unterscheidbar. Die fünf nach der Quellenreparatur weiterhin mehrdeutigen Einträge tragen ihre konkrete Begründung.

Der Prüfstatus und die semantische Abdeckung sind getrennte Angaben. Ein individuell geprüfter Absatz kann weiterhin nur teilweise formalisiert sein. „Geprüft“ besagt, dass eine begründete Erfassungsentscheidung vorliegt; es besagt keine vollständige fachliche Freigabe der ganzen Maßnahme.

### Beispiele der erweiterten Strukturierung

- Handlungen, Verbote, Erlaubnisse, Genehmigungen und zulässige Empfängerkategorien sind auch ohne Zahlenwert filterbar.
- Streifenbreiten von 10 bzw. 6 Metern, eine Ertragsmesszahl von mindestens 4.000 und unterschiedliche Anforderungen an Anbauanzahl und Artenzahl bleiben getrennte Merkmale.
- Zwei unmittelbar vorangehende Jahre Ackernutzung bedeuten eine Mindestvornutzung, kein Verbot längerer Ackernutzung.
- Mahd, Beweidung oder Mulchen einer Grünstreifenfläche bleiben eine Alternative mit jährlicher Mindestfrequenz.
- Fünf **Werktage** werden nicht in fünf Kalendertage umgerechnet. Bedingungen und Genehmigungsvorbehalte bleiben mit der Erlaubnis verbunden.
- Reine Vergütungstabellen, Zitationsjahre, Nutzungscode-Ziffern und GV-Umrechnungen erzeugen keine erfundenen Bewirtschaftungsgrenzen. Echte finanzielle Bewilligungsschwellen besitzen eigene Dimensionen und werden nicht als Förderprämie ausgegeben.
- Beispielhafte Zusatzauflagen einer individuell festzusetzenden Vergütung werden nicht zu zwingenden Pflichten jedes teilnehmenden Betriebs erklärt.

## Zusammenhängende Quellen und korrigierte Zuordnung

**94 protokollierte Textänderungen an 89 Einträgen** verbinden Einleitungen und Unterpunkte, entfernen angehängte Folgeüberschriften oder ergänzen nachweislich fehlende Textteile. **22 eigenständige Header bzw. Fragmente** wurden als separate Datensätze aufgelöst; das Reparaturprotokoll führt ihre Ziel-IDs und ursprünglichen Texte weiter.

Die VNP-Beispiele erscheinen nun etwa als:

> Antragsberechtigt sind: Landwirte, Zusammenschlüsse von Landwirten …

> Förderkriterium ist, dass (K) die Mindestgröße einer Maßnahmenfläche 0,05 ha beträgt, …

Einleitung und Einzelpunkt behalten getrennte Quellenreferenzen und werden gemeinsam hervorgehoben. Die zugehörigen Fakten können zusätzlich engere eigene Zeilenanker besitzen. Eine Einleitung ist keine eigenständige nummerierte Auflage. Weitere reine Titel bleiben als unnummerierter Quellenkontext sichtbar und lassen sich weiterhin in PDF und JSON öffnen.

Weitere gezielte Reparaturen:

- Vier getrennte Röhrichtmahd-Sätze sind vollständig zusammengeführt. Die Erlaubnis vor dem 1. März **oder** nach dem 30. September wird als zwei saisonale Alternativen dargestellt; daraus wird keine jährliche Mahdpflicht abgeleitet.
- Die verlorenen Tiefstellungen in `CCWasser1` und `CCWasser2` wurden anhand des Original-PDFs wiederhergestellt. Auch die bislang ausgelassenen Tiefstellungszeichen besitzen nun ihre korrekten Textrechtecke.
- Der fehlende Vorspann des K88-Kriteriums zur Anlage von Struktur- und Landschaftselementen wurde aus dem Original ergänzt.
- Ein irrtümlich Q07 zugewiesenes Ende eines G28-Absatzes wurde aus Q07 entfernt. Der vollständige G28-Beleg bleibt erhalten.
- Der tatsächlich im PDF widersprüchliche Wiesenlebensraum-/Kombinationssatz wurde nicht still aufgelöst; er bleibt als unsicher geprüft gekennzeichnet.

Für **2.427 von 2.756 Fakten** ist eine eigene, aus den PDF-Zeilen abgeglichene Fundstelle vorhanden. Bei 329 Fakten bleibt der gesicherte übergeordnete Quellenabschnitt das Sprungziel. Es werden keine vermeintlich präzisen Rechtecke aus unsicherer Textausrichtung erfunden.

## Nachvollziehbarkeit und erneute Prüfung

Wichtige Protokolle:

- `REVIEW_V3.json`: jede der 1.191 ursprünglichen Prüfentscheidungen mit Text-Hash und Begründung.
- `CONTEXT_REPAIRS_V3.json`: Textänderungen, aufgelöste IDs und Zielzuordnung.
- `FACT_ANCHORS.json`: spezifische Quellenanker und begründete Rückfälle auf den Elternabschnitt.
- `PRUEFSTATUS_V3.md`: Bedeutung der Prüf- und Abdeckungsangaben.
- `qa/`: konkrete Testläufe und HTTP-Prüfung der aktuellen Fassung.

Die ursprünglichen Review-Patches lassen sich mit `python3 tools/review_v3_a.py --check` und `python3 tools/review_v3_b.py --check` prüfen. Die Inventare unter `analysis/review_v3_a/` und `analysis/review_v3_b/` bleiben dafür Teil des Projekts. Der allgemeine V2-Extraktor überschreibt ausdrücklich geprüfte V3-Inhalte und gezielte V3-Quellenreparaturen nicht.

Die automatisierten Regressionstests prüfen Navigation, Quellenzustände, JSON Pointer, große JSON-Bäume, Ladewechsel, Filter, Prämien, Text-/Quellenintegrität und die neuen Kontextfälle. PDF-Prüfsummen und sämtliche Referenzen werden beim Katalogbau validiert. Ein interaktiver visueller Browsertest ist für diese Erstellungssitzung nicht als abgeschlossen ausgewiesen.
