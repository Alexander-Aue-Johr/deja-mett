# Unabhängige Quellenabnahme – Thüringen KULAP 2022, Erstveröffentlichung 2023

**Prüftag:** 23.10.2026
**Status:** **Bedingte Abnahme des gezielt korrigierten Projektstandes; keine bestätigte fachliche Vollständigkeit.**
**Maßgeblicher Nachweis:** `sources/pdf/doc-th-kulap-2022-erstfassung-2023.pdf`; 56 physische PDF-Seiten; SHA-256 `382afb0b241122f5304adc61b61e5ca03017e4843c35488b97f52dab3fbefaf8`. Richtlinie vom **21.12.2022**, Erstveröffentlichung in ThürStAnz **6/2023**. **Änderung vom 14.05.2024 nicht enthalten.** Kein Urteil über Förderfähigkeit im Jahr 2026.

## 1. Untersuchungsbasis und methodische Grenzen

Untersucht wurde der mit `request.json` (`request_id: 989ec633a5ca4ec19bacdf678a7d3d8f`) tatsächlich bereitgestellte SCE-Export. `SELECTION.jsonl` weist 1.269 mit Dateiinhalt exportierte Dateien und 353 inhaltslose/ausgewählte Auslassungen aus; die fehlenden Dateien sind **kein** Löschauftrag. `SCE_README.md`, `GIT_CONTEXT.md`, `docs/DATENMODELL.md`, die Klassifikationsanweisungen, der Quelltext der Validatoren, das Datenmodell und die maßgebliche PDF wurden eingesehen. Nicht exportierte Dateien, Original-PDF, Git-Historie und generierte `web/pdf/`-Darstellungen wurden nicht verändert.

**Unabhängige Ausgangsinventur:** Zunächst wurden Seiten 10–11/Anlage 1 und der Förderkatalog Seiten 12–23 quellenorientiert erfasst. Die erste Prüfeinheit besteht aus **20 Maßnahmendatensätzen** für die Familien B, RA, ST, SG, R, U, E1, E2, M, W, H, BE, G, K, ÖL1, ÖL2, F1, F2, F3, S. Varianten (u. a. RA11–RA32, F11/F12, M/W/H-Stufen, G1/G2, K1/K2, ÖL-Flächentypen) wurden als Unterfälle gezählt, nicht willkürlich als zusätzliche Maßnahmen. Alle 20 Familien besitzen im Export entsprechende eigene Maßnahmendatensätze. Die Richtlinienfassung, der Förder-/Zahlungsjahrbezug, Verpflichtungskohorten und Veröffentlichungsdatum werden als unterschiedliche Ebenen behandelt.

**Gegenprüfung:** Text aus sämtlichen 56 Seiten wurde seitengetrennt aus dem originalen PDF-Textlayer gelesen. Für die Verfahrensabschnitte erfolgte ein Abgleich mit Maßnahmendateien, Anforderungen, strukturierten Fakten/AST-Regeln, Quellankern, Anwendbarkeit und Klassifikationsbehauptungen. Die visuelle Tabelleneinsicht war auf besonders folgenreiche Matrix- und Anlagenausschnitte konzentriert. Insbesondere ist **keine lückenlose zellenweise Neutranskription** der beiden Kombinationsmatrizen und aller Pflanzen-/Nutzcode-/Kulturartentabellen erfolgt. Deshalb ist dies keine vorbehaltlose Vollabnahme. Vorhandene Tests und `reviewed_...`-Labels wurden nicht als Quellenbeweis verwendet.

## 2. Belegte fachliche Befunde und Korrekturen

### F1 – Eigenständige Mindestnutzung im Ökolandbau nicht konkretisiert

