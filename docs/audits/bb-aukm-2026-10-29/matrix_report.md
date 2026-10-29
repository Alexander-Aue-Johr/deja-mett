# Brandenburg AUKM: unabhängige Prüfung der Kombinationstabelle

## Ergebnis und Reichweite

Die amtliche Original-XLSX wurde beschafft, unverändert gelesen und in allen sieben Tabellenblättern als Tabellenlayout gerendert. Die 22 Matrixpositionen der fünf beauftragten Programme wurden vollständig gegen die anderen AUKM-Spalten, die 13 Natura-Bindungen, die beiden FP-40-Bindungen und die zehn Öko-Regelungen inventarisiert. Die gemeinsame Position für 3213A/3213B zählt dabei als eine Position. Die Prüfung bezieht sich auf die tatsächlich enthaltenen Bindungen und Fassungen; sie ist keine Prüfung aller Förderbedingungen der externen Ziele und keine behördliche Freigabe.

Der Patch ergänzt 93 Beziehungen: zehn zwischen den fünf vorhandenen Programmen, 60 zu Öko-Regelungen, 15 zu Natura-FP-3050-Bindungen und acht zum benötigten externen Öko-Grünland-Ziel 3182. Zwei Quellenkontexte beschreiben die internen Variantenmatrizen von FP 3110 und FP 3210. Weitere Programme werden nicht angelegt. Die zusätzlichen AUKM-Ziele außerhalb dieses Patchumfangs bleiben im genauen Zellinventar nachvollziehbar.

Alle neuen Beziehungen tragen eine Bindungsabgrenzung und den Bezug auf dieselbe Parzelle. Sie sind auf Programmebene bedingt. Jede Gesamtprämie bleibt unbestimmt: weder `x` noch `▲` erzeugt eine automatische Addition oder einen automatisch ausgewählten Höchstbetrag.

## Originaldatei und Fassungen

- Amtliche Ausgangsseite: https://mleuv.brandenburg.de/mleuv/de/service/foerderung/landwirtschaft/foerderung-aukm-biodiversitaet-und-bodenschutz/
- Originaldatei: https://mleuv.brandenburg.de/sixcms/media.php/9/Kombinationstabelle-AUKM-Natura-%C3%96R.xlsx
- Vorgesehener Projektpfad: `sources/xlsx/doc-supp-bb-kombinationen-2026.xlsx`
- SHA-256: `408ca4f80fe629e9c8a0bd8867e4adfe05df8cce427444a588f387a6727fbdda`
- Größe: 96.510 Bytes; Abruf: 29.10.2026.
- Technische Dateieigenschaft `modified`: 16.03.2026, 08:25:22 UTC; HTTP `Last-Modified`: 16.03.2026, 13:40:09 UTC. Diese Zeitstempel und das Abrufdatum sind keine fachlichen Fassungsdaten.

| Tabellenblatt | Tatsächlich sichtbare Datierung | Prüfung |
|---|---|---|
| Allg. Informationen - Deckblatt | Änderungsübersicht bis 11.03.2026, B35:C39 | Gesamtes Blatt einschließlich älterer Änderungsvermerke |
| Kombi AUKM_AUKM | A1: 11.03.2026 | Alle 22 relevanten Zeilen, sämtliche fachlichen Zielspalten, beide Matrixrichtungen |
| Nat2000 u Nat 2000 | A1: 01.08.2025 | Layout, Legende und externe Natura-Konstellationen zur Interpretation; keine eigenständigen Natura-Programme importiert |
| AUKM_FP 40_Natura2000 | A1: 11.03.2026 | Alle 22 relevanten Zeilen und 15 fachlichen Zielspalten |
| AUKM u FP 40_NATURA2000 m ÖR | A1: 27.03.2025 **und** B1: 11.03.2026 | Beide Kopfdatierungen erhalten; alle 22 relevanten Zeilen, zehn ÖR-Spalten und Fußnoten |
| Mögliche Kombis mit Öko FP 3180 | A1: 27.03.2025 | Layout, Legenden und wiederholte 3182-Zellen als Gegenkontrolle |
| Übersicht alles␠ | A1: 11.03.2026 | Gesamtes Layout und alle wiederholten relevanten Zellwerte; der Blattname endet tatsächlich mit einem Leerzeichen |

Die Übersicht ist kein unabhängiger Rechtsbeleg gegenüber den anderen Blättern derselben Datei. Ihr Vergleich dient dazu, interne Übertragungsabweichungen und Zuordnungsfehler zu erkennen. Kein älteres Blatt wird pauschal als Fassung vom 11.03.2026 ausgegeben.

