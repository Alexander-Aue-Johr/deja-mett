# Saarland SEPL V4 – offene Fragen und ungeprüfte Abhängigkeiten

Prüfstand **28.10.2026**, ausschließlich `sources/pdf/doc-sl-sepl-2023-2027-v4.pdf`, Version **4.0**, Änderungsstand **24.06.2026**. Seitenangaben sind physische PDF-Seiten. Der Wortlaut der genannten Stellen ist geprüft. Eine offene Frage bezeichnet eine nicht belegte Auflösung, Anwendbarkeit oder externe Detailregel; sie ist keine Aufforderung, eine andere Fassung stillschweigend einzumischen.

Der [Quellenabgleich](SAARLAND_SEPL_V4_QUELLENABGLEICH.json) enthält die vollständigen Requirement-, Fact-, Rule-, Payment-, Relation- und Annotation-IDs. Das [Prüfinventar](SAARLAND_SEPL_V4_PRUEFINVENTAR.md) dokumentiert zusätzlich begründete Nichtzuordnungen. Alle menschlichen Reviewstände bleiben `not_reviewed`.

## Quellenkonflikte und Eintritt der Anwendbarkeit

| Frage / Prüfstatus | Originalbefund | Behandlung im Datenstand | Zur Auflösung benötigter Beleg |
|---|---|---|---|
| `issue-sl-v4-akul-offenbreite` – **unklar** | 421: allgemeine optionale Streifenbreite mindestens 5 m, S.108; spezielle Offenbereichsbreite mindestens 3 m, S.110. | Beide Aussagen in `req-sl-v4-akul-optionale-vegetation` und `req-sl-v4-akul-vegetationstypen-details` erhalten. Kein vereinheitlichter Mindestwert. | Verbindliche Auslegung, welche Breite für den Offenbereich gilt und ob die Spezialregel den allgemeinen Wert ersetzt. |
| `issue-sl-v4-akul-saatstaerke` – **unklar** | Sonnenblumen-Lichtacker mit 10–12 kg/ha, S.108; halbe Saatstärke ab dem zweiten Jahr, S.110. | Absolute Angabe und relative Regel erhalten; keine abgeleiteten 5–6 kg/ha. Betroffen: `req-sl-v4-akul-pflichtbestandteile`, `req-sl-v4-akul-vegetationstypen-details`. | Bezugswert der halben Saatstärke und Verhältnis zur konkreten kg/ha-Angabe. |
| `issue-sl-v4-akul-oekoverweis` – **unklar** | S.106 verweist auf den nicht vorhandenen Abschnitt 4.2.1.6.2.5. Die sachlich passende Saatgutklausel steht in 4.2.1.6.1.5, S.110–111. | Fehlerhafter Verweis bleibt im Quelltext; tatsächlich vorhandene Saatgutregel wird eigenständig belegt. Keine stillschweigende Quellenkorrektur. | Bestätigung des beabsichtigten Verweisziels und der daran geknüpften Öko-Kombination. |
| `issue-sl-v4-mblueh-oekoverweis` – **unklar** | S.114 nennt 4.2.2.6.2.11; tatsächlich vorhanden ist die Saatgutregel 4.2.2.6.1.10, S.117. | `req-sl-v4-mblueh-kombinationsabgrenzung` und `req-sl-v4-mblueh-oekosaat-ausnahme` behalten getrennte Originalbelege. | Bestätigung des beabsichtigten Verweisziels. |
| `issue-sl-v4-mblueh-oer2` – **unklar** | Fachtext 4.2.2.2.3, S.113: ÖR2 nicht kombinierbar. Matrix 4.1.1.5.2, S.78: X. | Beide Aussagen samt Quellen, Konfliktbezug und Bedingungen dokumentiert. Keine unbedingte Kombination oder Gesamtzahlung abgeleitet. | Verbindliche Auflösung unter Beachtung des Vorrangs der GAP-SP-Kombinationstabellen auf S.78. |
| `open-sl-v4-n2k-oer4-vorbehalt` – **unklar** | S.150/152 nennt 125 EUR/ha/Jahr mit ÖR4 erst ab entsprechender Änderung des GAP-SP. Datum bzw. eingetretene Wirksamkeit fehlt. | `pay-sl-v4-n2k-oer4` bleibt ausdrücklich bedingt; keine gegenwärtige Verfügbarkeit behauptet. | Passende GAP-SP-Änderung mit Wirksamkeitsdatum und geltender Kombinationsregel. |
| `open-sl-v4-rlp-zustimmung` – **unklar** | 423 erlaubt RLP-Ackerflächen bei Betriebssitz Saarland, S.121; 4.1.1.12, S.80–81 verlangt die Zustimmung des regionalen ELER-Begleitausschusses. | Vorbehalt nur bei `sl-2023-legu-2026` / `req-sl-v4-common-betriebssitzprinzip`. Keine RLP-Ausdehnung bei 421, 422 oder 427 und kein eigener RP-Datensatz. | Tatsächlich erteilte Zustimmung und ihre zeitliche bzw. sachliche Reichweite. |

## Externe Volltexte, Anlagen und individuelle Unterlagen

