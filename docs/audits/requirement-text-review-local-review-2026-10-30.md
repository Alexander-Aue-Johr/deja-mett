# Lokale Gegenpr?fung: Auflagentext-Pr?fwerkzeug

Datum: 30.10.2026. Basis: Hessen-Commit 4461d52; SCE-Request 4d0fb1e68eae417fac301294d697540a.

## Urteil

Die Umsetzung ist zur weiteren Verwendung empfohlen. Sie liefert nachvollziehbare Verdachtsf?lle samt Quellenkontext und ?ndert keine kanonischen Daten. Kein Hinweis auf erfundene zentrale Probelaufzahlen oder eine blo? auf gr?ne Tests zugeschnittene Scheinimplementierung gefunden. Das ist keine Aussage ?ber die Absicht des urspr?nglichen Modells und keine vollst?ndige Messung von Pr?zision oder Recall.

Die drei Module trennen Textheuristik, Quellenzugriff und CLI. Vorhandene Projektfunktionen werden wiederverwendet. Ein allgemeiner Ausnahmen-Solver wurde begr?ndet nicht umgesetzt; dessen Verzicht ist angesichts partieller Formalisierung plausibel. Klassifikationen und Vererbung werden als Kontext ausgegeben, nicht eigenm?chtig neu beurteilt.

## Tats?chlich nachgepr?ft

- Alle zehn Archivoperationen vor Anwendung gegen Ausgangs-/Ergebnispr?fsummen gepr?ft. Hessen vorher separat committet. Keine ?nderungen unter data/ oder sources/ im resultierenden Git-Diff.
- Alle 53 gelieferten neuen Tests bestanden. Gepr?fte Testf?lle betreffen unter anderem vollst?ndige Texte, korrelierte L?ngenmerkmale, explizite Quellenkontexte, Spalten, echte PDF-Geometrie, fehlende Abh?ngigkeiten/Quellen, falsche Pr?fsummen, Anwendbarkeit, Filter und unver?nderte Eingaben.
- Eigener vollst?ndiger Standardlauf zweimal: byteidentische JSON-Ausgabe mit jeweils 591280 Bytes, zehn vollst?ndigen Pr?fpaketen und keinen fehlenden Quellenkontexten in diesen Paketen.
- Reproduzierte Bestandszahlen: 6810 aktive Anforderungen, 1025 Quellenkontexte, 531 Kandidaten; P1 84, P2 270, P3 177. Verdachtsarten stimmen mit der gelieferten Antwort ?berein, unter anderem 41 Quelllauf-Fortsetzungen, 24 m?gliche End?berschriften und 34 auff?llige Satzenden. Keine Umdeutung dieser Zahlen zu best?tigten Fehlern.
- Die vier berichteten F?lle wurden gezielt mit der CLI und tats?chlich aus den lokalen PDF-Dateien extrahierten markierten und benachbarten Zeilen gepr?ft: req-he-c-1-object-2026 enth?lt C.1.2 Zuwendungsempf?nger; req-he-e-1-plot-change-2026 enth?lt den Beginn der folgenden E.2-?berschrift; req-sh-rastplaetze-vertragsdauer-2026 verliert die Fortsetzung hinter Verl?ngerung der; req-he-c-3-5-use-and-payment-exclusion-2026 schneidet die Kombinationsbestimmung ab und enth?lt eine Folge?berschrift. Die passenden Originalfortsetzungen sind im Kontext sichtbar. Das ist ein textlicher Quellenvergleich, keine vollst?ndige Fachpr?fung dieser Ma?nahmen und keine manuelle Seitenbildpr?fung in diesem Review.
- Negativprobe req-v5-byh-2022-legal-basis: Der bewusst umfangreiche Quellenkontext wird nicht als Verdachtsfall eingestuft.

## Zwei unabh?ngig gefundene und korrigierte Werkzeugfehler

1. Ein Verweisabbruch nach Zf. wurde anders als Ziff. weder als offener Verweis noch als innerhalb eines Quelllaufs fortgesetzter Satz erkannt. Abk?rzungsschutz und Enderkennung erg?nzt. Zwei neue Regressionen pr?fen Textsignal und Quellenfortsetzung.
2. Beim tats?chlichen CLI-Standardlauf schrieb der veraltete fitz-Import eine Diagnose auf stdout. json.loads scheiterte trotz erfolgreichem Exitcode. Das Werkzeug verwendet jetzt den aktuellen pymupdf-Import mit Kompatibilit?tsfallback und leitet Importausgaben nach stderr. Eine neue Regression simuliert einen lauten optionalen Import und sichert einen sauberen stdout-Stream. Die beiden wiederholten Standardl?ufe wurden nach dieser Korrektur erfolgreich als JSON geparst.

Nach den Korrekturen: 41 Text-/Quellentests plus 15 CLI-/Kontexttests, insgesamt 56 bestanden. git diff --check ohne Befund. Kein Abschw?chen bestehender Tests oder Validatoren. Historische mitgelieferte Pr?fprotokolle bleiben als solche erhalten; sie behaupten keine Ausf?hrung unserer zus?tzlichen Gegenproben.

## Praktische Grenzen

Heuristische Satz-/?berschriftenmuster erkennen nicht jede Formulierung. Relative p95-Schwellen markieren auch berechtigte lange Auflagen. Quellenlauf-Signale beruhen zun?chst auf gespeicherten Erfassungsdaten; die unabh?ngig extrahierten PDF-Nachbarzeilen sind eine zus?tzliche Evidenzschicht mit ausdr?cklich unsicherer Lesereihenfolge. Ein einzelner Kandidat kann umfangreichen Kontext erzeugen: zehn Standardpakete umfassen hier etwa 591 kB JSON. Keine vollst?ndige Fachentscheidung, kein automatisches Aufteilen und keine Korrektur kanonischer Texte. Fehlalarme und F?lle ohne Trigger bleiben m?glich.

Die weiteren in der gelieferten Antwort behaupteten 29 bestehenden Tests, vier JavaScript-Dateien und s?mtliche 200 PDF-Pr?fungen wurden in dieser lokalen Gegenpr?fung nicht erneut vollst?ndig ausgef?hrt. Der Patch ?ndert keine bestehende Anwendungsauswertung oder Fachdaten. Noch kein Commit des Werkzeug-Patches erstellt.
