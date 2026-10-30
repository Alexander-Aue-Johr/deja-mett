# SH-VNS: lokale fachliche Gegenpr?fung der Patch?nderungen

Pr?fdatum: 30.10.2026. Basis: MV-Commit a4e1c0f und SH-Patch 5fddf99af7d04a4da96f80c827bd7668.

Ergebnis: Die f?nf Korrekturgruppen des SH-Patches sind anhand der gepr?ften Originalstellen nachvollziehbar. Kein best?tigter neu eingef?hrter fachlicher Fehler gefunden; ?bernahme der ?nderungen empfohlen. Dies ist eine Gegenpr?fung der Patch?nderungen, keine vollst?ndige Neuabnahme aller unver?nderten SH-Daten und keine beh?rdliche oder menschliche Freigabe.

## Gepr?fte ?nderungen

- Drei Weidezeit-Ausnahmen: Kurzinfos Wertgr?nland und Gr?nlandlebensr?ume, jeweils S. 1, Umwandlung S. 2 sowie Umwandlungsrichtlinie S. 4 erlauben die Absprache abweichender Zeitr?ume. Im Vorbestand war der regul?re Zeitraum im Weidezweig zwingend. Die erg?nzte Alternative verlangt tats?chliche Absprache und Einhaltung; sie ersetzt weder die Beweidung selbst noch die Mahd-/Abfuhrpflicht im anderen Zweig. Keine erfundenen Ersatztermine und keine pauschale Ausnahme f?r Erhaltungsvarianten.
- Sieben JRC-Assertions: Kurzinfos Wertgr?nland und Gr?nlandlebensr?ume S. 1?2 und Umwandlung S. 2 belegen Mahdpflichten im jeweiligen, gegebenenfalls gew?hlten Zweig. JRC133862 S. 46?47 grenzt Zeitvorgaben als Teil einer Mahdpflicht ausdr?cklich von G221 ab und ordnet sie G21 zu. Die bedingte Bedeutung bleibt erhalten. Zwei unver?nderte G221-Gegenbeispiele werden durch die vorhandene neue Regression abgesichert; keine pauschale Umklassifizierung s?mtlicher Mahdtermine.
- Zwei Ansaatnormalisierungen: Umwandlungs-Kurzinfo S. 1 und Richtlinie S. 3?4 belegen Saatgut oder Mahdgut?bertragung. Die bisherige gemeinsame Zuordnung seed_mixture war zu eng. land_parcel bei unver?ndertem Begr?nungsthema ist eine zur?ckhaltende partielle Normalisierung; Text und Verfahrensalternativen bleiben erhalten.
- Standorteignung: Richtlinie Wertgr?nland/Gr?nlandlebensr?ume S. 7, Nr. 4.1.3, verlangt die vorab zu pr?fende und bei Antragstellung zu best?tigende Eignung f?r Wertgr?nland-Entwicklung. Der Patch vervollst?ndigt den abgebrochenen Satz im gemeinsamen Quellenblock, ohne daraus einen neuen unbedingten Fakt f?r s?mtliche Varianten zu erzeugen.
- Hallig-Nachweis: Richtlinie S. 11 erg?nzt hinter den Nettogr??en den M?hzeitpunkt und gegebenenfalls Salzwiesenbrachefl?chen samt Nettogr??en. Beide gespeicherten Fristwerte bleiben unver?ndert; an bestehenden Fakten wurden die l?ngeren Belegspannen nachgef?hrt.

Die beiden erg?nzten Richtlinienseiten und JRC S. 47 wurden zus?tzlich als gerenderte Seiten betrachtet. Die einschl?gigen weiteren Texte wurden aus den vorhandenen Original-PDFs gelesen, einschlie?lich der vorherigen lokalen Anwendungspr?fung. Keine vollst?ndige Sichtpr?fung aller 133 Quellenanker in dieser Gegenpr?fung behauptet.

## Grenzen und offene Fragen

Die drei Halligkonflikte bleiben offen. Der SCE-Bericht benennt au?erdem Bew?sserung/Entw?sserung sowie zwei nicht abschlie?end best?tigte Klassifikationsabgrenzungen (Dauergr?nland bei Rastpl?tzen; ganze Parzelle bei Salzwiesenbrache). Diese sind Hinweise auf fehlende Kl?rung, keine durch diese Gegenpr?fung best?tigten zus?tzlichen Datenfehler. Unver?nderte Aussagen und die neue Recherche wurden nicht vollst?ndig erneut gepr?ft. Individuelle Vertr?ge und amtliche Klarstellungen fehlen weiterhin.

## Lokale Integration und Verifikation

Alle elf gelieferten Dateioperationen wurden vor der Integration gegen Vorher-/Nachher-SHA-256 gepr?ft. Die drei betroffenen gemeinsamen Fachdateien basieren exakt auf dem integrierten MV-Stand. Der fr?here lokale Vergleich best?tigte sieben ver?nderte SH-Anforderungen und zwei SH-Anker; ?brige Anforderungen/Anker einschlie?lich MV unver?ndert. Die f?nf SH-Ma?nahmendateien und deren Zahlungen werden vom Patch nicht ge?ndert.

Bereits bei der Anwendung bestanden 15 Python-SH-Tests, neun JavaScript-Regeltests mit der produktiven evaluateAst-Funktion sowie der Gesamtkataloglauf mit PDF-Verifikation. Diese Tests belegen technische Konsistenz und ausgew?hlte Gegenbeispiele, ersetzen aber nicht die Quellenpr?fung. Kein Browser-End-to-End-Lauf.

Das JRC-PDF ist mit dem vorhandenen Original sources/pdf/doc-supp-csp-methodology.pdf byteidentisch (SHA-256 b75dcda34c762e70beefbe0f5a3b0b4ebe11f59f12a6c6730601f26f39a38b35). Die zus?tzliche Auditkopie wurde entfernt; aktueller Quellenpfad im Inventar und Bericht angepasst. Historische Test- und Abrufprotokolle bleiben als Nachweise der damaligen Ausf?hrung erhalten. Keine kanonischen Fachdaten durch diese Gegenpr?fung zus?tzlich ge?ndert. Noch kein SH-Commit erstellt.