- **Bisher betroffen:** `req-th-p01-öl1-gesamtbetrieb-2023`, `req-th-p01-öl2-gesamtbetrieb-2023`; Maßnahmen `th-2023-kulap-oel1-2023` und `th-2023-kulap-oel2-2023`.
- **Quelle:** physische PDF-**S. 45**, Anlage 9, „Zuwendungsvoraussetzung – Gewährleistung einer Mindestnutzung auf den Förderflächen“: „**Mindestnutzung als eigenes Förderkriterium**“, „**Ernte durchgeführt werden**“, „**mindestens ein Aufwuchs genutzt werden**“. Ausgenommen sind Flächen mit einem spezifischen primären Ziel gemäß Art. 6 Buchst. a/d VO (EU) 2018/848; bei Futternutzung ist die Verwendung nachzuweisen.
- **Abweichung:** Die bereits referenzierte allgemeine „Mindestnutzung“ enthielt keine prüfbar angeschlossene Konkretisierung aus Anlage 9. Ein Öko-Zertifikat war so leicht fälschlich als allein hinreichender Bewirtschaftungsnachweis interpretierbar; umgekehrt konnte eine unqualifizierte Erntepflicht die ausdrücklich normierte Ausnahme übersehen.
- **Änderung:** Neue gemeinsam anzuwendende Anforderung `req-th-audit-oel-mindestnutzung-anlage9-2023` mit Originalwortlaut, PDF-Anker, eigenen Fakten zu Mindestnutzung, Nutzung/Nachweis, Ernte sowie dem **`unless`-Regelbaum für die Ernteausnahme** und der bedingten Mindestnutzung eines Aufwuchses bei mehreren möglichen Schnitten. Beiden ÖL-Maßnahmen zugeordnet.
- **Wirkung/Grenze:** Präzisiert Bewirtschaftungs- und Nachweispflichten ohne Ernteausnahme zu verschweigen. Keine automatische Prüfung des materiellen Tatbestands von Art. 6(a)/(d).

### F2 – Förderfähige Öko-Dauerkulturen: Mindestpflanzdichten und Ausnahmen nicht abgebildet

- **Bisher betroffen:** dieselben ÖL-Maßnahmen und allgemeinen Anforderungen wie F1.
- **Quelle:** physische PDF-**S. 45**, Anlage 9, „Zu förderfähigen Dauerkulturen“, „**Mindestbaum- bzw. Strauchzahl in Stück je Hektar**“: Walnüsse **44**, Süßkirschen **100**, Kern-/Steinobstgruppen **200**, Holunder **300**, Sauerkirschen/Haselnüsse/spezifizierte Quitten **400**, Strauchbeeren und verwandte Gehölze **1.900**. Die Basis ist die tatsächlich bepflanzte Fläche **ohne technologisch notwendiges Vorgewende**. Bei bestimmten Neuanpflanzungen ist veredeltes Pflanzgut vorgeschrieben; bei den genannten Quitten sind Sämlinge nicht förderfähig.
- **Abweichung:** Keine überprüfbar formulierten kulturabhängigen Dichtebedingungen aus Anlage 9. Eine Verwechslung mit ganzem Schlag inklusive Vorgewende oder zwischen den Gehölzgruppen kann die Förderfähigkeit ändern.
- **Änderung:** `req-th-audit-oel-dauerkulturen-anlage9-2023`, sechs voneinander sachlich unterschiedliche, **kulturartgebundene Schwellen** (jeweils `gte`, `count/ha`) mit Flächenbasis, veredeltem Pflanzgut, Quitten-Sämlingsausschluss und Quellanker. Zugeordnet nur ÖL1/ÖL2. Kein neuer variantengenerierender Maßnahmendatensatz.
- **Wirkung/Grenze:** Die kulturabhängige Mindestdichte ist auswertbar; eine automatische komplette Anbauqualifizierung einschließlich Pflegezustand, Rebsorten oder Baumschulanlagen ist nicht nachgewiesen.

### F3 – Umstellungsfristen bei Einführung des Ökolandbaus