## Layout, Legende und Gegenkontrollen

Es gibt keine ausgeblendeten Blätter, Zeilen oder Spalten, keine bedingten Formatierungen, keine Formeln und keine Kommentar- oder Zeichenobjekt-Dateiteile. Verbundene Zellen wurden vollständig inventarisiert. Hellblaue Bänder gliedern Programmgruppen, hellgraue Bänder Überschriften und Grundförderung; einzelne geänderte Titel verwenden rote Schrift. Eine zusätzliche, durch Legende erklärte Förderbedeutung dieser Farben wurde nicht gefunden. Farben wurden deshalb nicht in eigenständige Förderregeln übersetzt.

Die vollständige Legende steht insbesondere in `AUKM_FP 40_Natura2000!C82:H86`: **Leerfeld** bedeutet „nicht zulässig“, `x` „zulässig“, `x)` „zulässig mit Prämienabzug“, `▲` Einhaltung beider Verpflichtungen und Beantragung des höheren Fördersatzes. `x1)` verweist auf die fehlende NSG-Auflage zur späten Nutzung. Die relevanten negativen Felder enthalten keine Minuszeichen. Leere Diagonalen und Programmüberschriften werden nicht als Verbote zweier eigenständiger Bindungen gewertet. Auf dem ÖR-Blatt ergänzen `H86:M88` die besonderen Fußnoten.

| Gegenkontrolle | Geprüfte Zellvergleiche | Ergebnis |
|---|---:|---|
| Relevante AUKM-Zeilen gegen `Übersicht alles ` | 1.100 | Keine abweichenden Zellzeichen |
| Relevante Natura-/FP-40-Zeilen gegen Übersicht | 330 | Keine abweichenden Zellzeichen |
| Relevante ÖR-Zeilen gegen die transponierte Übersicht | 220 | Keine abweichenden Zellzeichen |
| Alle 1.100 relevanten AUKM-Zellen gegen die Gegenrichtung | 1.100 | Vollständig übereinstimmend; keine bloße Dreiecksmatrix |
| Wiederholte 3182-Zellen im älteren Öko-Spezialblatt | 18 | Übereinstimmend; ausdrücklich keine pauschale Gleichdatierung |

Das Inventar umfasst 1.650 fachliche Zellen aus den drei Hauptmatrizen: 1.527 Leerfelder, 113 `x`, sieben `▲` und drei `x1)`. Der Fußnotenfall `x2)` für 3216/ÖR 5 steht am Zeilentitel, **nicht** in der leeren Kreuzungszelle. Ein reiner Werteexport hätte ihn übersehen. Wiederholte Gegenkontrollen werden nicht als zusätzliche einzigartige Zellen gezählt.

Die Originaldatei wurde mit dem Spreadsheet-Laufzeitwerkzeug importiert und gerendert. Die OOXML-Zellen, Formatmerkmale und Dateieigenschaften wurden zusätzlich direkt gelesen. Microsoft Excel wurde nicht ausgeführt. Vorschau-PNGs und das vollständige technische Inventar liegen im Prüf-Arbeitsverzeichnis; die XLSX selbst wurde nicht verändert.

## Priorisierte fachliche Befunde

