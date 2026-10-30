# Lokale Gegenpr?fung: Klassifikationskandidaten

Datum: 30.10.2026. Ausgangscommit acd927c, SCE-Request 27193b868a704c368efd2157a832a0f6.

## Ergebnis

Der Patch ist als experimentelles, nur lesendes Kandidatenwerkzeug sinnvoll und zur ?bernahme empfohlen. Kein best?tigter Implementierungsfehler im gepr?ften Umfang und keine erfundenen zentralen BM25-Ergebnisse gefunden. Das best?tigt weder die Absicht des urspr?nglichen Modells noch alle gelieferten Modellmessungen. Die Suchqualit?t reicht nicht f?r automatische Zuordnungen oder Vollst?ndigkeitsurteile.

## Tats?chlich lokal ausgef?hrt

- Alle 17 neuen Dateien vor Anwendung auf sichere Zielpfade, Nichtexistenz und Payload-SHA-256 gepr?ft. Keine vorhandenen Dateien ?berschrieben; kein Diff unter data/ oder sources/.
- Alle 50 gelieferten Tests bestanden (43 Daten-/Such-/Embedding-Infrastrukturtests und sieben Evaluationstests). Embeddingtests verwenden kontrollierte Testencoder beziehungsweise nachgebildete Laufzeitkomponenten; sie beweisen keine echte Modellqualit?t.
- JRC-Definitionsvorbereitung aus dem vorhandenen, hashgepr?ften Original erfolgreich: 365 Klassen. Gepr?fte Abgrenzungen G21/G221 und W171/W172 einschlie?lich Seitenfortsetzungen vorhanden. Alle sieben im Patch transkribierten Bildtextzeilen zus?tzlich anhand gerenderter Originalausschnitte visuell verglichen; sichtbarer Wortlaut ist nachvollziehbar. Keine visuelle Vollabnahme aller 365 Zellen.
- Die vollst?ndige lexikalische Evaluation mit 24 F?llen ausgef?hrt. Alle 24 Suchtexte und vollst?ndigen Top-10-Klassenranglisten stimmen exakt mit dem gelieferten Audit ?berein. Quellenfingerabdr?cke wurden durch den Evaluator gepr?ft.
- Holdout: zehn positive Hauptf?lle; Makro-Recall@5 0,30, @10 0,50 und f?nf F?lle mit mindestens einem Referenztreffer unter den ersten zehn. Entwicklung: neun positive Hauptf?lle, Makro-Recall@10 0,50. Vier Negativf?lle werden nicht in diesen Nenner aufgenommen; ein nicht prim?rbelegter Zusatzfall bleibt ausgeschlossen.
- W172 fehlt in beiden entsprechenden Top-10-F?llen tats?chlich. Festmist-Ausnahme F421 erscheint beim gepr?ften Fakt auf BM25-Rang 4. Dies best?tigt Kandidatenr?nge, keine fachliche Pflicht zur Festmistausbringung.
- Tats?chliche CLI-Suche f?r fact-he-d-1-b-fertiliser-solid-manure-2026 zweimal ausgef?hrt: g?ltiges und byteidentisches JSON, jeweils 191366 Bytes. Fehlendes Modell f?hrt zu Nichtnull-Exitcode, leerem stdout und verst?ndlicher Fehlermeldung; kein stiller Fallback oder Download.
- git diff --check ohne Befund. Der erzeugte JRC-Definitionscache liegt ignoriert unter var/ und geh?rt nicht zum Patch.

## Code- und Evaluationsbeurteilung

Die BM25-Suche ist eine einfache Baseline ohne ?bersetzung, Stemming oder Stopwortentfernung. Deutsche Auflagen und englische Definitionen begrenzen ihre Trefferqualit?t. Getrennte Systemranglisten und qualifizierte CAPRI-IDs sind vorhanden. Hybrid alterniert Ranglisten; es ist kein trainierter Reranker.

Suchtext und bestehende Assertions sind im Code getrennt. Vorhandene Assertions werden nicht als Treffer eingeschoben und die ausgew?hlten Referenzcodes werden nicht in die Suchanfrage ?bernommen. Fakten, Modalit?t, Beleg und verkn?pfte Fakten flie?en ein; aus normalen Bestandslabels lassen sich dennoch keine allgemein perfekten, unabh?ngigen Referenzen ableiten. Die kleine kuratierte Fallmenge und ihre Quellenbegr?ndung bleiben pr?fbed?rftig. Ein vor Modellresultaten eingefrorener Holdout ist eine dokumentierte Aussage des Lieferanten, keine hier unabh?ngig nachgewiesene Chronologie.

Explizite Modellvorbereitung, gepinnte Dateihashes und Revision, Query-/Passage-Pr?fixe, ?berpr?fte Cacheidentit?ten und rein lokale Suchpfade sind im Code vorhanden. Der ONNX-Export ist auf eine konkrete quantisierte Variante festgelegt. Plattformkompatibilit?t und Qualit?t anderer Modelle sind dadurch nicht belegt.

## Nicht erneut ausgef?hrt und Grenzen

Keine echten E5-Inferenzl?ufe oder erneute Embedding-/Hybrid-Evaluation lokal durchgef?hrt. tokenizers fehlt in der derzeitigen Python-Umgebung, und die Modellartefakte wurden nicht heruntergeladen. Die gelieferten E5-R?nge, Laufzeiten und Speicherwerte bleiben deshalb fremde dokumentierte Messungen. Keine Behauptung, Embeddings seien allgemein schlechter als BM25; nur f?r die konkret gelieferte kleine Evaluation wurde kein Holdout-Vorteil berichtet.

Die 138 weiteren Tests, alle Offline-Netzwerksperrversuche und der vollst?ndige Katalogvalidator wurden f?r diesen rein erg?nzenden Werkzeugpatch nicht erneut ausgef?hrt. Keine Browser-/Windows-Modellintegration getestet. Keine kanonischen Daten, Assertions oder globalen Definitionen ge?ndert. Keine Korrekturen am gelieferten Programmcode vorgenommen. Noch kein Commit erstellt.