- **Bisher betroffen:** `th-2023-kulap-oel1-2023` und `req-th-p01-öl1-zertifikat-frist-2023` (Letzteres enthält den Zertifikatsendtermin, nicht die getrennten Kultur-Umstellungszeiträume).
- **Quelle:** physische PDF-**S. 45**, Anlage 9, „**Umstellungszeiten bei der Einführung**“: „**zwei Jahre vor der Aussaat**“, „**zwei Jahre bei Grünland**“ vor Bio-Futternutzung, „**drei Jahre bei anderen mehrjährigen Kulturen**“ vor Bio-Ernte; **falls keine rückwirkende Verkürzung anerkannt** wurde.
- **Abweichung:** Ohne getrennte, zeit- und kulturgebundene Mindestfristen droht insbesondere eine unzutreffende zeitliche Förder-/Zertifikatsinterpretation.
- **Änderung:** `req-th-audit-oel1-umstellung-anlage9-2023` mit drei bedingten Jahreswerten **2/2/3**, ausdrücklich **nur an ÖL1** angebunden. ÖL2 erhält diese Einführungsvorschrift nicht pauschal.
- **Wirkung/Grenze:** Historische Mindestumstellung wird differenziert; EU-rechtliche Einzelfallverkürzung bleibt als Bedingung kenntlich, nicht automatisch als erfüllt unterstellt.

### F4 – Spezielle Gesamtbetriebs-Rückforderung bei Sanktionsstufe 5

- **Bisher betroffen:** `req-th-sanktionen-stufenanpassung-2023`, `req-th-sanktionen-abzugsstufen-2023`; Maßnahmen `th-2023-kulap-sg-2023`, `...-e2-2023`, `...-oel1-2023`, `...-oel2-2023`.
- **Quelle:** physische PDF-**S. 56**, Anlage 13: „**Stufe 5**“, „**SG, E2 sowie ÖL1 und ÖL2**“, „**Gesamtbewilligung des Betriebes**“ und „**Rückforderung der jeweils in den Vorjahren**“ gezahlten Beträge für die betreffende Maßnahme.
- **Abweichung:** Die bisherige allgemeine Stufenskala bildete die spezifische **betriebsweite Reichweite für genau vier Maßnahmen** nicht als eigenständige Bedingung mit Konsequenzen ab. Daraus folgt eine relevante Unterbewertung der Rückforderung bzw. eine mögliche Fehlübertragung auf ungenannte Maßnahmen.
- **Änderung:** `req-th-audit-sanktion-stufe5-gesamtbewilligung-2023` ausschließlich den vier genannten Maßnahmen zugeordnet. Eine `if`-Regel verbindet Stufe 5 mit Ende dieser Maßnahme im Betrieb und Rückforderung der Zahlungen aus Vorjahren derselben Maßnahme. Quelle und Auszahlungsbezug erhalten.
- **Wirkung/Grenze:** Historische Sanktionslogik enger modelliert. Keine Aussage über tatsächliche Einzelfallentscheidung oder heute geltendes Sanktionsrecht.

### F5 – Umrechnung GVE für die Hüteschafhaltung fehlt als messbare Bedingung

- **Bisher betroffen:** `req-th-p02-h-08-2023` mit dem Mindesttierbestand **0,5 GVE/ha** und `th-2023-kulap-h-2023`.
- **Quelle:** physische PDF-**S. 31**, Anlage 6: „**für die Maßnahme H**“ und „**Schafe und Ziegen der Altersklasse über zehn Monate – 0,15 GVE**“.
- **Abweichung:** Ohne den quelleneigenen Umrechnungsfaktor bleibt die tierzahlbezogene Erfüllung des GVE-Mindestbesatzes nicht berechenbar. Eine Übertragung des abweichenden K1-GVE/RGV-Schemas wäre sachlich unzulässig.
- **Änderung:** `req-th-audit-h-gve-schaf-ziege-anlage6-2023` nur bei H, verankerte Einheit `gv/head`, Wert **0,15**, Tierart und Altersklasse als Anwendbarkeitsbedingung.
- **Wirkung/Grenze:** H-Besatz rechnerisch interpretierbar, nicht automatisch auf K1 übertragen.

### F6 – UNB-Vorabstimmung zu weit auf K1/K2 zusammengefasst

