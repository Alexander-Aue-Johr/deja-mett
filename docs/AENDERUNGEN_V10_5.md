# Deja METT 10.5 – Zuordnungsabgleich

## Umfang

Neuer Navigationspunkt **Nachvollziehen → Zuordnungsabgleich**. Kein Schreibzugriff
auf Klassifikationen, Taxonomien, Auflagen, PDF-Quellen oder Maßnahmenversionen.
Sämtliche 458 Maßnahmen behalten exakt ihre vorherigen Dateiinhalte und die
Katalogversion `0.10`. Die Anwendungskennung in package.json lautet `10.5.0`.
Auch die vorhandene Changelog-Datendatei wurde aus Gründen der Datenintegrität
nicht verändert; dieser Nachtrag liegt separat vor.

## Datenbasis und Gruppierung

Das gelieferte Excel enthält 884 logische Datensätze (759 Originaleinträge und
125 ergänzte Deja-METT-Datensätze). 115 JRC-CSP-Abweichungszeilen beziehen sich auf
90 Maßnahmenfassungen. Gleiche Vergleichsfälle derselben Fassung werden mit
allen zugehörigen Excel-Zeilennummern zusammen angezeigt.

Die drei Gruppen verwenden die ursprünglichen Excel-Spalten. Der heutige
Korrekturstand verändert diese historische Gruppierung nicht:

| Gruppe | Excel-Einträge | Maßnahmenfassungen | Vergleichscodes |
|---|---:|---:|---:|
| Code fehlt bei Handzuordnung | 27 | 19 | 6 |
| Code fehlt bei Deja METT | 53 | 42 | 13 |
| Keine Codes stimmen überein | 38 | 31 | 10 |

Drei Zeilen enthalten fehlende Codes auf beiden Seiten und gehören daher zu
zwei Gruppen. Die Gruppensumme ist ausdrücklich keine Zahl unterschiedlicher
Zeilen. Die weitere Gliederung in Codes und 31 fachliche Begründungsmuster ergibt
108 Code-/Begründungscluster. Auf die Codegruppen verteilt werden 269 Fallkarten
angezeigt; dies sind ebenfalls keine 269 unterschiedlichen Maßnahmen.

Getrennt sind unter anderem: optionale Nutzungscodes bei K10, ausdrücklich
vorgeschriebene Mahd-oder-Hüte-Alternativen bei K18/A24/B30, Hüten als Ausnahme bei
A32, Raufutterfresser-/Besatzregeln bei B20/B21, alpine RGV-Regeln, unspezifische
Milcherzeugung, benannte Rinder, tierartoffene NRW-Beweidung, Teichverzicht,
Streuobst mit unterschiedlicher Unternutzung, Ausgangs-/Zielnutzung bei Umwandlung,
maschinenabhängige Flächengeltung und unvollständig belegte Referenzfassungen.

Alle KI-Bewertungen und KI-Begründungen sind unverändert übernommen. Neue
Clustertexte sind ausdrücklich Einordnung und Diskussionsfragen, keine neue
Klassifikationsentscheidung.

## Importauffälligkeiten

In vielen leeren Feldern steht der Textwert `40`. Er wird ausschließlich in der
Arbeitsansicht als leer behandelt. Der echte numerische Originaldatensatz 40
bleibt erhalten. Sechs mehrzeilige Beschreibungen wurden über zehn physische
Folgezeilen verteilt; die Fortsetzungen wurden aus derselben Excel-Datei
rekonstruiert. Betroffene Ursprungsdatensätze: 202, 204, 211, 213, 215, 219.
Dadurch bleibt insbesondere der Z45-Fall erhalten. Das Excel-Original ist
bytegleich im Paket enthalten. Nichtkanonische Tokens wie `OPRMo` werden
gekennzeichnet und nicht automatisch mit OPRM gleichgesetzt.

