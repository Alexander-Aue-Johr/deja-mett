# MV-DGL: lokale fachliche Gegenprüfung des SCE-Patches

Prüfdatum: 2026-10-30. Vergleichsbasis: Commit 56328f0 und SCE-Patch 6f49a586fc2b451894da5b5246c8d35b. Ergebnis: Bei der Gegenprüfung der Patchänderungen kein bestätigter neu eingeführter fachlicher Fehler gefunden. Keine fachliche Vollabnahme des gesamten MV-Bestands und keine menschliche oder behördliche Freigabe.

## Tatsächlich geprüfter Umfang

- Vorher/nachher der 40 veränderten Anforderungen einschließlich neuer Bedingungen und veränderter Regelverknüpfungen, 31 Normalisierungen, sechs Sperrfensterrollen, vier Assertions und acht neuer Beziehungen. Die Quellentexte der 40 Anforderungen sind unverändert. Acht Fakten kommen hinzu; die Regelzahl steigt netto um eins. Entfernte separate Mahdausnahmeregeln werden in erhaltene ODER-Ausnahmen aufgenommen.
- 31 gemeinsame Anwendungszuordnungen: Zielmaßnahmen und Reihenfolge erhalten; Gruppierung als gemeinsamer Richtlinien-/Vollzugskontext. Keine zusätzliche fachliche Pflicht und keine Umdeutung der bedingten 6.6-Erben.
- Lokale Originale: Richtlinie 14.12.2023, insbesondere physische Seiten 5–16 und 19; FAQ 24.04.2026 S. 5; Vortrag 22./23.04.2026 S. 56–57; Berichtigung S. 2; amtliche Übersicht S. 204. Relevante Richtlinienstellen 5.3–5.5, 6.2.4.6, 6.2.5, 6.3.12, 6.5.2, 6.6 und 7.1.3 wurden auch im vorherigen lokalen Prüfschritt gelesen. Berichtigung S. 2 und FP-528-Tabelle S. 57 in dieser Gegenprüfung zusätzlich als gerenderte Seiten betrachtet.
- Das Landesrechtsportal wurde geöffnet, lieferte im Werkzeug aber nur seinen JavaScript-Hinweis. Keine zusätzliche Online-Fassungsbestätigung daraus abgeleitet.

## Beurteilung der Änderungen