- **Bisher betroffen:** `req-th-unb-abstimmung-2023`, `th-2023-kulap-k-2023`, bisherige `requirement_applicability` mit unbedingtem Link auf die gesamte Familie K.
- **Quelle:** physische PDF-**S. 6**, Nr. **7.3.2**, nennt „**G, K2, F1, F2, F3 und S**“; physische PDF-**S. 20**, Anlage 2/K, verlangt für **K1** dagegen eine UNB-Förderunschädlichkeitsbestätigung **nur bei ganz/teilweise in Biotopgrünlandkulisse liegender Fläche**; **K2** hat seine eigenen UNB-Kulissenkriterien.
- **Abweichung:** Die allgemeine bedingungslose Familienzuordnung kann K1 fälschlich dieselbe **generelle Vorababstimmung** wie K2 auferlegen. K1-Kulissen-Sonderfall und K2-Vorabstimmung dürfen nicht gleichgesetzt werden.
- **Änderung:** Der gemeinsame Familienlink von `req-th-unb-abstimmung-2023` zu K wurde entfernt und durch `req-th-audit-k2-unb-abstimmung-variantenbindung-2023` ersetzt. Der neue Fakt trägt eine ausdrückliche **K2-Bedingung/K1-Ausnahme**; die K1-spezifischen Kulissenauflagen `req-th-p02-k-04-2023` bleiben unverändert. Andere Maßnahmen behalten die bereits dokumentierte gemeinsame UNB-Regel.
- **Wirkung/Grenze:** Vermeidet die generelle Überdehnung auf K1. Das Datenmodell besitzt weiterhin keinen universellen Varianten-Regelinterpreter; UI/Verbraucher müssen die K2-Bedingung beachten.

### F7 – Vorhandene interne Kombinationsziele noch als externe Ziele modelliert

- **Bisher betroffen:** 56 `rel-th-kulap-{b,st,r,u}-{sg,ra,f1,f2,f3,e1,e2,m,w,h,be,g,k,s}-2023`-Beziehungen (konkrete Teilmenge im Patch); Beispiel `rel-th-kulap-r-sg-2023` mit `to:null`, obwohl `th-2023-kulap-sg-2023` im selben Export existiert.
- **Quelle:** physische PDF-**S. 24–25**, Anlage 3 mit Matrix und Legende, u. a. „**Kombination auf der Fläche zulässig, Zahlung nur der höheren Zuwendung**“; Ausschlussfelder und die Fußnoten **#1–#3** dürfen nicht als einfache Additivität interpretiert werden. Datenmodell `docs/DATENMODELL.md` erlaubt ausdrücklich nachträgliche Auflösung externer Ziele zu vorhandenen Maßnahmen-IDs.
- **Abweichung:** Nicht mehr aktuelle externe Verweise unterbrechen die Maßnahmennavigation und verhindern interne Paarabfragen, selbst wenn beide Endpunkte vorhanden sind.
- **Änderung:** 56 **exakt familiengleich** zuordenbare Ziele auf kanonische `to`-IDs gesetzt; `type`, `source_refs`, `scope` und bekannte `combination.mode` (etwa `higher_only`) beibehalten. **Nicht** auf Elternmaßnahme reduziert wurden `ÖL1AL/GL/FH/DK`, `ÖL2AL/GL/FH/DK`, ÖR-Codes und das externe Erschwernisausgleichsprogramm: deren Varianten-/Fremdprogrammbezug wäre sonst verloren gegangen.
- **Wirkung/Grenze:** Sichere Navigation innerhalb bereits dokumentierter Matrixaussagen. **Keine** Behauptung einer vollständig rekonstruierten 20×20-Kombinationsmatrix und keine neue additive Zahlungsfreigabe.

## 3. Kontrollierter Umfang nach Quellenabschnitten