Prüfprotokoll: `docs/zuordnungsabgleich/input_quality.json`; nachvollziehbare
Arbeitsansicht: `docs/zuordnungsabgleich/source_records.json`.

## PDF, Topologie und JSON

Die vorhandenen Viewer und Taxonomiefunktionen werden wiederverwendet. Für
historische Hand-/Deja-Codes öffnet JSON den tatsächlichen Originalwert im neuen
Analyse-JSON. PDF öffnet den Beleg der zugehörigen KI-Begründung. Das bedeutet
nicht, dass alle nebeneinander genannten Codes durch jeden dieser Belege gestützt
werden. „Katalog heute“ verwendet dagegen die bereits vorhandenen Buttons zur
aktuellen kanonischen Klassifikationszuordnung. Die Topologie zeigt stets den
aktuellen Zuordnungskontext der Maßnahme. Nicht vorhandene Klassen werden nicht
als heutige Zuordnung fingiert.

## Technische Übernahmeprüfung

Alle 47 Excel-Einträge mit bevorzugter Handzuordnung, entsprechend 37 eindeutigen
Maßnahmenfassungen, stimmen im Ausgangsstand mit der dokumentierten Empfehlung
überein. Alle 37 Fassungen haben einen nachgewiesenen Korrekturbeleg aus 10.3;
keine war schon als komplette Codemenge identisch. Auf Codeebene waren 38 Codes
bereits vorhanden und 75 wurden seinerzeit ergänzt. Keine Übernahme fehlt.

Die Prüfung wird beim Öffnen gegen die geladenen Hauptzuordnungen ausgeführt.
Fehlende Maßnahmen, fehlende Codes, zusätzliche aktuelle Codes und eine
Übereinstimmung ohne Änderungsnachweis sind getrennte Zustände. Die Empfehlungen
berücksichtigen den in 10.3 dokumentierten Umgang mit Suffixen/bedingten Bezügen.
Die technische Prüfung ist keine fachliche Neubewertung.

## Methodische Analyse

Der Analyseabschnitt enthält konkrete Fälle, Definitionen, Vergleichstabellen,
Facettenvorschläge und offene Entscheidungen. Wichtige Ergebnisse:

* DCOW heißt sowohl bei CAPRI als auch in der CSP-Liste Milchkühe. CAPRI hat
  zusätzlich den breiteren REGIO-Code CATT. Eine CSP-Zuordnung DCOW/OCAT für
  unspezifische Rinder ist eine Projektion auf Teilklassen, keine neue Definition
  von DCOW. Die disjunktive Abdeckung ist von zwei gleichzeitig vorausgesetzten
  Betriebszweigen zu unterscheiden.
* Belegte Quelle, plausible Spezialisierung, bloße Teilnahmemöglichkeit und
  ausdrücklich ausgeschlossene Nutzung wurden bisher nicht durchgehend nach
  demselben Maßstab behandelt. Beispiele betreffen K10, B20/B21, Heumilch und
  Nutzungsverzicht in Teichen.
* **Erneut belegter Widerspruch bei B20/B21:** Die bisherige KI-Begründung behauptet
  einen Ausschluss von Hütungen/Sommerweiden für Wanderschafe. Die angegebene
  physische PDF-Seite 28 in BY_14_20_v3.pdf nennt sie dagegen als förderfähig;
  ausgeschlossen werden in diesem Satz Streuwiesen. Der alte Text bleibt
  unverändert sichtbar und erhält einen gesonderten Quellenhinweis. Die Frage,
  welche Klasse an welcher Ebene daraus folgt, bleibt offen.
* In den eingebundenen 14 CSP-Kategorien und CAPRI-Tabellen 1–9 fehlt eine eigene
  Tierklasse Raufutterfresser. Der CAPRI-Futtercode FDGR ist kein Ersatz dafür.
  Daraus wird nicht behauptet, im gesamten technischen CAPRI-Modell existiere
  überhaupt keine entsprechende interne Sammelmenge.