| Priorität / Kategorie | Datensatz beziehungsweise Fall | Quellenstelle und bisheriger Stand | Behandlung |
|---|---|---|---|
| Hoch / C, danach erschlossen | Fehlende Matrixquelle und Kombinationsbeziehungen | Die Originaldatei war im bereitgestellten Bestand nicht verfügbar; bisherige offene Matrixfrage war kein unabhängiger Nachweis ihrer Inhalte. | Amtliche Originaldatei samt Hash erfasst; 93 Beziehungen und zwei Quellenkontexte ergänzt. |
| Hoch / D, jetzt ergänzt | 3216 mit ÖR 5 | ÖR-Blatt `K45` ist leer, aber `A45:B45` trägt `x2)`; `H86:M86` erlaubt die Kombination nach Übergangsphase. Übersicht `AR3` und `S99:AI99` bestätigen diese Zuordnung. | Bedingte Beziehung, keine sofortige Erlaubnis und kein pauschales Verbot. Keine Dauer oder eindeutiger Beginn der Übergangsphase aus der Matrix erfunden. |
| Hoch / B | ÖR 4 mit Natura 11Z | ÖR-Blatt `J68`, Übersicht `BO92`: `x)`; Broschüre FP 3110 nennt Nichtkombinierbarkeit. Deckblatt `B10:C16` enthält einen älteren Änderungsvermerk mit 115 EUR/ha. | Quellenfrage erhalten; kein unbedingtes Verbot aus nur einer Quelle und keine aktuelle Rechenregel aus dem älteren Vermerk abgeleitet. Keine automatische AUKM-Natura-ÖR-Dreierkombination. |
| Hoch / E mit zusätzlicher Bereichsbedingung | 3123 mit Öko-Bindung 3182 | AUKM-Matrix `BC40`, `BH40`: `▲`; die Broschüre auf physischer PDF-Seite 85 schließt die Öko-Grundförderung 3182 für GL-ELP mit NC 492 aus. | Matrixzeichen bleibt erhalten. Die ergänzte Beziehung trägt diese Flächenausnahme ausdrücklich; ein unterstützender PDF-Beleg belegt nur diese Ausnahme, nicht das XLSX-Zeichen. |
| Mittel / D, jetzt ergänzt | Paarungen der fünf Programme | Sämtliche Bindungskreuzungen der zehn verschiedenen Programmpaare sind in beiden Richtungen leer. | Zehn begrenzte Ausschlussbeziehungen auf derselben Parzelle; daraus folgt kein betriebsweites Teilnahmeverbot und keine Aussage gegen unterschiedliche Flächen. |
| Mittel / D, jetzt ergänzt | Varianten bei FP 3120, FP 3110 und FP 3210 | ÖR-Blatt u. a. `G37:M40`, `G27:M35`, `H42:M48`; Natura-Blatt `D27:P35`, `N48`. | Beweidungsvarianten, Grundförderung/Zuschläge und einzelne Ackerbindungen getrennt modelliert; keine programmweite positive Verallgemeinerung. |
| Mittel / D, jetzt ergänzt | `▲` mit 3182 | AUKM-Matrix `BC38`, `BH38`, `BC40`, `BH40`, `BC46`, `BH46`; Legende `C85:H85` des Natura-Blatts. | Beide Verpflichtungen und Beantragung des höheren Satzes dokumentiert. Mangels vollständig ausgewählter Zahlungsvarianten kein `higher_only`-Rechenmodus. |
| Mittel / B | Zwei Kopfstände des ÖR-Blatts | `A1:B1` zeigt gleichzeitig 27.03.2025 und 11.03.2026. | Beide Datierungen in jedem betroffenen `source_locator.edition` erhalten; Zellzeichen zusätzlich gegen die Übersicht vom 11.03.2026 geprüft. |

## Wichtige inhaltliche Abgrenzungen

FP 3110: Die Grundbindung 3111 ist mit ÖR 1d, 5 und 7 positiv markiert; ihre ÖR-4-Zelle ist leer. Die Zusatzbindungen sind mit ÖR 4, 5 und 7 positiv, mit ÖR 1d leer. Natura 11Z ist bei 3111B positiv; bei 3112/3113/3114 gilt der Vorbehalt aus `x1)`. 3115/3116 sind mit 11Z und den vier Nutzungszeitbindungen 21Z/22Z/24Z/25Z positiv. Diese Paarungen ersetzen keine Prüfung zusätzlich erforderlicher Grundförderung oder einer vollständigen Dreierkombination.

FP 3120: 3121/3122 haben in den zehn ÖR-Spalten ausschließlich Leerfelder. 3123/3124 sind mit ÖR 1d, 3, 4, 5 und 7 positiv markiert. Die mit `▲` markierten Öko-Beziehungen betreffen 3121/3123, nicht 3122/3124; bei 3123 ist zusätzlich NC 492/GL-ELP auszunehmen.

FP 3210: 3213A/3213B teilen eine Matrixposition und erlauben ÖR 2 und 7. 3216 ist mit ÖR 4 und 7 positiv; ÖR 5 folgt ausschließlich dem Übergangsphasen-Fußnotenfall. 3211, 3214 sowie 3215/3215A/3215B haben jeweils nur ÖR 7 als unmittelbar positives ÖR-Zeichen. Bei Natura 51Z ist nur 3215B positiv; die anderen Ackerbindungen sowie 52Z/53Z bleiben davon getrennt.

FP 3150: Die Matrix verwendet Bindung 3151A und enthält nur bei ÖR 7 ein positives Zeichen. Die abweichenden Streuobst-Bindungscodes und die Baumzahlung werden dadurch weder in neue Programme umgedeutet noch automatisch mit Hektarzahlungen addiert. Die Matrix beschreibt Kombinationen auf derselben Parzelle; eine allein aus der Zahlungsdimension abgeleitete andere räumliche Bedeutung wäre unbelegt.

FP 3230: Für Bindung 3231 sind ÖR 2 und ÖR 6 positiv, die anderen ÖR-Spalten einschließlich ÖR 7 leer. Das ist keine Erweiterung der förderfähigen Nutzungscodes und löst die gesonderte NC-213-Quellenfrage nicht.