| Physische PDF-Seiten | Quellenabschnitt | Tatsächlich überprüft | Offen/geprüfte Grenze |
|---|---|---|---|
| 1–3 | Rechtsgrundlagen, Zweck, Begriffe | Fassung, historische Referenz, breite gemeinsame Anforderung und Quellenanker gegen Erfassung abgeglichen | Nicht jede Rechtsgrundlagenpassage als atomare Regel formalisiert |
| 4–9 | Zuwendung, Laufzeit, Flächenkonstanz, UNB, Bewilligung, Rückzahlung, Sanktionen | Umfassender Text-/Anwendbarkeitsabgleich; K2-Vorababstimmung auf S. 6 korrigiert; gemeinsame Anforderungen stichprobenartig gegen 20 Maßnahmen geprüft | Einzelfallklauseln/EU-Verweiswirkungen nicht abschließend juristisch bewertet |
| 10–11 | **Anlage 1: vollständiges Maßnahmeninventar** | B, RA, ST, SG, R, U, E1/E2, M/W/H/BE/G/K, ÖL1/ÖL2, F1/F2/F3, S sowie Varianten gegengezählt: **20 Familien-Datensätze vorhanden** | Keine Aussage, dass alle Einzelbedingungen vollständig sind |
| 12 | B und RA | Varianten, Blühflächen-/Randbedingungen, ausgewählte strukturierte Fakten und Prämien gegengehalten | Nicht jede Saat-/Mischungsvariante als eigenständige Taxonomiezeile geprüft |
| 13 | ST und SG | Alternativpflege, Schlagteilung, Antragsbedingungen, Prämien-/Regelzuordnung gegengehalten | Feinheiten jeder Sondergenehmigung offen |
| 14 | R und U | Rotmilanfristen, Dauerumwandlung, Ausschluss-/Kombinationsauslegung stichprobenweise geprüft | Externe Vorgaben/Erweiterungen nicht neu angewandt |
| 15 | E1/E2 | Einzelfläche/Gesamtbetrieb, Erosionsschutz, Prämien, Verweis auf Kulturartentabellen geprüft | Jede Kulturgruppen-Zelle der Anlage 11 nicht separat neu formalisiert |
| 16 | M | Hangstufen, Mahdzeitfenster, Schonflächen/Managementoptionen und Zahlungsvarianten geprüft | Spalten-/Tabellenkreuzprüfung nicht für jeden Antragspfad automatisiert |
| 17 | W | Weidestufen, Tierartenalternativen, Management-/Zeitregeln und Zahlungen geprüft | UNB-Einzelfallvorbehalte verbleiben manuell |
| 18–19 | H, BE, G | H-GVE/ha und Stufen; BE-Bindung an M/W/H; G-Grund- und Managementstufe geprüft | BE-Kombinationszahlung nicht generell ohne Grundbewilligung errechnen |
| 20–21 | K, ÖL1/ÖL2 | K1/K2, Kennartenzahl und UNB-Kulissenlogik; ÖL-Kulturen, gestaffelte Prämien und Umstellungsbezug geprüft | Vollständige Interpretation des K1-GVE/RGV-Mehrartenschlüssels offen |
| 22–23 | F1/F2/F3, S | Feldhamster-Untervarianten, Schutzfristen und Streuobstbewirtschaftung gegen angelegte Datensätze geprüft | Keine eigenständige Vollprüfung aller F1/F3-Quellzeilen-Textzuordnungen |
| 24–25 | **Anlage 3: KULAP/ÖL-Kombinationsmatrix** | Matrixbild und Legende, #/#1/#2/#3, BE/S/ÖL/Grundmaßnahmen und bestehende Paarbeziehungen gegen Daten geprüft; 56 Links repariert | **Keine vollständige maschinenlesbare zellenweise Zweitrekonstruktion**, daher mögliche zusätzliche fehlende Paare |
| 26–27 | **Anlage 3: ÖR-Kombinationen** | Begrifflichkeit und Sonderfälle gegen vorhandene ÖR-Relationen gesichtet | Keine vollständige Neuberechnung aller ÖR-Zahlungskombinationen |
| 28–29 | **Anlage 4: Änderungen/Leistungsstufen** | Existenz, Variantenlogik und Quellenbezug geprüft | Einzelkonsistenz sämtlicher Änderungsfelder nicht unabhängig komplett geprüft |
| 30 | **Anlage 5: Korrespondenzen** | Historische Verknüpfungen und Relevanz geprüft | Keine künstlichen Nachfolge-Relationen erzeugt |
| 31 | **Anlage 6: GVE-/RGV-Schlüssel** | H-Umrechnung **0,15** gegen Bestand korrigiert; K1-Koeffizienten als eigenständiger Block identifiziert | Vollständige K1-Mehrartentabelle noch nicht als numerischer Referenzdatensatz formalisiert |
| 32–41 | **Anlage 7: Saatgutmischungen/Artentabellen** | Tabellenumfang, B/U/F2-Verweise und bereits extrahierte Mischungsanforderungen erfasst | Keine zweite zellenweise Verifizierung aller Pflanzenlisten; bestehender 25/26-Widerspruch in B bleibt offen |
| 42 | **Anlage 8: Kennartenliste K1/K2** | Existenz zweier Artenlisten, Bezug der jährlich 6/8 nachzuweisenden Arten überprüft | Vollständige Listenprüfung pro Pflanzenname nicht ausgeführt |
| 43–45 | **Anlage 9: Begriffserklärungen, Mindestnutzung, Dauerkulturen** | GVE/RGV-Definitionen, ÖL-Umstellung, Mindestnutzung, Ernteausnahme, Futternutzung, sechs Gehölzdichten und Quittensämlinge S. 45 quellenkonkret korrigiert | Übrige Definitionen nicht vollatomar codiert; Pflegequalität bleibt teilweise textgebunden |
| 46–47 | **Anlage 10: SG-Kulturliste** | Existenz, Schlagteilungsbezug und Katalogzuordnung geprüft | Kein umfassender Neuvergleich jeder Kulturartencode-Zuordnung |
| 48–52 | **Anlage 11: E-Kulturgruppen** | Bezug auf E1/E2 und Gruppen-/Terminauslegung als Anlagenteil geprüft | Tabellenzeilen und bedingte Erosionsgruppen nicht vollständig erneut transkribiert |
| 53–54 | **Anlage 12: Bewirtschaftungsdokumentation** | Acker-/Grünlandfelder und bereits zugeordnete Nachweisforderungen gesichtet | Nicht jede Dokumentationsart in eigene Faktrolle zerlegt |
| 55–56 | **Anlage 13: Sanktionskatalog** | Allgemeine Stufen, Wiederholungs- und Rückforderungsregeln; Sonderregel **S. 56 für SG/E2/ÖL1/ÖL2** korrigiert | Nicht jede Schwere-/Dauerbewertung einzelner Sanktionskatalogfälle reproduziert |