* Empfohlen wird zur Diskussion eine separate ergänzende Begriffsschicht und
  eine Trennung von Taxonomie/Klasse, Beziehung, Evidenz und Geltungsbereich.
  Originaltaxonomien und ihre Versionsangaben bleiben unverändert. Potenzielle
  LLM-Verwechslungen werden als Risiken, nicht als gemessene Fehlerursache
  dargestellt.

Definitionsquellen sind direkt im Analyseabschnitt mit Herkunft/Prüfgrenze verlinkt.

## Gemeinsame Rückmeldungen

Unter jedem Cluster gibt es Name und Kommentar. Nach 800 ms Eingabepause erfolgt
eine automatische Speicherung. Die Erfolgsmeldung ist ausschließlich
„Gespeichert“. Rückmeldungen verschiedener Browser werden getrennt gespeichert,
aktuelle andere Kommentare sind beim erneuten Öffnen der Seite sichtbar. Fehler
bleiben erkennbar; es gibt kein fingiertes Erfolgssignal und keine
Historienansicht. Technische Speicher- und Deploymentdetails sind separat in
`docs/ZUORDNUNGSABGLEICH_BETRIEB.md` beschrieben.

Wichtig für statisches Hosting: Die Seite selbst benötigt keinen neuen Dienst,
**gemeinsame Kommentare aber schon**. Der bestehende Python-Starter enthält die
API. Bei Apache/nginx muss `/api/review/` an diesen Prozess weitergeleitet werden,
sofern nicht ohnehin schon das gesamte Dashboard weitergeleitet wird.

## Tests und Grenzen

Die abschließenden Protokolle liegen unter `docs/qa/`. Getestet werden unter
anderem Vollständigkeit der Fallzuordnung, unveränderte Quelldaten, tatsächliche
Umsetzung der genehmigten Empfehlungen, JSON-Pointer, Server-Schreibschutz,
atomare Speicherung, Versionskonflikte, getrennte Autoren, tatsächliches HTTP,
HTTPS mit Zertifikats-/Hostnamenprüfung und eine echte nginx-API-Weiterleitung.

Die native Chromium-Darstellung und Eingabe werden als lokale Renderer-Fixture
mit Originalmodulen geprüft. Die Browsernavigation zum lokalen Server wird hier
administrativ blockiert. Deshalb kein Anspruch auf vollständige native
End-to-End-Prüfung der Netzwerk-/PDF-Worker-Strecke: PDF-Transport ist in der
Renderer-Fixture ein Testdouble; HTTP/PDF-Auslieferung und Feedback-API werden
getrennt real ausgeführt. Apache-Konfiguration und Windows wurden nicht nativ
in dieser Umgebung gestartet.

Die Analyse ist eine gezielte Nachprüfung von Begründungsmustern und Definitionen,
keine vollständige neue Einzelprüfung aller 458 Maßnahmen oder aller JRC-Codes.

## Abschlussprüfung

278 JavaScript-Tests und 226 Python-Tests bestanden. 11 native Chromium-Renderer-
Prüfungen inklusive Maus-/Tastatureingaben, Debounce, Kommentarwiederherstellung,
Topologie-/JSON-Aktionen und schmalem Layout bestanden. Der Renderer verwendet
lokal geladene Originalmodule ohne Browsernetzwerk; die PDF-Übertragung ist darin
ein Testdouble. Eine direkte Browsernavigation zum gestarteten Server war mit
`ERR_BLOCKED_BY_ADMINISTRATOR` gesperrt. Davon getrennt wurden reale HTTP-Aufrufe,
Kommentar-Persistenz über einen Prozessneustart, HTTPS mit geprüfter Vertrauenskette
und Hostname sowie nginx als Reverse Proxy erfolgreich ausgeführt. Windows und
Apache wurden nicht nativ ausgeführt. Siehe `docs/qa/release-v10_5.json`.