Innerhalb FP 3110 bleibt die Matrix ein Vergleich unterschiedlicher Zusatz-/Grundbindungen. Innerhalb FP 3210 sind nur 3215/3215A sowie 3215/3215B gekreuzt. 3213A und 3213B sind gegeneinander nicht separat bewertet. Die leere Zelle 3215A/3215B wird nicht in eine eigenständig vollständig geprüfte Dreierregel mit 3215 verwandelt. Die beiden neuen Quellenkontexte enthalten keine neuen maschinenlesbaren Fakten und keine Klassifikationszuweisungen.

## Vollständige Zuordnung der 93 neuen Beziehungen

Abkürzungen für die Fundstellen: **A** = `Kombi AUKM_AUKM`; **N** = `AUKM_FP 40_Natura2000`; **Ö** = `AUKM u FP 40_NATURA2000 m ÖR`. Die vollständigen JSON-Belege enthalten zusätzlich die Kopfzellen, Legenden, Dateiversion, URL und Prüfsumme. „Leer“ bedeutet ausschließlich für die bezeichneten Bindungspaare auf derselben Fläche nicht zulässig; `x2)` ist der oben beschriebene besondere Fußnotenfall. Alle Ergebnisbeträge bleiben unbestimmt.

| Nr. / Relation-ID-Suffix | FP / Quellbindungen | Ziel | Zeichen | Zellbereiche |
|---|---|---|---|---|
| 1. `d240241e21267078` | 3110: 3111, 3111A, 3111B, 3111C, 3115, 3116, 3112, 3113, 3114 | FP 3120 / 3121, 3122, 3123, 3124 | leer | A!AJ28:AM36, Z38:AH41 |
| 2. `5d1d681e2e9231e3` | 3110: 3111, 3111A, 3111B, 3111C, 3115, 3116, 3112, 3113, 3114 | FP 3210 / 3211, 3213A, 3213B, 3214, 3216, 3215, 3215A, 3215B | leer | A!AO28:AU36, Z43:AH49 |
| 3. `6218b4b35b4cc0af` | 3110: 3111, 3111A, 3111B, 3111C, 3115, 3116, 3112, 3113, 3114 | FP 3150 / 3151A | leer | A!AW28:AW36, Z51:AH51 |
| 4. `fb10bd83302b5e05` | 3110: 3111, 3111A, 3111B, 3111C, 3115, 3116, 3112, 3113, 3114 | FP 3230 / 3231 | leer | A!W28:W36, Z25:AH25 |
| 5. `2335bcaf189d1a29` | 3120: 3121, 3122, 3123, 3124 | FP 3210 / 3211, 3213A, 3213B, 3214, 3216, 3215, 3215A, 3215B | leer | A!AO38:AU41, AJ43:AM49 |
| 6. `4a1cfd4f0f6549a8` | 3120: 3121, 3122, 3123, 3124 | FP 3150 / 3151A | leer | A!AW38:AW41, AJ51:AM51 |
| 7. `e6da57196b4cd3ff` | 3120: 3121, 3122, 3123, 3124 | FP 3230 / 3231 | leer | A!W38:W41, AJ25:AM25 |
| 8. `399a297c8967907d` | 3210: 3211, 3213A, 3213B, 3214, 3216, 3215, 3215A, 3215B | FP 3150 / 3151A | leer | A!AW43:AW49, AO51:AU51 |
| 9. `48105b4826ed408e` | 3210: 3211, 3213A, 3213B, 3214, 3216, 3215, 3215A, 3215B | FP 3230 / 3231 | leer | A!W43:W49, AO25:AU25 |
| 10. `28b1aaabfa45aae4` | 3150: 3151A | FP 3230 / 3231 | leer | A!W51:W51, AW25:AW25 |
| 11. `8df499b05b157ea8` | 3110: 3111, 3111A, 3111B, 3111C, 3115, 3116, 3112, 3113, 3114 | ÖR1a | leer | Ö!D27:D35 |
| 12. `abdb41eeb3811d9f` | 3110: 3111, 3111A, 3111B, 3111C, 3115, 3116, 3112, 3113, 3114 | ÖR1b | leer | Ö!E27:E35 |
| 13. `d61155203135e5d3` | 3110: 3111, 3111A, 3111B, 3111C, 3115, 3116, 3112, 3113, 3114 | ÖR1c | leer | Ö!F27:F35 |
| 14. `91e4741b7a20f5e2` | 3110: 3111 | ÖR1d | x | Ö!G27 |
| 15. `e8f19f8e0242dd33` | 3110: 3111A, 3111B, 3111C, 3115, 3116, 3112, 3113, 3114 | ÖR1d | leer | Ö!G28:G35 |
| 16. `68722e75f5e5acbd` | 3110: 3111, 3111A, 3111B, 3111C, 3115, 3116, 3112, 3113, 3114 | ÖR2 | leer | Ö!H27:H35 |
| 17. `b4f24171c56fcaec` | 3110: 3111, 3111A, 3111B, 3111C, 3115, 3116, 3112, 3113, 3114 | ÖR3 | leer | Ö!I27:I35 |
| 18. `d13db0475b240504` | 3110: 3111 | ÖR4 | leer | Ö!J27 |
| 19. `b5ae8e116f01f322` | 3110: 3111A, 3111B, 3111C, 3115, 3116, 3112, 3113, 3114 | ÖR4 | x | Ö!J28:J35 |
| 20. `12606ca4408f61ed` | 3110: 3111, 3111A, 3111B, 3111C, 3115, 3116, 3112, 3113, 3114 | ÖR5 | x | Ö!K27:K35 |
| 21. `0b3cf5fdf4676726` | 3110: 3111, 3111A, 3111B, 3111C, 3115, 3116, 3112, 3113, 3114 | ÖR6 | leer | Ö!L27:L35 |
| 22. `5fd74707ffda44be` | 3110: 3111, 3111A, 3111B, 3111C, 3115, 3116, 3112, 3113, 3114 | ÖR7 | x | Ö!M27:M35 |
| 23. `283f92a7ae09b75e` | 3120: 3121, 3122, 3123, 3124 | ÖR1a | leer | Ö!D37:D40 |
| 24. `79de17f5287e4568` | 3120: 3121, 3122, 3123, 3124 | ÖR1b | leer | Ö!E37:E40 |
| 25. `39e837281f4aa773` | 3120: 3121, 3122, 3123, 3124 | ÖR1c | leer | Ö!F37:F40 |
| 26. `68671ed677e16e65` | 3120: 3121, 3122 | ÖR1d | leer | Ö!G37:G38 |
| 27. `28764dc06bfab2f0` | 3120: 3123, 3124 | ÖR1d | x | Ö!G39:G40 |
| 28. `f8381baf520d66bb` | 3120: 3121, 3122, 3123, 3124 | ÖR2 | leer | Ö!H37:H40 |
| 29. `7d55f185e40f342a` | 3120: 3121, 3122 | ÖR3 | leer | Ö!I37:I38 |
| 30. `846c80a9478f4166` | 3120: 3123, 3124 | ÖR3 | x | Ö!I39:I40 |
| 31. `880fd2fea0ca31c3` | 3120: 3121, 3122 | ÖR4 | leer | Ö!J37:J38 |
| 32. `af313baaa1387444` | 3120: 3123, 3124 | ÖR4 | x | Ö!J39:J40 |
| 33. `8a25bad4f8e266d4` | 3120: 3121, 3122 | ÖR5 | leer | Ö!K37:K38 |
| 34. `b5a2a7b2141bafe8` | 3120: 3123, 3124 | ÖR5 | x | Ö!K39:K40 |
| 35. `de2dadad29a7b6ac` | 3120: 3121, 3122, 3123, 3124 | ÖR6 | leer | Ö!L37:L40 |
| 36. `9e7a5d78bf2a5432` | 3120: 3121, 3122 | ÖR7 | leer | Ö!M37:M38 |
| 37. `6a2b51328bd13749` | 3120: 3123, 3124 | ÖR7 | x | Ö!M39:M40 |
| 38. `bec35717bc9801f4` | 3210: 3211, 3213A, 3213B, 3214, 3216, 3215, 3215A, 3215B | ÖR1a | leer | Ö!D42:D48 |
| 39. `34f00428313bfeba` | 3210: 3211, 3213A, 3213B, 3214, 3216, 3215, 3215A, 3215B | ÖR1b | leer | Ö!E42:E48 |
| 40. `91af979552259ce6` | 3210: 3211, 3213A, 3213B, 3214, 3216, 3215, 3215A, 3215B | ÖR1c | leer | Ö!F42:F48 |
| 41. `a5a098edff3517ec` | 3210: 3211, 3213A, 3213B, 3214, 3216, 3215, 3215A, 3215B | ÖR1d | leer | Ö!G42:G48 |
| 42. `d60433af8f1e461c` | 3210: 3211, 3214, 3216, 3215, 3215A, 3215B | ÖR2 | leer | Ö!H42, H44:H48 |
| 43. `335f1f14230eba35` | 3210: 3213A, 3213B | ÖR2 | x | Ö!H43 |
| 44. `aa0d9c38e33b4059` | 3210: 3211, 3213A, 3213B, 3214, 3216, 3215, 3215A, 3215B | ÖR3 | leer | Ö!I42:I48 |
| 45. `c310a96efaaf3b9b` | 3210: 3211, 3213A, 3213B, 3214, 3215, 3215A, 3215B | ÖR4 | leer | Ö!J42:J44, J46:J48 |
| 46. `e0b63929ae2fa5ef` | 3210: 3216 | ÖR4 | x | Ö!J45 |
| 47. `e0dae6b3622afac3` | 3210: 3211, 3213A, 3213B, 3214, 3215, 3215A, 3215B | ÖR5 | leer | Ö!K42:K44, K46:K48 |
| 48. `e7a18af755662521` | 3210: 3216 | ÖR5 | x2) | Ö!K45, A45:B45, H86:M86 |
| 49. `4edf6136d0404d44` | 3210: 3211, 3213A, 3213B, 3214, 3216, 3215, 3215A, 3215B | ÖR6 | leer | Ö!L42:L48 |
| 50. `9689e75375986a64` | 3210: 3211, 3213A, 3213B, 3214, 3216, 3215, 3215A, 3215B | ÖR7 | x | Ö!M42:M48 |
| 51. `98eb2a89d319eea2` | 3150: 3151A | ÖR1a | leer | Ö!D50 |
| 52. `4b0e3d5606802c64` | 3150: 3151A | ÖR1b | leer | Ö!E50 |
| 53. `3a2e0e2b7b5f7abb` | 3150: 3151A | ÖR1c | leer | Ö!F50 |
| 54. `b4973b233e05a6ed` | 3150: 3151A | ÖR1d | leer | Ö!G50 |
| 55. `ca89fc6f82d32104` | 3150: 3151A | ÖR2 | leer | Ö!H50 |
| 56. `05a680339c408d78` | 3150: 3151A | ÖR3 | leer | Ö!I50 |
| 57. `140c0e43d8665afb` | 3150: 3151A | ÖR4 | leer | Ö!J50 |
| 58. `05c969f4b6a232b2` | 3150: 3151A | ÖR5 | leer | Ö!K50 |
| 59. `d18bff11f81b28f7` | 3150: 3151A | ÖR6 | leer | Ö!L50 |
| 60. `d9347e090d29662b` | 3150: 3151A | ÖR7 | x | Ö!M50 |
| 61. `c009073f66055578` | 3230: 3231 | ÖR1a | leer | Ö!D24 |
| 62. `7d8f310b2c51c681` | 3230: 3231 | ÖR1b | leer | Ö!E24 |
| 63. `a468a1d63b05a524` | 3230: 3231 | ÖR1c | leer | Ö!F24 |
| 64. `510480ed53356664` | 3230: 3231 | ÖR1d | leer | Ö!G24 |
| 65. `16bc307df8afbdfd` | 3230: 3231 | ÖR2 | x | Ö!H24 |
| 66. `28dfa8aba79b43cb` | 3230: 3231 | ÖR3 | leer | Ö!I24 |
| 67. `6d83e1a0373ad772` | 3230: 3231 | ÖR4 | leer | Ö!J24 |
| 68. `8cd6751e792da032` | 3230: 3231 | ÖR5 | leer | Ö!K24 |
| 69. `f380feba1a34f1b8` | 3230: 3231 | ÖR6 | x | Ö!L24 |
| 70. `f5a5fc349741ecdd` | 3230: 3231 | ÖR7 | leer | Ö!M24 |
| 71. `3807d2dd53eb3887` | 3110: 3111, 3111A, 3111C | 11Z | leer | N!D27:D28, D30 |
| 72. `5e7083061e952e81` | 3110: 3111B, 3115, 3116 | 11Z | x | N!D29, D31:D32 |
| 73. `f71aa15d526da05c` | 3110: 3112, 3113, 3114 | 11Z | x1) | N!D33:D35 |
| 74. `1ca6fe9cf88e2e8a` | 3110: 3111, 3111A, 3111B, 3111C, 3115, 3116, 3112, 3113, 3114 | 12Z, 13Z, 14Z, 30Z, 32Z, 51Z, 52Z, 53Z | leer | N!E27:E35, F27:F35, G27:G35, L27:L35, M27:M35, N27:N35, O27:O35, P27:P35 |
| 75. `8fd589e5cc0b777e` | 3110: 3111, 3111A, 3111B, 3111C, 3112, 3113, 3114 | 21Z, 22Z, 24Z, 25Z | leer | N!H27:H30, H33:H35, I27:I30, I33:I35, J27:J30, J33:J35, K27:K30, K33:K35 |
| 76. `8a04d0cd3577318c` | 3110: 3115, 3116 | 21Z | x | N!H31:H32 |
| 77. `16080e71bb7c66e7` | 3110: 3115, 3116 | 22Z | x | N!I31:I32 |
| 78. `75ae782214561cf3` | 3110: 3115, 3116 | 24Z | x | N!J31:J32 |
| 79. `92d989a104678414` | 3110: 3115, 3116 | 25Z | x | N!K31:K32 |
| 80. `66136c29cad0a49c` | 3120: 3121, 3122, 3123, 3124 | 11Z, 12Z, 13Z, 14Z, 21Z, 22Z, 24Z, 25Z, 30Z, 32Z, 51Z, 52Z, 53Z | leer | N!D37:D40, E37:E40, F37:F40, G37:G40, H37:H40, I37:I40, J37:J40, K37:K40, L37:L40, M37:M40, N37:N40, O37:O40, P37:P40 |
| 81. `aba991d100d36724` | 3210: 3211, 3213A, 3213B, 3214, 3216, 3215, 3215A, 3215B | 11Z, 12Z, 13Z, 14Z, 21Z, 22Z, 24Z, 25Z, 30Z, 32Z, 52Z, 53Z | leer | N!D42:D48, E42:E48, F42:F48, G42:G48, H42:H48, I42:I48, J42:J48, K42:K48, L42:L48, M42:M48, O42:O48, P42:P48 |
| 82. `2daae3209d517631` | 3210: 3211, 3213A, 3213B, 3214, 3216, 3215, 3215A | 51Z | leer | N!N42:N47 |
| 83. `cfc434573995154e` | 3210: 3215B | 51Z | x | N!N48 |
| 84. `e6c745a2eb7bc9c6` | 3150: 3151A | 11Z, 12Z, 13Z, 14Z, 21Z, 22Z, 24Z, 25Z, 30Z, 32Z, 51Z, 52Z, 53Z | leer | N!D50, E50, F50, G50, H50, I50, J50, K50, L50, M50, N50, O50, P50 |
| 85. `3956857fa89471f5` | 3230: 3231 | 11Z, 12Z, 13Z, 14Z, 21Z, 22Z, 24Z, 25Z, 30Z, 32Z, 51Z, 52Z, 53Z | leer | N!D24, E24, F24, G24, H24, I24, J24, K24, L24, M24, N24, O24, P24 |
| 86. `118cd4bd8f5b22c9` | 3110: 3111, 3111A, 3111C | 3182 | leer | A!BC28:BC29, BC31, BH28:BH29, BH31 |
| 87. `c04b79b11e1854d9` | 3110: 3111B, 3115, 3116, 3112, 3113, 3114 | 3182 | x | A!BC30, BC32:BC36, BH30, BH32:BH36 |
| 88. `40ad6a1316e4e3ca` | 3120: 3121, 3123 | 3182 | ▲ | A!BC38, BC40, BH38, BH40 |
| 89. `40b018f4b53dbdb8` | 3120: 3122, 3124 | 3182 | leer | A!BC39, BC41, BH39, BH41 |
| 90. `9fbcd70087f736c7` | 3210: 3211, 3213A, 3213B, 3214, 3215, 3215A, 3215B | 3182 | leer | A!BC43:BC45, BC47:BC49, BH43:BH45, BH47:BH49 |
| 91. `56d40b88230bc891` | 3210: 3216 | 3182 | ▲ | A!BC46, BH46 |
| 92. `4e189276eff56478` | 3150: 3151A | 3182 | leer | A!BC51, BH51 |
| 93. `0c42fe68ec714164` | 3230: 3231 | 3182 | leer | A!BC25, BH25 |