**Lesbarkeit/Unsicherheit:** Der PDF-Textlayer der entscheidenden Korrekturstellen war direkt extrahierbar; insbesondere S. 31, 45 und 56 sind im neuen Test unabhängig lesbar. Bei großen Tabellen und zweispaltiger Extraktion kann die lineare Textreihenfolge irreführen; für vollständige Tabellenabnahmen wäre eine zusätzliche **visuelle Zelle-für-Zelle-Prüfung** notwendig. Wo das nicht geleistet wurde, wird keine Bestätigung erteilt.

## 4. Bewusst nicht übernommene Vorschläge und verbleibende Risiken

1. **Fehlende systematische Klassifikation für 16 später erfasste Familien:** `data/classification_assertions.json` enthält für die geprüfte Erstfassung nur Klassifikationsvorschläge zu B/ST/R/U, keine solche Zuordnung zu RA/SG/E1/E2/F1/F2/F3/S/ÖL1/ÖL2/M/W/H/BE/G/K. Betroffene IDs sind die entsprechenden `th-2023-kulap-<code>-2023`; einschlägige Fördergegenstände stehen auf PDF-S. **12–23**. Wirkung: Such-/Taxonomiefilter können diese Maßnahmen übersehen. **Nicht automatisch ergänzt**, weil CAPRI-, JRC- und Eurostat-Kategorien eine zusätzliche Taxonomiebewertung benötigen, die aus der Richtlinie allein nicht folgt; ein ungestütztes Massenmapping wäre ein neuer fachlicher Fehler. Vorhandene `proposed`-Bewertungen bleiben unbestätigt.
2. **K1-GVE/RGV-Tabelle:** `th-2023-kulap-k-2023`, `req-th-p02-k-17-2023`, PDF-S. **31**. Die dortigen Tierart-/Altersklassenfaktoren bestimmen **Prioritätsreihungen**, nicht eine allgemein vorgeschriebene Mindestbesatz-Fördervoraussetzung. H wurde gezielt korrigiert, K1-Tabelle **noch nicht komplett maschinenprüfbar** abgebildet; eine pauschale 0,15-Umrechnung aller K1-Tiere wäre klar falsch. Diese separate Tabellenaufnahme bleibt fachliche Nacharbeit.
3. **Noch nicht vollständig verknüpfte AUKM-/ÖL-/ÖR-Matrix:** Die 56 vorhandenen Verweise wurden auf aktuelle Maßnahmen umgestellt, aber fehlende Paarrelationen der später ergänzten Familien wurden nicht durch spekulative Vollverknüpfung ergänzt. Betroffene Objekte: `data/relations.json` und die betroffenen 20 `th-2023-kulap-...`-Datensätze; PDF-S. **24–27**. Ohne zellenweise neue Matrixerfassung darf „Beziehung nicht vorhanden“ weder als „zulässig“ noch als „ausgeschlossen“ gelten. Insbesondere #1 (F2-Sonderfall), #2 (S+BE additiv nur mit Grundförderung) und #3 (ÖL1GL/ÖL2GL anstelle einer anderen Zahlung) dürfen **nicht** auf eine pauschale Summenregel reduziert werden.
4. **Anlagen 7/8/10/11, Tabellenzellen, Artenliste und Kulturschlüssel:** B-/U-/F2-Mischungen auf PDF-S. **32–41**, K1/K2-Arten auf **S. 42**, SG-Kulturen auf **S. 46–47**, Erosionsgruppen auf **S. 48–52** wurden inventarisiert, nicht vollständig zweiteingelesen. Insbesondere ist der bereits dokumentierte B-Mischungs-Widerspruch („25“ versus 26 aufgeführte Arten; bestehendes `open-th-b-mischung-5-artenwiderspruch-2023`) nicht stillschweigend aufgelöst. **Keine** redundanten Einzelanforderungen allein wegen unterschiedlicher Tabellenzellen erzeugt.
5. **Redaktionelle/geringwertige Nacharbeit:** Einzelne historisch importierte Anforderungstitel/Fachnamen bei F1 und F3 sind nicht vollständig deckungsgleich mit ihrer Textauswahl (`req-th-p01-f1-guelle-2023`, `req-th-p01-f3-bewirtschaftungsruhe-2023`, Quellseite **22–23**); die betroffenen Handlungszeitfenster erscheinen teilweise bereits in benachbarten Anforderungen. Ohne zweite flächenscharfe Quellankerprüfung **keine** Doppel-Fakten oder Text-Splittung erzeugt. Die Endbewertung dieser Fälle bleibt offen.
6. **Anlage 5 und Rechtsnachfolge:** Korrespondenztabelle PDF-S. **30** wurde nicht zur Erfindung rechtlicher Nachfolger außerhalb der untersuchten 2023er Erstfassung genutzt.
7. **Fachliche Grenzfälle mit UNB-Entscheid:** Freigaben, Ausnahmen und Leistungsparameter aus PDF-S. **4–9**, **16–23** dürfen aus einem vorgeschlagenen strukturierten Operator nicht als bereits bewilligt gelten. Dokumentierte Bedingungen sind keine individuellen Förderzusagen.