| Bereich | Ergebnis und Grenze |
|---|---|
| Abzüge 5.3–5.5 | Schutzgebietsabzug entfällt bei einschlägiger Natura-Lage; Ökoabzug entfällt bei tatsächlich wirksamer Schutzgebietskürzung. IF und UNLESS widersprechen sich insoweit nicht mehr. Keine doppelte Kürzung. Qualifizierte Schutzgebietslage bleibt eine nachzuweisende Voraussetzung. |
| Minderbesatz 6.3.12 | Tatsächlich zugelassene Absenkung wird nicht erneut durch den Standardpfad auf 1,3 RGV/ha angehoben. 0,8-Untergrenze bleibt als gesonderter bedingter Fakt vorhanden. Der Regelbaum allein ist kein vollständiger Besatzprüfer. |
| Pflege 6.2.4.6 | Ausnahme ist tatsächlich zugelassene Pflege bis 15. März, kein beliebiger Antrag und keine unbefristete Freigabe. Die wiederkehrende Sperre bleibt 1. März bis 30. September. |
| Mahd 6.5.2 | Freimähen und genehmigte spätere Erstmahd können unabhängig voneinander die jeweilige Endgrenze ausnehmen. Reine Weide wird nicht zur Mahd verpflichtet. Die Ausnahme vom frühesten Mahdtermin bleibt getrennt von der Genehmigung einer späteren Erstmahd. |
| Schonfläche 6.2.5c | 1. Juli ist notwendige Voraussetzung der Anerkennung der gesamten Fläche als Schonfläche im Ein-Schnitt-Fall. Daraus entsteht weder eine allgemeine Schnittfreigabe noch eine automatische Anerkennung. |
| Sperrfenster | Die ausgeschlossenen Pflege-/Schadensbeseitigungszeiträume werden im Erfüllungsfilter außerhalb der Spanne erfüllt. Die Rolle beschreibt den Filter, nicht automatisch die Wahrheit eines AST-Prämissenfakts. |
| Wiesenbrüter-Erben | Tatsächliche konkrete Terminabweichung in betreuten Gebieten wird bei Terminbedingungen berücksichtigt. Zusätzliche Mahd, Besatz und Beräumung werden dadurch nicht pauschal aufgehoben. Die abgestimmten Termine werden nicht automatisch ermittelt. |
| Variantenwahl | Exklusive Auswahl wird auf dieselbe Verpflichtungsfläche und dasselbe Jahr begrenzt. Bei 7.1.3 ausdrücklich als Entscheidung zwischen Besatzvarianten belegt; bei 6.6.1 als alternative Grundlage aus dem Regelungszusammenhang nachvollziehbar. Keine pauschale Exklusivität auf Betriebsebene. |
| Normalisierung | Duldung, Flächentauschverbot, Variantenwechsel und Konditionalität sind keine aktive Grünlanderhaltung. Ungemähter Schonflächenanteil ist kein vorgeschriebener gemähter Anteil. Entfernte überdehnte Tätigkeits-/Gegenstandszuordnungen sind sachgerecht; Restmodell bleibt partial. |
| Vier Assertions | Bedingungsmodalität und Kontexte folgen den korrigierten Fakten/Regeln. Keine neue globale Klasse; keine vollständige neue Taxonomieprüfung behauptet. |
| ÖR 1d | FAQ belegt Ausschluss mit FP 525; Vortrag belegt Programmbezeichnung. Beziehung bleibt auf Variante 6.2 und dieselbe Fläche begrenzt, ohne Aussage zu FP 526. |
| Ökolandbau | Sieben Beziehungen betreffen gemeinsame Programmteilnahme, ausdrücklich keine automatische Flächenkombination und keine Gesamtprämie. FP 528 steht im Originalvortrag. |
| Berichtigung/Fassung | Neue Berichtigung belegt Gliederung 6.6.2–6.7.3; keine neue materielle Pflicht erfunden. Übersicht enthält unter 630-467 Richtlinie und Berichtigung, belegt nur ihren Veröffentlichungsstand. |

## Integrität und tatsächlich ausgeführte Verifikation

Im vorherigen lokalen Anwendungs- und Prüfschritt: alle 25 Dateioperationen gegen Vorher-/Nachher-Prüfsummen geprüft; beide heruntergeladenen Original-PDFs gegen Größe und SHA-256 geprüft; 34 MV-Python-Tests und 11 JavaScript-Tests bestanden; `python -m tools.build_catalog --check --verify-pdfs` meldet lokal `Catalogue valid` (761 Maßnahmen, 6810 Anforderungen, 26827 Annotationen). `git diff --check` ohne Befund. Änderungen in gemeinsamen Fachdateien auf MV begrenzt; andere Landesmaßnahmen unverändert.

Diese Läufe wurden in dieser fachlichen Gegenprüfung nicht erneut ausgeführt, da seitdem keine Fach-/Programmdateien geändert wurden. Die im SCE-Bericht genannten 21 Export-Assetmeldungen traten im vollständigen lokalen Repository nicht auf. Der Unterschied ist kein fachlicher Datenwiderspruch.

Nicht erneut vollständig geprüft: alle unveränderten MV-Fakten, alle ursprünglichen Quellenrechtecke, vollständiges Klassensystem, sämtliche externen Rechtsakte, Geodaten oder individuelle Entscheidungen. Keine Browser-End-to-End-Prüfung. `partial`, `proposed` und `not_reviewed` bleiben erhalten.

## Weiteres Vorgehen

Patchänderungen sind innerhalb dieses Umfangs fachlich plausibel und zur Übernahme empfohlen. Offene Quellenarbeit ist separat im Auftrag `SCE_REQUEST_MV_DGL_QUELLENLUECKEN_2026-10-30.md` beschrieben. Vorrang haben Originalanlagen 1/2, deren Editionszusammenhang und die vollständige Bindungstabelle 2026. Keine Änderung kanonischer Fachdaten allein aufgrund von Suchtreffern oder früheren LLM-Berichten.
