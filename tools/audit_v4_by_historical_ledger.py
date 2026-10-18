#!/usr/bin/env python3
"""Write the manually authored page audit ledger (not annotation-count inference)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Each entry represents an actual physical page read in native PDF order.
# 'limit' records what was not established merely by that page review.
NOTES = {
"doc-02": [
("Verlängerung 2012/2013; Antragsweg und Anfang der jährlichen Zahlungsantragspflicht", "corrected", "Frist 24.02.2012 und UNB-Zustimmung ergänzt; Zahlungsantrag über Seitenwechsel zusammengehalten.", "Einleitende Erläuterungen zu nur begrenzt möglichen Neuanträgen 2012–2016 sind keine pauschale Öffnung aller Verlängerungsmaßnahmen."),
("Gemeinsame Bestimmungen: Flächenbegriff, Förderzeitraum, Änderungen", "corrected", "Feste Enddaten 31.12.2013 bzw. A32 15.02.2014 ersetzt; keine jährlich wiederkehrenden Endtermine.", "Verweise auf NC-/FNN-Anleitungen und externes Fachrecht bleiben Quellenverweise."),
("Flächenzu-/abgang, Kombinationen und Maßnahmenwechsel", "no_discrepancy", "Allgemeine Kombinations- und Übertragungsregeln mit vorhandenen Texten/Relationen abgeglichen.", "Pauschale Kombinationshinweise ersetzen keine nicht vorhandene vollständige paarweise Matrix."),
("Förderausschluss, Mindestbeträge, Mitteilung und Kontrolle", "no_discrepancy", "Mindestförderbeträge und Änderungs-/Mitteilungskontext gegen bestehende Auflagen gelesen.", "Nicht jeder Verwaltungsvorgang ist als automatisch ausführbare Entscheidungsregel modelliert."),
("KULAP allgemeine Anforderungen, A11 ökologischer Landbau", "corrected", "A11 Sätze geprüft; 2,00-GV-Grenze nur A11/A31 zugeordnet. Aufnahmeerlaubnis bei <2 GV von Höchstbesatz und Klärschlamm-Ausbringungsverbot getrennt.", "Zulassungsvorschriften und Öko-Verordnungen werden nicht aus externer Quelle ergänzt."),
("A22/A23 sowie A24–A27 Grünlandnutzung", "corrected", "A22 1,76 und A23 1,40 GV/ha variantenspezifisch; beide als Obergrenze. Wirtschaftsdünger-Äquivalent vom tatsächlichen Viehbesatz getrennt.", "Gemeinsamer Originalsatz bleibt vollständig erhalten, auch wenn die strukturierten Fakten pro Variante getrennt sind."),
("A31 Fruchtfolge; Beginn A32 Winterbegrünung", "no_discrepancy", "Genannte Kulturen, Fruchtfolgeanteile, Beträge und Termine mit vorhandenen Auflagen abgeglichen.", "Komplexe Kulturartenzuordnungen und Nutzungscode-Verweise bleiben nicht vollständig formalisierte Quellenregeln."),
("A32–A35 Winterbegrünung, Mulchsaat, Gewässer-/Erosionsschutz", "no_discrepancy", "Seitenübergreifende Bedingungen sowie genannte Flächen-/Saat- und Zeitvorgaben gelesen und mit Datensatz verglichen.", "Flurstücksbezogene Erfüllung wird mangels Betriebs-/Flächendaten nicht berechnet."),
("A35–A37, A41/A43 Behirtung, A45 Streuobst", "corrected", "Prämien 90/45 EUR je ha beibehalten; Mindest-/Höchstbeträge für ständiges und nichtständiges Personal in Zahlungsbedingungen getrennt.", "Keine automatische Summenberechnung über Hirten, Almen und Betriebsflächen ohne Bezugsdaten."),
("A46/A47, A48, A51; VNP-Zugang", "no_discrepancy", "Weinbau-, Steillagen-, Hecken- und VNP-Eintrittsbedingungen einschließlich Mindestgrößen gelesen.", "A51 ist eine abweichende Hecken-Erneuerungsförderung; nicht in die allgemeine Verlängerungs-Enddatumskorrektur einbezogen."),
("VNP-Acker: G11/G12/G13, Zusatzleistungen und Kombinationstabelle", "no_discrepancy", "Tabelle visuell gelesen; Codes, Zu-/Abschläge und erlaubte Kombinationen mit Datensätzen/Relationen verglichen.", "Keine neuen Kombinationen allein aus benachbarten Tabellenspalten abgeleitet."),
("VNP-Wiesen, EA, Schnitttermine und Erschwernis-Zuschläge", "no_discrepancy", "Termine, EA-Regeltext und Prämienaufstellung gegen vorhandene Datensätze gelesen.", "Naturschutzfachliche Einzelfallentscheidungen sind ausdrücklich keine automatisch entschiedenen Kriterien."),
("Wiesen-Kombinationen, Streuobst, Weiden und Teiche", "no_discrepancy", "Matrix visuell kontrolliert; Grund-/Zusatzleistungen und genannte Prämien abgeglichen.", "Einzelne Quellenzeilen belegen nur die aufgeführten Kombinationen, keine universelle Kombinierbarkeit."),
("VNP-Teiche, Z45 und abschließende Mindestanforderungen", "no_discrepancy", "Teichmatrix visuell geprüft; Bestockungs-/Nutzungskontext und Zuschläge gelesen.", "Die enthaltenen historischen Mindestanforderungen stellen keinen aktuellen Rechtsstand dar.")
],
"doc-03": [
("Richtlinienkopf, Zweck und Rechtsgrundlagen", "context", "Ausgabe 23.12.2021 und Geltung der eigentlichen Richtlinie von ihren historischen Anhängen getrennt.", "Rechtsfundstellen werden als Kontext gelesen; kein Abruf eines heutigen Rechtsstands."),
("Rechtsgrundlagen, Fortsetzung", "context", "Liste der EU-/Bundes-/Landesgrundlagen vollständig gelesen.", "Keine eigenständigen Bewirtschaftungsauflagen aus reinen Gesetzestiteln konstruiert."),
("Rechtsgrundlagen, Fortsetzung", "context", "Verordnungszitate und Anwendungsbezüge gelesen.", "Keine Rekonstruktion des Inhalts nicht beigefügter Rechtsakte."),
("Rechtsgrundlagen, Fortsetzung", "context", "Förderrechtliche Bezugsnormen gelesen.", "Nicht jede Normfundstelle erzeugt ein filterbares Mengen- oder Zeitkriterium."),
("Rechtsgrundlagen, Abschluss", "context", "Abgrenzung der Programme und beihilferechtlichen Bezugnahmen gelesen.", "Die beihilferechtliche Notifizierung ist keine eigene landwirtschaftliche Auflage."),
("Zweck und Gegenstand der Förderung", "context", "Programmziele KULAP/VNP/Tierschutz inhaltlich gelesen.", "Zielbeschreibungen werden nicht als individuelle Verbote oder Mindestquoten ausgegeben."),
("Gliederung der Richtlinienteile", "context", "Teile I–VIII und Sonderregelungsvorrang gelesen; Anlage 2022 nicht mit Anhängen 2011/2017 verwechselt.", "Ein Inhaltsverzeichnis beweist keine vollständigen Maßnahmendetails."),
("Anlagenverzeichnis", "partial", "Benannte Anlagen mit tatsächlich im PDF enthaltenem Bestand abgeglichen.", "Zeitgleiche Merkblätter und vollständige Maßnahmenübersichten 2022 fehlen; S.43/44 sind ausdrücklich ältere Ausgaben."),
("Zuwendungsempfänger, Beginn/Ende, Flächenlage", "corrected", "2022-Zugangsgruppen als ODER mit 3-ha-Betriebszweigbedingung erfasst; Bayern-Flächenlage ergänzt.", "Sonderteile haben Vorrang: B49 zusätzliche Träger, B60 keine Alm-/Weidegenossenschaften, Teiche ohne allgemeine 3-ha-Betriebsgrenze."),
("Grundanforderungen und Verpflichtungen", "partial", "Cross-Compliance-/Fachrechtsverweise und Abgrenzung der Förderkriterien gelesen.", "Die konkreten externen 2022-Baselinevorschriften fehlen und werden nicht durch 2014er Mindestanforderungen ersetzt."),
("Zuwendungsart, Höhe, Nichtproduktion", "partial", "Berechnungsgrundlagen und Ausschluss-/Sonderverweise gelesen.", "Richtlinientext enthält für B19/B43/B62/B63 keine konkreten Fördersätze; diese bleiben offen."),
("Ausschluss Doppelförderung", "partial", "Gesetzliche Einschränkungen, Vertrags-/Entgeltbezüge gelesen.", "Keine neue vollständige Kombinationsmatrix aus allgemeinen Doppelförderungsregeln errechnet."),
("Doppelförderung und Überlagerung, Fortsetzung", "partial", "Sonderfälle und fachlicher Bezug der Verpflichtungen gelesen.", "Einzelfallbewertung bei inhaltsgleichen Bindungen bleibt erforderlich."),
("Maßnahmenwechsel und Flächenzugang mit Fußnoten", "corrected", "Isolierte Fußnoten 1/2 mit §6.4 verbunden: B62-Ausnahme und B19/B43/B63-Flächeneinbeziehung.", "Aus den Fußnotentiteln keine nicht abgedruckten Bewirtschaftungsgrenzen abgeleitet."),
("Flächenabgang, Übertragung, Umwandlung", "partial", "Übertragungs-/Mitteilungsregeln und Rückzahlungsbezug vollständig gelesen.", "Keine vollständige maschinelle Flächenhistorien- oder Rechtsnachfolgeprüfung implementiert."),
("Abweichungen, Sanktionen, Rückforderungen", "context", "Antragsteller-/Behördenpflichten und Rechtsfolgenverweise gelesen.", "Rechtsverweise werden nicht zu erfundenen Sanktionsalgorithmen ausgebaut."),
("Synchronisation und Revisions-/Anpassungsklauseln", "partial", "Ausnahmen und zeitliche Wirkungen gelesen.", "2022er Anpassungen sind keine automatische Umschreibung der historischen 2015/2018-Datensätze."),
("Zuständigkeit und Grundantrag", "corrected", "iBALIS-Verfahren und jährlich bekanntzugebendes Antragsfenster für passende 2022-Datensätze ergänzt.", "Kein konkretes Tagesdatum erfunden; Investitions-Sonderverfahren bleiben getrennt."),
("Zahlungsantrag, Datenerfassung und Viehbesatz", "corrected", "Jährlicher MFA mit allen Flächen/Tieren sowie Jahresdurchschnitt beim Viehbesatz ergänzt.", "Behördliche interne Bearbeitung wird nicht als Bewirtschaftungsanforderung behandelt."),
("Kontrollen und Verwaltungsvollzug", "context", "Kontroll-/Nachweisabschnitte vollständig gelesen.", "Stichprobenanteile der Behörden sind keine Mindestflächenanteile im landwirtschaftlichen Betrieb."),
("Bewilligung, Rückforderung und Verfahrensabschluss", "context", "Rechtsfolgen- und Zuständigkeitsregelungen gelesen.", "Keine eigenständige vollständige Förderfähigkeits- oder Rückforderungsberechnung aus Verweisen."),
("KULAP-Sonderteil: Dauer, Kulissen, Degression", "corrected", "Ein Kalenderjahr für vier 2022-Referenzmaßnahmen; Degressionsstaffel 0/10/20 % als Flächenstaffel erfasst.", "Ausnahmen B59/B36/B39 und fachlich andere Kulissen nicht pauschal auf alle Referenzmaßnahmen übertragen."),
("KULAP-Mindestbetrag und Greening-Abzüge", "corrected", "250-EUR-Schwelle mit Vorjahresausnahme sowie konditionale ÖVF-Abzüge ergänzt; bereits pauschal vorgenommene Abzüge gekennzeichnet.", "ÖVF-Zulässigkeit benötigt die fehlende zeitgleiche Anlage 3; kein automatisch bestätigtes Maßnahmenpaar daraus erzeugt."),
("VNP-Sonderteil: Begünstigte und Bindungsdauer", "partial", "Eigene VNP-Gruppen-/Zugangsvoraussetzungen gelesen und von KULAP getrennt.", "Kein vollständiger Satz einzelner 2022-VNP-Feldmaßnahmen in diesem PDF; ältere G-/H-Codes bleiben in ihrer eigenen Edition."),
("VNP-Kulissen, Mindestgröße und Zuwendung", "partial", "Kulissenbeschreibung, 0,05 ha, Mindestbetrag und Verweise gelesen.", "Keine Übertragung auf ältere 2011/2015-Einzelcodes ohne zeitgleichen Beleg."),
("Publikation und Verfahrenshinweise", "context", "Offenlegung und administrative Zuständigkeit gelesen.", "Veröffentlichungsgrenzen und behördliche Pflichten sind keine Förderprämie."),
("B60: Begünstigte und Zeiträume", "corrected", "KMU/aktiver Betrieb, Ausschlüsse und einjähriger Verpflichtungszeitraum in vollständige Abschnitte überführt.", "Zeitgleicher Detailanhang und konkrete Prämie fehlen; 2018er Viermonats-/50-EUR-Angaben nicht kopiert."),
("B60: Rinderbezug, Mindestbetrag, Antrag", "corrected", "Eigentum ODER mehrjähriger Vertrag ODER langfristige Nutzung, 250 EUR und jährlicher MFA erfasst.", "Fehlendes B60-Detailmerkblatt wird durch diese Teilfassung nicht ersetzt."),
("B60: Antragsfortsetzung, Veröffentlichung, Aufzeichnung", "corrected", "Über Seitenwechsel getrennten letzten Antragspunkt mit S.28 zusammengeführt; Behördenpflichten gelesen.", "10-jährige behördliche Aktenhaltung ist keine Weidehaltungsdauer des Betriebs."),
("KULAP-B58 / allgemeiner VNP-Biotoptyp Teiche 2022", "corrected", "Neue 2022-B58-Referenz und ausdrücklich allgemeiner VNP-Teich-Regelungsbereich; Begünstigte, KMU, fünf Kalenderjahre erfasst.", "Keine Einzelcodes H41–H45 und keine Prämien aus 2015 erfunden. Teilfassung klar gekennzeichnet."),
("Teiche: 0,05 ha, Mindestzuwendung, Antragsinhalt", "corrected", "0,05-ha-Feldstück, B58 250 EUR / VNP 100 EUR Mindestzuwendung mit Vorjahresausnahme erfasst.", "Mindestzuwendung ist keine flächenbezogene Prämie. Kulissen und Detailbedingungen werden auf fehlende zeitgleiche Anlagen verwiesen."),
("Teiche: Veröffentlichung und Behördenaufzeichnung", "corrected", "30.000-EUR-Veröffentlichung und zehn Jahre Aktenhaltung nach Richtlinienende ausdrücklich dem Behördenkontext zugeordnet.", "Keine 30.000-EUR-Prämienobergrenze und keine zehnjährige Pflegepflicht daraus abgeleitet."),
("B49: Begünstigte, Erneuerungsfenster, Flächenzugang", "corrected", "Fünf Erneuerungsperioden, fünf Jahre Bewilligung und mindestens fünf Jahre anschließende Erhaltung getrennt; 0,01 ha/Träger/Flächenlage erfasst.", "Zusätzliche Einzelheiten des fehlenden 2022-B49-Merkblatts bleiben offen."),
("B49: Konzept, Satz, Fristen, Abweichungen", "corrected", "Konzept, 30.06.-Antrag, 15.03.-Zahlung ergänzt; >10 % als Zahlungsabweichung statt Flächenanteil korrigiert.", "2,70 EUR/m² bleibt unverändert; Rechtsfolgen des Art.63 sind ein externer Verweis."),
("B49: Kontrollen", "context", "Behördliche Kontrollvorgaben vollständig gelesen.", "Kontrollstichprobenanteile werden nicht als Anforderungen an die Heckenfläche dargestellt."),
("B56: Zeit, Förderkriterien, Zuwendung", "corrected", "Zwei Jahre Bewilligung vs. fünf Jahre Erhaltung ab Zahlung; Kartierung, Nutzungsrecht, Vorförderung und 500-EUR-Mindestzuwendung erfasst.", "100 EUR/m² sichtbares saniertes Mauerwerk bleibt unverändert; nicht mit B59-Mindestinvestition verwechselt."),
("B56: Vorrang, Abweichung, Antrag und Zahlung", "corrected", "LWG, 30.06., Auswahl und Zahlungsantrag spätestens zwei Jahre nach Bewilligung ergänzt.", "Behördliche Kontrollprozentsätze sind als Kontext gelesen, keine Pflegequoten."),
("B59 investiv: KMU, Bewilligung, Boden-/Wasserschutz", "corrected", "Zwei Jahre Bewilligung und fünf Jahre Zweckbindung getrennt; boden:ständig-/ALE-Zweig konditional erfasst.", "B59 investiv bleibt eigenständig gegenüber B59-Flächenförderung 2018."),
("B59 investiv: Biodiversität und Kosten", "corrected", "Biodiversitäts-Zweig getrennt; zuwendungsfähige/nicht zuwendungsfähige Kosten, 80 % und 500 EUR Investition erfasst.", "80 % gilt nur für zuwendungsfähige Kosten; Mindestinvestition ist nicht Mindestprämie."),
("B59 investiv: Antrag, Zahlung, vorzeitiger Beginn", "corrected", "Ganzjähriger ALE-Antrag, Zwei-Jahres-Zahlungsfrist und zustimmungsbedürftiger vorzeitiger Beginn ergänzt.", "Vorbereitung ist ausdrücklich kein Maßnahmenbeginn; fehlende Detailanlage bleibt offen."),
("B59 investiv: Kontrolle, Veröffentlichung, Aufzeichnung", "context", "Behördenpflichten, Nachkontrolle und Publikationsabschnitt gelesen.", "Keine Vermischung administrativer Kontrollzeiträume mit fünfjähriger Zweckbindung."),
("Inkrafttreten und Außerkrafttreten", "no_discrepancy", "Geltung ab 01.01.2022 bis 31.12.2026 bestätigt; physische Richtlinie endet hier.", "Förderperiode und Geltungszeit einer Richtlinie werden nicht gleichgesetzt."),
("Angehängte VNP-Übersicht 2012–2016, Stand 20.12.2011", "corrected", "Tabelle visuell gelesen; Z10/Z20 PSM-Verbot ergänzt, G29/E29-Ruheende und doppelte Datumsfakten korrigiert.", "Tabelle ist keine 2022er VNP-Übersicht. Nicht aufgeführte Zusatz-/Kombinationsbedingungen bleiben externe Anlage."),
("Angehängte KULAP-Übersicht ab 2018, Stand 10/2017", "no_discrepancy", "Tabelle visuell gelesen; Stufen 2019/ab2020 und vorhandene 2018-Datensätze abgeglichen. B10 >70 % stimmt bereits mit doc-04 überein.", "Unverändert wiedererwähnte Codes erzeugen nicht automatisch neue vollständig extrahierte Editionen; diese Tabelle ersetzt nicht die fehlende 2022-Anlage.")
],
"doc-04": [
("Richtlinie, Kopf, Zweck, Rechtsgrundlagen", "context", "Originalausgabe Dezember 2014 und Verhältnis Richtlinie/Merkblatt gelesen.", "Kein heutiger Rechtsstand behauptet."),
("Fördergegenstand und Beginn der Rechtsgrundlagen", "context", "Förderprioritäten und Rechts-/Beihilfegrundlagen vollständig gelesen.", "Ziele und Gesetzestitel sind keine selbständigen landwirtschaftlichen Verbote."),
("Rechtsgrundlagen, Fortsetzung", "context", "EU-Verordnungsbezüge und Förderarten gelesen.", "Inhalt externer Rechtsakte nicht aus ihrem Namen rekonstruiert."),
("Rechtsgrundlagen, Abschluss", "context", "Nationale/EU-Bezüge gelesen.", "Kein selbständiger Maßnahmen- oder Prämiensatz aus Fundstellenliste abgeleitet."),
("Rechtsgrundlagen: InVeKoS, Ökolandbau und weitere Verordnungen", "context", "Fundstellen und Geltungsbezüge gelesen.", "Externe Verordnungsinhalte werden nicht aus Fundstellentiteln als vollständige Auflage rekonstruiert."),
("Rechtsgrundlagen, Förder-/Finanzierungszuständigkeit", "context", "Beihilfe-, GAK- und Finanzierungsgrundlagen gelesen.", "Historische Rechts-/Haushaltsverweise sind keine aktuellen Bewirtschaftungsvorgaben."),
("Zuständigkeit, gemeinsame/spezifische Bestimmungen und Gliederung", "context", "Teilvorrang und Gliederung gelesen; Dokument ist ein Teich-Auszug der Richtlinie mit allgemeinem Merkblatt.", "Hier nicht abgedruckte spezifische Teile II–IV werden nicht als mitgeliefert behauptet."),
("Anlagen und Verfahrensbezüge", "context", "Anhangsbezeichnungen und Sonderteile gelesen.", "Ein erwähnter Anhang ersetzt keinen tatsächlich abgedruckten Fördersatz."),
("Gemeinsame Richtlinienbestimmungen, Begünstigte und Dauer", "partial", "Grundregeln gegen das entsprechende konkrete Merkblatt gelesen.", "Sonderteile Teiche und Investitionen dürfen durch allgemeine Betriebsgrößenregeln nicht überschrieben werden."),
("Gemeinsame Förderkriterien und Auflagen", "partial", "Flächen-/Verpflichtungskontext gelesen.", "Nicht jede indirekt referenzierte Baseline ist hier ausformuliert."),
("Zuwendungsart, Bemessung und Kombination", "partial", "Betrags-/Kombinationsbezüge gelesen und von der späteren Matrix getrennt gehalten.", "Allgemeine Doppelförderungsausschlüsse ergeben keine zusätzliche paarweise Positivmatrix."),
("Doppelförderung und Einschränkungen", "partial", "Fachliche Überlagerungsregeln vollständig gelesen.", "Einzelfallbewertung von deckungsgleichen Leistungen bleibt erforderlich."),
("Doppelförderung, Folgebewirtschaftung, Wechsel und Flächenzugang", "partial", "Allgemeine Überlagerungs-/Wechselregeln und Beginn Flächenzugang gelesen.", "Keine vollständige Flächenhistorien-Engine aus Richtlinienprosa gebaut."),
("Flächenzugang, Betriebsübergang, Flächenabgang und Anpassung", "partial", "Fortsetzung mit Fußnoten sowie Übertragungs-/Anpassungsregeln gelesen.", "Flächen- und Vertragsgeschichte eines konkreten Betriebs liegt nicht vor."),
("Anpassungsabschluss, Abweichungen und Sanktionen", "context", "Rechtsfolgen-/Sanktionsabschnitt und Baum-Flächen-Äquivalenz im Abweichungskontext gelesen.", "0,01 ha je Baum im Sanktionsvergleich wird nicht als Pflanzdichte oder allgemeine Prämienbasis fehlinterpretiert."),
("Höhere Gewalt, vorzeitiger Ausstieg und Synchronisation", "context", "Ausnahmen, Zahlungsantragfolgen und Laufzeitabstimmung gelesen.", "Kein automatisch entschiedener Nachweis höherer Gewalt und keine pauschale Sanktionsfreistellung."),
("Revisionsklausel, Zuständigkeit und Antragstellung", "partial", "Anpassungsfolge und Antragsverfahren gelesen.", "Verfahrensregeln bleiben editionsgebunden; keine heutige Frist aus der Quelle abgeleitet."),
("Zahlungsantragsfortsetzung, Bearbeitung und Kontrolle", "context", "Alle-Flächen-/Tiere-Angabe und behördliche Verarbeitung/Kontrolle gelesen.", "Behördeninterne Arbeitsschritte und Kontrollstichproben sind keine Bewirtschaftungsquoten."),
("Kontrollen, Rückforderungen und Verfahrensabschluss", "context", "Probenahme, Fachrechtskontrolle, Rückforderung und Verfahrensabschluss gelesen.", "Nicht jeder Rechtsfolgenverweis ist als vollständiger Algorithmus im Dashboard vorhanden."),
("Teichwirtschaft Sonderteil: Empfänger und Dauer", "no_discrepancy", "Teich-Sonderregelung gelesen; 3-ha-Allgemeingrenze nicht pauschal angewendet.", "B58-Details werden im gesonderten Merkblatt S.47 belegt."),
("Teichwirtschaft: Förderkriterien und Zuwendung", "no_discrepancy", "Teichbezogene Mindestgrößen und Zuwendungsbestimmungen gelesen.", "VNP-Zuschläge und B58 werden nicht zu einem gemeinsamen Fördersatz vermischt."),
("Teichwirtschaft: Verfahren und Aufzeichnungen", "context", "Antrag/Behördenpflichten gelesen.", "Behördliche Aufzeichnungspflichten sind von betrieblicher Pflege-/Futterdokumentation getrennt."),
("Geltung und Richtlinienabschluss", "no_discrepancy", "Edition und Überleitung zum beigefügten Merkblatt bestätigt.", "Quellenausgabe wird nicht als gegenwärtige Förderung bezeichnet."),
("Merkblatt, Antragstellung und Flächenangaben", "no_discrepancy", "Grundantrag, MFA/FNN und Nutzflächenkriterien mit bestehenden allgemeinen Auflagen gelesen.", "Nutzungscodes können editionsgebunden sein; keine Aktualisierung aus heutigen Anleitungen."),
("Allgemeine Hinweise und Verpflichtungszeitraum", "corrected", "Beginn 01.01.2015 und reguläres Ende 31.12.2019 vs. B35/B36/B39 15.02.2020 nach Maßnahme getrennt.", "Sonderende nicht länger als allgemeine Begrünungsfrist in allen Maßnahmen geführt."),
("Flächenänderung, Förderausschluss und Kontrolle", "no_discrepancy", "Melde-/Änderungsregeln gegen vorhandene Quellen gelesen.", "Kein vollständiger Berechnungsautomat für jede Sanktion/Flächenübertragung."),
("KULAP-Zugang und Kulissenübersicht", "no_discrepancy", "Kulissentabelle visuell gelesen, Zuordnung und Fördervoraussetzungen verglichen.", "Gebietskulissen erfordern konkrete Flächenlage; diese ist im Projekt kein Betriebsdatensatz."),
("B10/B20/B21 und Grünlandbedingungen", "no_discrepancy", "70-%-HFF-Schwelle bei B10 und 50-%-Neueinsteigerbezug unterschieden; B20/B21 sind bereits korrekt getrennt.", "Keine unbegründete zusätzliche B10-Edition wegen vermeintlicher 50/70-%-Abweichung erzeugt."),
("B22/B23, B25/B26 und weitere Grünlandmaßnahmen", "no_discrepancy", "Varianten, Viehbesatz-/Düngerausbringungsbezug und Prämien gelesen. Hauptauflagen B25/B26 bereits getrennt.", "Gemeinsame Satz-/Vergleichskontexte sind keine falsche Maßnahmenspezifik, sofern Fakten passend zugeordnet sind."),
("B30, B34, Beginn B35", "no_discrepancy", "Nutzungs-, Saat-, Termin- und Prämienangaben gegen bestehende Datensätze gelesen.", "Regionale/bauliche Eignung wird nicht ohne Flächendaten als erfüllt bewertet."),
("B35/B36 und B37/B38", "no_discrepancy", "Winterbegrünung und Saatverfahren einschließlich Fortsetzungen gelesen.", "Die B37-Obst-Sonderregel auf Folgeseite gilt nicht für B38."),
("B37-Obst-Sonderregel, B39–B46", "corrected", "Obstregel B38 entzogen und B37 modelliert: 70 % Fahrgassenbreite, Pflege, Pflanzzeit. B46: 10 % einschließlich zulässigem teilweisem Leguminosen-Ersatz, stets mindestens eine alte Kultur.", "Externe integrierte Obstbau-Herbizidliste bleibt Verweis; keine pauschale Herbizidfreigabe."),
("B44/B45/B46-Fortsetzung, B47/B48", "no_discrepancy", "Kultur-/Leguminosenlisten, Fruchtfolgevarianten sowie Blühflächen-/Blühstreifenregelungen gelesen.", "Kulturcodes sind quellenbezogen; keine extern aktualisierte Artentaxonomie hinzugefügt."),
("B50/B51/B52/B55/B57/B58", "no_discrepancy", "Sätze und Bezugsgrößen mit Maßnahmenliste verglichen; B58 200 EUR/ha bestätigt.", "Weitere B58-Einzelbedingungen werden ausschließlich aus der Anlage S.47 ergänzt."),
("VNP-Antragsteller, Gebietskulissen, Ackermaßnahmen", "no_discrepancy", "Bereits in V3 reparierte Kontext-/Empfängergruppen erneut gegen Original gelesen.", "Keine weitere Überschrift als eigenständige Auflage erzeugt."),
("VNP-Acker-Kombinationstabelle und H20", "no_discrepancy", "Tabelle visuell gelesen; Grund-/Zusatzleistungszuordnung und Sätze geprüft.", "Nur ausdrücklich belegte Tabellenkombinationen sind bestätigt."),
("VNP-Wiesen, EA, H29/H30, N21", "no_discrepancy", "Zusammenhängende EA-Passage und Mähzeit-/Prämienbedingungen gegen V3-Reparatur gelesen.", "Behördliche Ausnahmen und Mähflächenbezug bleiben in vollständigen Quellenabschnitten erhalten."),
("N22, W-/U-Zusatzleistungen", "no_discrepancy", "Genannte Varianten, Termine, Zuschläge und Nebenbedingungen gelesen.", "Nicht jede Zusatzleistung ist auf alle Grundmaßnahmen übertragbar."),
("Wiesenmatrix und Weiden", "no_discrepancy", "Matrix visuell überprüft; wechselseitige Zuordnung und Prämien gelesen.", "Unentgeltliche Nebenbestimmungen sind keine positive Zusatzprämie."),
("Weiden-/Teichtabellen und H41–H45", "no_discrepancy", "Tabellen visuell überprüft; Teich-Varianten getrennt gelesen.", "Keine ungekennzeichnete Übernahme der H41–H45-Einzelcodes in die allgemeine 2022-Richtlinie."),
("Teichmatrix; Baseline und Gewässerabstände", "corrected", "Teichmatrix visuell kontrolliert; Baseline-Satzfragmente zusammengefügt, Phosphat-/Boden-/Abstandsregeln ergänzt.", "Fachlicher Zusammenhang mit spezifischer AUM bleibt Voraussetzung. Exakte Grenzfälle der Abstandsintervalle sind nicht als Vollzugsalgorithmus freigegeben."),
("Baseline: Bodenuntersuchung, Bilanz, Geräte, Akten, Pflanzenschutz", "corrected", "Bodenprobe >30 kg P2O5, ≥1 ha, ≤6 Jahre; Bilanz-Ausnahmen; Geräteübergang; getrennte Aufbewahrungs-/Prüfzeiträume ergänzt.", "Historische Mindestanforderungen der Ausgabe 2014, kein aktueller Rechtsrat. Verweise auf detailliertes Fachrecht bleiben offen."),
("Veröffentlichung und Schwarzarbeitskriterium", "corrected", "2500 EUR, fünf Jahre, >3 Monate und >90 Tagessätze erfasst; wörtliches 'oder' als mehrdeutig gekennzeichnet.", "Keine stillschweigende rechtliche Umdeutung zu 'und'; automatische Gesamtentscheidung ausdrücklich offen."),
("KULAP-Kombinationsmatrix", "no_discrepancy", "Gesamte gedrehte Matrix visuell gelesen und gegen Kombinationseinträge geprüft.", "Matrix belegt die historische Ausgabe; Regeln anderer Perioden dürfen nicht daraus abgeleitet werden."),
("Sanktionsmatrix", "context", "Matrix visuell gelesen; Schwere-/Ausmaß-/Dauer-Kategorien gegen Original verstanden.", "Es wurde kein vollständiger Förder-Sanktionsrechner implementiert; Sanktionen werden nicht als zusätzliche Bewirtschaftungsgrenzen fehlklassifiziert."),
("Sanktionserläuterungen / Anhangsfortsetzung", "context", "Ergänzende Sanktions- und Bewertungsangaben vollständig gelesen.", "Kontrollbeispiele und behördliche Einstufung sind keine automatisch entschiedenen Betriebsfakten."),
("B58: gesamte zweispaltige Anlage mit Besatztabellen", "corrected", "Gesamten Sammeltext in vollständige Abschnitte gegliedert; 12 Tabellenwerte, Regions-/Alterslogik, Futter-UND, Ausnahmen, 5-Tage-Meldung und Uferbasis erfasst. Separate Hyphenglyphen und Wingdings-Stern korrigiert.", "Hallensdorf bleibt wie gedruckt; keine unbelegte Geographiekorrektur. >5 ha ist Gemeingebrauch-Ausnahme, keine Mindestfläche; Futteranteile sind keine Flächenanteile."),
("KMU-Erklärung", "corrected", "Formular visuell gelesen: <250 Beschäftigte UND (≤50 Mio. Umsatz ODER ≤43 Mio. Bilanz); öffentliche Kontrolle und Unternehmensaggregation ergänzt.", "Leere Formularfelder sind keine erfundenen Unternehmenswerte; diese 2014er Anlage wird nicht als zeitgleicher 2022-Beleg ausgegeben.")
]
}

VISUAL = {
    "doc-02": {1, 2, 5, 6, 9, 11, 13, 14},
    "doc-03": {9, 14, 18, 19, 22, 23, 27, 28, 29, 30, 31, 32, 33, 34, 36, 37, 38, 39, 40, 43, 44},
    "doc-04": {25, 27, 32, 33, 36, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48},
}


def main():
    ledger = []
    for doc, pages in NOTES.items():
        for page, (scope, state, findings, limit) in enumerate(pages, 1):
            ledger.append({"doc": doc, "page": page, "text_read": True,
                "visual_review": page in VISUAL.get(doc, set()),
                "check_scope": [scope, "Abgleich mit vorhandenen Maßnahme-/Auflagen-/Zahlungsdaten innerhalb der Quellenausgabe"],
                "status": "reviewed_" + state, "findings": [findings], "coverage_limitations": [limit],
                "reviewed_at": "2026-10-07", "reviewer": "ChatGPT", "method": "pdf_source_audit_v4",
                "page_numbering": "physical_pdf_page"})
    assert len(NOTES["doc-02"]) == 14 and len(NOTES["doc-03"]) == 44 and len(NOTES["doc-04"]) == 48
    path = ROOT / "docs/audit_v4/by_historical_page_ledger.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(ledger, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"pages": len(ledger), "text_read": sum(x["text_read"] for x in ledger),
        "visually_reviewed": sum(x["visual_review"] for x in ledger)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