## 5. Tests, Validatoren und Grenzen der Ausführung

- **Vorlauf, unveränderter Stand:** 40 vorhandene Thüringen-Regressionstests bestanden. Sie waren Ausgangsbehauptungen, keine Abnahmegarantie.
- **Korrigierter Stand:** `python -m unittest discover -s tests -p 'test_th_kulap_2023*.py' -v` → **48 Tests bestanden** (40 vorhanden + 8 neu). Die neuen Tests lesen Original-PDF-Seiten **6, 20, 25, 31, 45 und 56** mit PyMuPDF, prüfen PDF-SHA-256 und getrennt die neuen Datensatzbeziehungen, Schwellen, Ausnahmen und Regelbäume. Auf einem System ohne PyMuPDF werden ausdrücklich die quellenseitigen Tests übersprungen; sie dürfen dort nicht als bestanden ausgegeben werden.
- **Katalogprüfung:** `python tools/build_catalog.py --check --verify-pdfs` ausgeführt. Nach Bereinigung der neu eingeführten falschen Vokabularrollen **keine weiteren Fehler zu den bearbeiteten Anforderungen, Beziehungen oder Quellankern** gemeldet. **Gesamtprüfung nicht erfolgreich**, weil der inhaltsreduzierte SCE-Export die nicht exportierten `web/assets/animals/gobkit/manifest.json` und `web/assets/animals/quaternius/manifest.json` einschließlich referenzierter Tiermodell-Assets nicht enthielt. Validator meldet `taxonomy_models: legacy manifest ... cannot be read` und abhängige `unknown legacy asset ...`. Diese lokalen Originaldateien werden weder gelöscht noch im Patch ersetzt.
- **Nicht ausgeführt:** Original-Windows-/WPF-/PowerShell-Laufzeit, Browser-PDF-Viewer, visuelle Vollprüfung jeder Tabellenzelle sowie ein Test des Imports auf dem tatsächlich lokalen Nutzer-PC. Auch ein echter Browser-Katalog-Neubau wäre im teilweisen Export wegen fehlender nichtfachlicher Assets nicht repräsentativ.