| Frage / Prüfstatus | Geprüfter Verweis | Ungeprüfter Teil und Auswirkung |
|---|---|---|
| `open-sl-v4-legu-externe-bedingungen` – **ungeprüft** | 423: GAK-/ÖR2-Vorgaben und ministerielle Liste, S.120–123. | Vollständige zeitlich passende GAK-/ÖR2-Regeln sowie zugelassene großkörnige Arten fehlen. ÖR2-Bedingungen gelten nach SEPL auch ohne gleichzeitige ÖR2-Teilnahme. Keine Arten oder zusätzlichen Einzelpflichten erfunden. |
| `open-sl-v4-n2k-individuelle-kulisse` – **ungeprüft** | 427: Gebietskulisse, Verordnungen, Managementpläne, Arrondierung und Pufferformel, S.148–151/153. | Konkrete Gebietsvorgaben, LRT-/Habitatdaten und Flächengeometrien fehlen. Die Beispiele zu Düngung, Pflanzenschutz, Mahd oder Beweidung werden nicht zu universellen Verboten. Die Formel A/U × 3,33 ist geprüft; keine konkrete Pufferfläche berechnet. |
| `open-sl-v4-fehlende-anlagen` – **ungeprüft** | 8.1 auf S.250 und 8.2 auf S.251 kündigen Kontrollbestätigung, Evaluatorerklärung und Prämienherleitungen an. | Diese Anlagen sind nicht Bestandteil der bereitgestellten 255 Seiten. S.252–254 enthalten Übergangsvorkehrungen, S.255 die Kontaktseite. Die Fachkapitelprämien sind geprüft; die unabhängigen Kalkulationen und Bestätigungen selbst sind es nicht. |
| `open-sl-v4-externe-gemeinschaftsregeln` – **ungeprüft** | Konditionalitätsverweise sowie maßgebliche GAP-SP-Kombinationstabellen, S.75/78 und weitere Fachstellen. | Externe Volltexte und individuelle Einhaltung sind offen. Kein allgemeiner Förderanspruch und keine automatische Summe mehrerer Programme. |

Weitere ausdrücklich referenzierte Unterlagen bleiben ebenfalls ungeprüft:

- **421/422:** ministerielle Saat- und Pflanzgutlisten, Sonnenblumensorten, Verfügbarkeit geeigneter Ökosaat sowie einschlägige GAK-Regeln einschließlich des ausdrücklich genannten Standes 2022. Die SEPL-eigenen Pflichten, Zulässigkeitsbedingungen und Nachweisalternativen sind erfasst; externe Listeninhalte werden nicht ergänzt.
- **Alle vier Verfahren:** Sanktionsleitfaden, GAP-InVeKoS- und Konditionalitätsvolltexte, gegebenenfalls tatsächlich eingeführte Auswahlrichtlinie sowie konkrete Bescheide. Die Behördenoption für ein Auswahlverfahren ist keine belegte tatsächlich eröffnete Auswahlrunde.
- **Subsidiäre Bestimmungen 4.1.2:** gesonderter Sichtbarkeitsleitfaden, längere gesetzliche oder bescheidliche Aufbewahrungsfristen, konkrete Rückforderungsbescheide und fallbezogene Vergabe-/Ausgabenanforderungen. Ausgaben- und Investitionsschwellen werden nicht pauschal als zusätzliche Hektarprämienbedingungen übertragen.
- **Kapitel 1.2:** externe Einwohner-/Flächendaten, amtliche Gemeindeidentifikatoren, Geometrien und hochaufgelöste Karte. Die historische Ortsliste mit Datenbezug 01.01.2021, ihre zweispaltige Struktur und ihr Vorrang gegenüber der Karte sind geprüft. Es wird keine aktuelle digitale Gebietszulässigkeitsprüfung angeboten.

## Offene Klassifikationen

| Kontext-ID / Status | Belegte Zuordnung | Bewusste Nichtzuordnung und erforderliche Klärung |
|---|---|---|
| `open-sl-v4-legu-capri-kulturabgrenzung` – **unklar**, Artenliste **ungeprüft** | 423: CAPRI ARAB; CSP ARAB; JRC R14/R121 sowie R15 für den Gemengefall. | Keine pauschale CAPRI-PULS- oder SOYA-Klasse. Die fehlende ministerielle Liste und die CAPRI-Definitionen müssen die konkrete Kulturabgrenzung tragen; bloße Erwähnungen von Leguminosen reichen nicht. |
| `open-sl-v4-n2k-capri-gruenlanddauer` – **unklar**, ergänzende Flächendefinition **ungeprüft** | 427: CSP ARAB/GRAS als Alternativen; CAPRI ARAB für den Ackerfall. | Keine positive CAPRI-GRAS-Zuordnung allein aus „Grünland“, weil die CAPRI-Definition Dauergrünland voraussetzt. Der notwendige Dauerstatus ist im ausgewerteten Wortlaut nicht allgemein belegt. |

Die übrigen Nichtzuordnungen sind begründet geprüft: Wildtiere, Rotmilanschutz und Pflanzenarten in Habitatansaaten begründen keine Tierhaltungs- oder Erwerbskulturklassifikation; jährlich fünf Hauptfruchtarten belegen keine zeitliche Fruchtfolge. Bei 427 gilt die Natura-2000-Klasse nur für die entsprechende Teilkulisse; vergleichbare nationale Schutzgebiete werden dadurch nicht ausgeschlossen.

## Keine automatische Auflösung durch Tests

Die Regressionen sichern erfasste Beträge, Bezugsflächen, Varianten, Fristen, Ausnahmen, Anwendbarkeit und Klassifikationsgrenzen. Sie ersetzen weder die fehlenden Anlagen noch eine verbindliche Auslegung widersprüchlicher Stellen oder die Prüfung eines konkreten Förderfalls. Die verbleibenden technischen Bestandsfehler und nicht ausführbaren Prüfungen stehen im [Abschlussbericht](SAARLAND_SEPL_V4_2026.md).