## Bewusst offene beziehungsweise nicht importierte Fälle

- **Andere AUKM-Ziele:** sämtliche relevanten Zellen sind inventarisiert. Zusätzliche positive Fälle wie 3214/3181-Beibehaltung (`BG45`, `▲`) und 3215B/3181 (`BB49`, `BG49`, `x`) werden außerhalb des vereinbarten Beziehungspatches nicht in weitere vollständige Programme oder zusätzliche Beziehungsmengen ausgebaut.
- **FP 40:** beide Zielbindungen 41/42 sind in den 330 Natura-/FP-40-Zellen berücksichtigt; bei den fünf ausgewählten AUKM ergeben sich keine zusätzlichen positiven Kreuzzeichen. Es wird kein zusätzliches FP-40-Programm angelegt.
- **Mehrfachkombinationen:** Paarzeichen erlauben keine beliebige Dreier- oder Viererkombination. Der ausdrücklich formulierte externe Natura-/ÖR-6-Fall in `H87:M87` unterscheidet 51Z/ÖR 6, 51Z+52Z/ÖR 6 und 51Z+53Z/ÖR 6 mit angegebenem Abzug. Er wird nicht automatisch um AUKM-Zuschläge erweitert. Der komplette Zahlungsanspruch für solche externen Kombinationen ist nicht geprüft.
- **3216:** Dauer der Übergangsphase, konkreter Nutzungsstatus und Kennartennachweis für die einzelne Fläche bleiben außerhalb der Matrixaussage. Die Quellenfragen der Richtlinie/Broschüre zu Beginn, Ansaat und Kulisse werden im Hauptbericht gesondert behandelt.
- **Quellenmodell und Anzeige:** PDF-Annotationen erfordern physische Seiten und Rechtecke. Für XLSX wird deshalb kein Dokument mit erfundener Seitenzahl angelegt. `source_locator` enthält echte Blatt-/Zellangaben; der bestehende PDF-Viewer kann diese Fundstellen nicht als PDF-Markierung anzeigen. Die interne Zuordnungsanforderung darf PDF-Quellen nur für die Zugehörigkeit der Bindungen zum vorhandenen Programm referenzieren. Eine einzelne zusätzliche PDF-Ausnahme zu NC 492 ist ausdrücklich als solche abzugrenzen.
- **Zahlungen:** keine Prämienaddition, kein numerischer Höchstsatz und kein pauschaler Abzug wurden berechnet. Nur Matrixbeziehungen und explizite Bedingungen sind ergänzt.