**Prüfprinzip:** Die neuen Tests vergleichen nicht bloß neu eingetragene Konstanten mit denselben Konstanten in der JSON-Datei. Für die entscheidenden neuen Fälle wird die Original-PDF-Seite unabhängig gelesen; Datensatzreichweite, Operator und Bedingungen werden separat geprüft. Nicht vollständig geprüftes Verhalten wird nicht mit einer allgemeinen Fehlerfreiheitsbehauptung versehen.

## 6. Gesamturteil und sichere Übernahme

**Ergebnis: fachlich sinnvolle, nachweisbare Verbesserungen; bedingte Teilabnahme der korrigierten Abschnitte, keine Freigabe des Gesamtwerks als fehlerfrei.** Sechs neue, quellenverankerte Anforderungen, **21** strukturierte Fakten, **zwei** konditionale AST-Regeln, gezielte Anwendbarkeitsänderungen und **56** reparierte interne Relationsziele beheben dokumentierte Risiken. Die ÖL-Bedingungen (insbesondere Mindestnutzung/Obstbesatz) und die Sanktionsfolgen hätten andernfalls die Förderfähigkeits- bzw. Rückforderungsaussage fachlich verändern können.

Der SCE-Patch verwendet genau die `request_id` des gelieferten Exports, ändert ausschließlich ausdrücklich exportierte Dateien sowie neue Test- und Berichtdateien, löscht keine Dateien, berührt keine generierten `web/pdf/`-PDFs und führt keine Commits oder Pushes aus. **Vor Import** ist in der lokalen Umgebung die Quellversion bzw. SHA-Basis abzugleichen; **nach Import** sind die oben genannten Validatoren mitsamt lokal vorhandenen Modell-Assets und die 48+ Tests erneut auszuführen.

**Commit-Vorschlag (nicht ausgeführt):** `fix(th-kulap-2023): audit ÖL Annex 9, level-5 sanctions, K2 scope and resolve matrix targets`
