# Unabhängige NW-Quellenprüfung für V6

## Geprüfter Umfang

Die unveränderte V5-Basis wurde für diese Prüfung ausschließlich gelesen. Die Vorschläge in `independent_nw_patch.json` ersetzen **59** zusammenfassende Alttexte durch nachvollziehbare Originalfragmente: **45 Tabellenabschriften**, **9 Originalformulierungen** und **5 aus zusammengehörigen Quellenstellen zusammengesetzte Texte**. Kein Maßnahmen- oder Auflagen-ID wird dabei zusammengelegt. **217 Fakten** und **17 Regeln** bleiben in Identität und fachlichen Werten unverändert; ihre Zitate und Textspannen werden an den korrigierten Wortlaut gebunden. **116 neue, an der tatsächlichen Druckfarbe ausgerichtete Quellenannotationen** ergänzen genaue Überschriften, Tabellenzellen und Wortgruppen.

Alle **274** in den Ersatztexten verwendeten Annotationen wurden gegen den neu gelesenen nativen Original-PDF-Text geprüft. Nach ausschließlich technisch nötiger Normalisierung von Layout-Leerraum, Interpunktion und Trennstrichen stimmen alle 274 Belegtexte mit einer nativen Lesereihenfolge überein. **24 physische Quellseiten** wurden dabei gelesen. **7 verschiedene Seiten** wurden zusätzlich gerendert betrachtet (doc-06/1, doc-11/1, doc-15/20 sowie doc-16/6,7,8,13). Sechs überlagerte Fundstellen wurden visuell auf die richtigen Tabellenzellen und enge Rechtecke geprüft. Die erneut verknüpften doc-18-Stellen sind die bereits in V5 anhand Text und Raster identifizierten Doppelabdrucke; native Texte der jeweils verwendeten Stellen wurden nochmals geprüft.

## Konkrete Änderungen

- Die zwölf Beweidungsvarianten 5131–5146 werden als eigene originale Kombination von Extensivierungsstufe, Höhenlagen-/Zeitraumzeile, GVE-Spalte und Paketzelle wiedergegeben. Der nicht originale Satz „sonstige Bedingungen und Kleinstflächenausnahme siehe Auflagen“ entfällt im Quellenwortlaut.
- Die achtzehn Mähvarianten 5151–5168 behalten jeweils ihre eigene Stufe, Paketnummer, Höhenlage, Bearbeitungsklammer und Mähtermin. Die Interpretation der regelmäßigen Bearbeitungsfrist bleibt in den vorhandenen Fakten und erhält zusätzlich den Original-Grundsatz als Kontextbeleg. Sie wird nicht als gedruckter Tabellenwortlaut ausgegeben.
- Vier Aushagerungsvarianten bewahren ihre getrennten Nutzungs- und Höhenlagenkombinationen.
- Der komplette Viehbesatz-Umrechnungsschlüssel enthält wieder die ausgeschriebenen Arten-/Altersgruppen und Faktoren. Die Erläuterung, dass Faktoren keine Mindesttierbestände sind, steht in der Modellierungsnotiz statt im Quellenzitat.
- Mehrere verkürzte Fußnoten werden durch den vollständigen Originalwortlaut ersetzt. Ausgeschriebene chemische Begriffe und ursprüngliche Paketbezeichnungen bleiben erhalten.
- Die Originaltitel der Pakete 5024 und 5025 stehen jeweils vor ihrer eigenen Februardatumszelle. Die beiden verschiedenen Verpflichtungen werden wegen des identischen Datums nicht vermischt.
- Die Mindestschlaggrößen 0,1 Hektar für Nummern 7/8/10/11/12/13 und 0,01 Hektar für Nummer 9 erhalten ihre tatsächlichen vollständigen Sätze sowie getrennte Wort-/Zeilenboxen. Die alte gemeinsame Box enthielt beide Regeln; dies begründet keine Zusammenlegung.
- Saatmischungs-Köpfe und ausgewählte Zusammensetzungstabellen werden mit den originalen Mengenfeldern, Gruppen und Artennamen transkribiert. Verbundene Mengenfelder bleiben als gemeinsame Gruppe erkennbar; botanische Namen und gedruckte x-Symbole bleiben als Quelltext sichtbar.

## Gezielter Belegfehler

Bei `req-cda041684b357fec` zeigte der Fakt `fact-4e5cbe9f87ed3add` (mindestens zwei **mehrjährige Leguminosenarten**) auf die Gräserpassage. Der Zahlenwert war richtig; das Zitat und die genaue Belegstelle waren falsch. Die neue Belegspanne verweist auf „Leguminosen, mehrjährig: 5 - 25 % und mindestens 2 Arten“ und die entsprechenden beiden Zellen der B-Spalte.

## Grenzen und bewusste Nicht-Zusammenlegungen

Die drei Höhenlagenklassen in den Tabellen überlappen sprachlich an 200 Metern. Die Tabellen nennen die Besatzdichte in GVE ohne ausdrücklich gedruckten Flächen-Nenner. Bestehende Unsicherheitsmarkierungen bleiben unverändert; weder `/ha` noch eine neue Grenzzuteilung werden erfunden. Auch bei mehreren gleichlautenden Zeilen bleiben verschiedene Pakete, Stufen, Zeiträume und Ausgaben getrennt.

Diese Prüfung ist eine gezielte Wortlaut- und Belegbereinigung, keine pauschale fachliche Freigabe der 419 NW-Auflageneinträge. Bestehende individuelle semantische Prüfstatus werden nicht automatisch heraufgestuft. In einigen Altfakten bestehen parallele generische und spezifische Mengenfakten; sie sind nicht Gegenstand der hier vorgeschlagenen Auflagen-Zusammenlegung. Der größere historische A-Saatmischungs-Zusammensetzungstext (`req-a227bd5a31f529f6`) bleibt in diesem unabhängigen Patch unverändert: Seine verbundene Leguminosenzelle muss mit dem übrigen Quellenkontext gesondert dargestellt werden, falls auch dieser Eintrag künftig als reine Tabellenabschrift erscheinen soll.

## Reproduzierbarkeit

`tools/audit_v6_independent_nw.py` erzeugt nur Vorschläge und verändert keine kanonischen Dateien. Es benötigt ausdrücklich einen unveränderten V5-Basisordner. Die geprüfte Ausgabe enthält vollständige vorherige Quell-/Faktenhistorien und die SHA-256-Prüfsumme jedes zu ersetzenden Basisdatensatzes. Die Integration muss jede Prüfsumme vergleichen; bei Änderungen an der Basis darf der Vorschlag nicht blind angewendet werden.