## Prüfstatus und tatsächlich ausgeführte Verifikation

| Programm | Matrixpositionen | Paarbeziehungen zu ausgewählten Programmen, ÖR, Natura | Interne Variantenmatrix | Vollständige Förderbedingungen externer Ziele |
|---|---:|---|---|---|
| FP 3110 | 9 | Geprüft | Geprüft als Quellenkontext; Mehrfachkombinationen nur soweit explizit vorhanden | Offen |
| FP 3120 | 4 | Geprüft; Zusatzbedingung NC 492 aus Broschüre ausdrücklich ergänzt | Verschiedene Varianten gegeneinander geprüft, keine zusätzlichen positiven internen Paare | Offen |
| FP 3210 | 7 | Geprüft einschließlich 3216-Fußnote | Geprüft als Quellenkontext; 3213A/B nicht getrennt in Quelle vorhanden | Offen |
| FP 3150 | 1 | Geprüft für die tatsächlich dargestellte Bindung 3151A | Keine zwei eigenen Bindungen in Matrix vorhanden | Offen |
| FP 3230 | 1 | Geprüft für Bindung 3231 | Keine zwei eigenen Bindungen in Matrix vorhanden | Offen |

Die Matrixprüfung ist für diese dargestellten Positionen vollständig. Sie bedeutet keine vollständige Einzelprüfung aller übrigen Anforderungen, Klassifikationen und PDF-Anker der fünf Programme; deren tatsächlich geleisteter Umfang ist im Hauptbericht zu benennen.

