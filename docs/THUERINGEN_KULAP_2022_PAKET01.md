# Thüringen KULAP 2022 – Paket 01: Acker, Feldhamster, Streuobst, Öko

**Quelle:** `sources/pdf/doc-th-kulap-2022-erstfassung-2023.pdf`, 56 physische Seiten,
Richtlinie vom **21.12.2022**, Erstveröffentlichung **ThürStAnz Nr. 6/2023**.
Anlage 1 PDF-S. 10–11; Förderkatalog Anlage 2 ab PDF-S. 12.
**Nicht enthalten:** Änderung vom **14.05.2024**. Förderperiode, Verpflichtungsbeginn/-kohorte,
Datum der Richtlinie und Erscheinungsjahr sind verschiedene Felder; Jahre „2025 ff.“ sind
lediglich historische Tabellenwerte und keine verifizierten aktuellen Förderbeträge.

## Code-zu-Datensatz-Abgleich (Anlage 1, Seite 10–11)

| Quellcode(s) | Kanonischer Datensatz | Datensätze | Zahlung / Besonderheit |
|:--|:--|--:|:--|
| RA11 / RA21 / RA31 / RA12 / RA22 / RA32 | `th-2023-kulap-ra-2023` | 1 | sechs gebiets- und auflagenabhängige alternative Prämien |
| SG | `th-2023-kulap-sg-2023` | 1 | 28 €/ha; Druckzeile auf PDF-S. 14 lautet abweichend „S“ |
| E1 | `th-2023-kulap-e1-2023` | 1 | 54 €/ha Einzelobjekt, ≥12 % kalkulierte Minderung |
| E2 | `th-2023-kulap-e2-2023` | 1 | 43 €/ha, ≥12 % auf betrieblichem Förderobjekt |
| F / F1 / F11 / F12 | `th-2023-kulap-f1-2023` | 1 | F ist Oberfamilie, F11/F12 Prämien- und Ernteverzichtsalternativen |
| F2 | `th-2023-kulap-f2-2023` | 1 | 697 €/ha, Parzelle >1ha, 4 Kulturstreifen |
| F3 | `th-2023-kulap-f3-2023` | 1 | 906 €/ha, 40–60 % Wechselumbruch jährlich |
| S | `th-2023-kulap-s-2023` | 1 | 20 €/Baum und Jahr, nicht €/ha |
| ÖL1 / ÖL1AL / ÖL1GL / ÖL1FH / ÖL1DK | `th-2023-kulap-oel1-2023` | 1 | Kulturgruppen als Zahlungsvarianten; Zuschuss auf 15ha begrenzt |
| ÖL2 / ÖL2AL / ÖL2GL / ÖL2FH / ÖL2DK | `th-2023-kulap-oel2-2023` | 1 | Beibehaltung vor Einführung, ÖR4/6 Jahrestabellen |

**Ergebnis: 10 neue Maßnahmen und 102 neue Quellenanforderungen
mit 168 neuen präzisen PDF-Ankern.**

## Quellenstellen und kritische Entscheidungen

- PDF-S. 12–13: RA Lage innerhalb/außerhalb PflSchAnwV §4(1); RA21/22 doppelter Reihenabstand, RA31/32 Stoppelruhe bis Sep30 (Folgekultur Wintergerste Sep10). Anlage3 S.25: nur RA12/22/32 additiv mit Erschwernisausgleich Pflanzenschutz.
- PDF-S. 13–14, S. 46–47: SG Kulturgruppen Anlage10, >25ha verpflichtend, >4ha bis25ha freiwillig; 70%-Regel, 20.06.-Stichtag. Der Prämiensatz ist unter der SG-Überschrift mit *S: 28 €/ha* gedruckt; hier als 28 €/ha für SG mit offenem Druckfehler-Hinweis erfasst.
- PDF-S. 15–16, S.48–52: E1 Einzelfläche Siedlungsanschluss, E2 betriebliche Phosphatkulisse Gewässeranschluss. Acht erosionsmindernde Optionen und Sonderlogik Rechnung versus Auszahlung; Anlage11 technische Kultur-/Streifenkriterien.
- PDF-S. 22–23, 28, 32: Feldhamster F1 Stoppelmanagement mit F12 5% Ernteverzicht; F2 strenge Kulturanteile und Kombinationen; F3 halbseitige jährliche Neuansaat; Anlage7 B2a (50kg/ha nur Empfehlung); F1→F2/F3 unter Bedingungen und Ende≤2028.
- PDF-S. 23: S mindestens 10 bezuschusste Bäume, ≥30 lebende Bäume/ha Bestand, max 80 bezuschusste/ha, Stammhöhe ≥1,2m; Q1 Jahr3 mind40%, Q1 Jahr5 alles; Pflegequalifikation durch UNB.
- PDF-S. 20–21: ÖL1 Umstellungsendjahr für Zertifikatsfrist, ÖL2 jährlich; kulturspezifische Sätze und alternative ÖR4/ÖR6-Sätze 2023/2024/2025ff; Transaktionskostenzuschuss erste 15ha.
- PDF-S. 24–27: Zulässigkeit von Kombinationen ergibt sich nur aus zugehöriger Anlage-3-Matrix **und** Fußnote; # höchste Prämie statt Addition; #1 spezielle F2-Blühstreifen und RA-Zuordnung; #2 S+BE nur mit M/W/H gleicher Laufzeit; #3 ÖLGL+BE ersetzt ÖLGL-Satz; ÖR4/ÖR6 vermindern ÖL-Sätze.
- PDF-S. 3/9: Beihilferecht und KMU-Anforderung nur im Teil2 (F1–F3, S), nicht pauschal auf Teil1 anwenden.
- PDF-S. 4–6: gemeinsame §6-Flächen- und Laufzeitregeln, Antrag und Auswahl; §6.9 Ausnahme SG/E2/ÖL1/ÖL2 von Lagekonstanz; 15%-Schwelle im Detail von §6.9.

## Offen, nicht aufgelöst

- F2-spezifische Maßnahme verlangt Leistungsparameterfestlegung mit UNB (PDF-S.22), allgemeine §7.3.2 nimmt F2 dagegen von der *Festlegung* der Leistungsparameter aus. Beides erhalten, keine künstliche Auflösung.
- Aus dem gedruckten SG-Satz „S: 28 €/ha“ folgt keine zweite Maßnahme S zu 28€/ha; eigener S-Satz ist 20€/Baum auf S.23.
- Die Kombinationstabellen in Anlage3 haben viele Einzelzellen. In den neuen Anforderungen sind die verlässlich lesbaren und ausdrücklich erläuterten Ausnahmen aufgenommen; keine automatischen pauschalen Kombinierbarkeiten aus undeutlichen Tabellenzellen ergänzt.
- Sämtliche neu erfassten Anforderungen besitzen belegte Originaltextspannen, aber nicht alle Teilregeln sind in `structured.facts/rules` atomar kodiert (`partial`).
- Menschliche Fachprüfung, juristische Auslegung, Änderung 2024 und reale Verwaltungspraxis stehen aus.

## Bestandswahrung

Die vier vorhandenen `th-2023-kulap-{b,st,r,u}-2023.json` bleiben byteweise erhalten.
Keine neuen Grünlandverfahren M, W, H, BE, G, K; das ist Paket02.
Vorhandene gemeinsame Anforderungen werden über bestehende Scope-Gruppen erweitert, sachlich spezielle Teil-2-Bestimmungen nur F1/F2/F3/S zugeordnet.
Referenzen zu BE/M/W/H sind **nur** bedingte Kombinationshinweise, keine Bearbeitung dieser Maßnahmen.
