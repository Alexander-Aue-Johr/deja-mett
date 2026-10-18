# Prüfstatus in Deja METT

Der Prüfstatus gehört zu **einem Auflagenabsatz oder Quellenkontext**. Er bewertet nicht die ganze Maßnahme und ersetzt keine Entscheidung über die Förderfähigkeit.

| Anzeige | Bedeutung |
| --- | --- |
| **Detailprüfung offen** | Für diesen Absatz liegt noch keine dokumentierte Einzelprüfung vor. Er kann bereits automatisch oder in einer früheren Bearbeitung strukturierte Fakten erhalten haben. |
| **Geprüft · Fakten zugeordnet** | Der Absatz wurde einzeln gelesen; belegbare Aussagen sind als Fakten oder Regeln gespeichert. Die Begründung beschreibt die Entscheidung. |
| **Geprüft · keine eigenständigen Fakten** | Der Absatz wurde einzeln gelesen. Er enthält beispielsweise reine Prämien-/Referenzangaben oder optionale Beispiele, aus denen keine zusätzliche feste Auflage abgeleitet wurde. |
| **Geprüft · Zuordnung unsicher** | Der Absatz wurde einzeln gelesen, aber der Wortlaut oder seine Zuordnung bleibt mehrdeutig. Der konkrete Grund steht direkt daneben. |
| **Geprüft · Quellenkontext** | Es handelt sich um eine Einleitung, Überschrift oder einen anderen Kontext ohne eigenständige Auflage. Er bleibt verfügbar, erhält aber keine Auflagennummer. |

Der Filter zum Prüfstatus findet Maßnahmen mit mindestens einem entsprechend gekennzeichneten Absatz. Ein Treffer bedeutet deshalb nicht, dass sämtliche Auflagen dieser Maßnahme denselben Status besitzen.

## Unabhängig davon: Abdeckung und Sicherheit

**Teilweise strukturiert** bedeutet, dass die Fakten und Regeln den gesamten Absatz noch nicht vollständig wiedergeben. Ein einzeln geprüfter Absatz kann diesen Status behalten. Seine Prüfung ist abgeschlossen, soweit die begründete Erfassungsentscheidung reicht; seine vollständige Formalisierung ist damit nicht behauptet.

**Strukturiert** kennzeichnet eine gezielt modellierte Bedeutung. Auch diese Kennzeichnung entscheidet nicht automatisch, ob ein bestimmter Betrieb die Maßnahme in Anspruch nehmen darf. Der Mengenfilter prüft die ausgewählte Einzelbedingung. Weitere Pflichten, Ausnahmen, Geltungsbereiche und Genehmigungen können zusätzlich maßgeblich sein.

Fakten besitzen außerdem eine **Ableitungssicherheit** (`extraction.confidence`). Die Fundstelle besitzt eine eigene Kennzeichnung (`evidence.locator_status`): Ein spezifischer Faktenanker ist enger als der übergeordnete Quellabschnitt. Ein breiterer, sicher zugeordneter Abschnitt wird verwendet, wenn der Textabgleich keine belastbare engere Position liefert. Das sagt nichts darüber aus, ob der ganze Absatz bereits vollständig formalisiert ist.

## Stand der V3-Einzelprüfung

Alle 1.191 zuvor faktfreien V2-Einträge wurden einzeln geprüft. 22 davon sind anschließend als selbständige Überschriften oder Fragmente aufgelöst worden; ihre Texte, Prüfentscheidungen und Ziel-IDs bleiben im Reparaturprotokoll. Kein aktiver faktfreier Eintrag bleibt ohne dokumentierten Status.

754 schon zuvor strukturierte Absätze wurden in dieser Revision nicht zusätzlich vollständig nachgeprüft. Sie werden deshalb nicht pauschal als erneut einzeln geprüft markiert. Vier weitere, zuvor bereits strukturierte Absätze erhielten im Zuge der Röhricht-Satzreparatur eine dokumentierte gezielte Prüfung.

Die Zahlen und einzelnen Begründungen sind in [REVIEW_V3.json](REVIEW_V3.json), die Änderungen an Quellenkontexten in [CONTEXT_REPAIRS_V3.json](CONTEXT_REPAIRS_V3.json) und die integrierte Datenprüfung in [QA_REVIEW_V3.json](QA_REVIEW_V3.json) nachvollziehbar. Die vollständigen Datenfelder und Verarbeitungsregeln erklärt [DATENMODELL.md](DATENMODELL.md).