Nach der Integration wurden am 29.10.2026 folgende Prüfungen tatsächlich erfolgreich ausgeführt:

- `python -m unittest discover -s tests -p test_bb_aukm_matrix_2026.py -v`: **12 von 12 Fällen erfolgreich**, einschließlich NC-492-Ausnahme, ÖR-Varianten, Natura-Fußnote, Matrixbelegen und Quellenkontexten.
- `node tests/bb-aukm-matrix-2026.test.mjs`: **4 von 4 Fällen erfolgreich**. Die Fälle rufen die tatsächlichen Funktionen `pairState` und `calculateCombination` auf: `x` und `▲` liefern keinen Betrag, bedingte Leerfeld-Ausschlüsse werden nicht als betriebsweite Sperre ausgegeben, und 3216/ÖR 5 bleibt bedingt.
- Direkter OOXML-/Zellvergleich: alle **2.768** wiederholenden Zellvergleiche ohne unterschiedliche Zeichen; genaue Aufteilung in `matrix_cross_checks.json`. Die Originaldateiprüfsumme und die vollständig aufgeschlüsselten 1.650 fachlichen Zellen stehen in `matrix_audit.json`.

Weitere relevante Tests und die Gesamtkatalogprüfung werden im Prüfprotokoll des Hauptpatches aufgeführt. Die fachliche Quellenprüfung wird nicht durch die technischen Tests ersetzt.
