# Zuordnungsabgleich: Installation und gemeinsames Feedback

## Lokal oder über die vorhandene Python-Anwendung

Nach Installation des vollständigen Projektstands beziehungsweise des Updates den
laufenden Server neu starten. Wie bisher `START.bat` oder die VS-Code-Aufgabe mit
Portabfrage verwenden. Anschließend im Browser hart neu laden (Strg+F5).
Die neue Seite ist über **Nachvollziehen → Zuordnungsabgleich** erreichbar,
direkt auch über `/#reconciliation`.

`start.py` liefert jetzt zusätzlich die API `/api/review/comments` aus. Es werden
keine zusätzlichen Python-Pakete benötigt. Ein typischer Linux-Start ist:

```bash
python3 start.py --host 127.0.0.1 --port 8765 --strict-port --no-browser \
  --public-url https://mett.example.org/ \
  --feedback-file /var/lib/deja-mett/review-comments.json
```

`mett.example.org` durch den echten öffentlichen Hostnamen ersetzen. Bei direktem
HTTPS funktionieren weiterhin `--tls-cert` und `--tls-key`. Für lokale Nutzung
`--public-url` weglassen. Ohne `--feedback-file` wird
`var/review-comments.json` unterhalb des Projektverzeichnisses verwendet.
Der Speicher muss **außerhalb von `web/` und `data/`** liegen; diese Verzeichnisse
werden vom Starter als Speicherziel abgewiesen.

## Wichtig bei bisher rein statischer Auslieferung

HTML, JavaScript und PDF dürfen weiterhin direkt von nginx/Apache kommen. Für
**gemeinsame Kommentare** muss `/api/review/` jedoch an den Python-Prozess
weitergereicht werden. Ohne Backend bleibt die Seite lesbar und meldet den
Speicherfehler ausdrücklich; sie zeigt dann nicht fälschlich „Gespeichert“.
Lokale Entwürfe bleiben im Browser erhalten.

### nginx

Die neue `deploy/nginx-static.conf.example` enthält bereits:

```nginx
location ^~ /api/review/ {
    proxy_pass http://127.0.0.1:8765;
    proxy_set_header Host $http_host;
    proxy_set_header X-Forwarded-Proto $scheme;
    proxy_read_timeout 30s;
    client_max_body_size 64k;
    proxy_no_cache 1;
    limit_except GET POST { deny all; }
}
```

Vor dem Aktivieren die vorhandenen Hostnamen, Zertifikate und Pfade beibehalten
beziehungsweise anpassen; die Vorlage nicht blind über eine bestehende
Produktionskonfiguration kopieren. `proxy_pass` behält hier den vollständigen
`/api/review/…`-Pfad. Quelle: nginx, HTTP proxy module,
https://nginx.org/en/docs/http/ngx_http_proxy_module.html .

### Apache

In den bestehenden HTTPS-VirtualHost, vor allgemeineren Proxy-Regeln, aufnehmen:

```apache
ProxyRequests Off
ProxyPreserveHost On
ProxyPass        "/api/review/" "http://127.0.0.1:8765/api/review/"
ProxyPassReverse "/api/review/" "http://127.0.0.1:8765/api/review/"
<Location "/api/review/">
    LimitRequestBody 65536
</Location>
```

Benötigt `mod_proxy` und `mod_proxy_http`. Die eigenständige Vorlage steht in
`deploy/apache-review-api.conf.example`. Falls bereits das **gesamte Dashboard**
an denselben Python-Server weitergeleitet wird, umfasst diese Weiterleitung
auch den neuen API-Pfad; dann ist keine zusätzliche ProxyPass-Regel nötig.
Quelle: Apache HTTP Server 2.4, mod_proxy und Reverse Proxy Guide,
https://httpd.apache.org/docs/2.4/mod/mod_proxy.html .

## Dateirechte und dauerhafter Betrieb

Die angepasste `deploy/deja-mett.service.example` verwendet `StateDirectory=deja-mett`
und `/var/lib/deja-mett/review-comments.json`. Der Service-Benutzer muss sein
Statusverzeichnis und `web/data` für den Katalogaufbau beschreiben dürfen; die
Quell-JSONs unter `data/` sowie die PDFs benötigen nur Leserechte. Als Beispiel:

```bash
sudo install -d -m 700 -o dejamett -g dejamett /var/lib/deja-mett
```

Den Benutzernamen an die tatsächliche Einrichtung anpassen. Vorhandene
Kommentare bei späteren Updates **nicht löschen oder mit Beispieldateien
überschreiben**. Weder das vollständige Paket noch das Update enthalten eine
vorbefüllte Kommentardatei. Das Statusverzeichnis separat sichern.

Das Dashboard hat weiterhin keine institutionelle Anmeldung. Der eingetragene
Name ist eine Selbstangabe, keine geprüfte Identität. Zugriff auf LAN/VPN oder
bestehende vorgeschaltete Authentifizierung begrenzen; HTTPS allein ist kein
Zugriffsschutz. Der Python-Server bleibt hinter dem Reverse Proxy lokal gebunden.
Die gesamte Kommentar-API einschließlich Lesezugriff muss denselben
Zugriffsschutz wie das Dashboard haben.

## Speicherung (für Administratoren, nicht als zusätzliche Bedienoberfläche)

Ein 800-ms-Debounce fasst Eingaben zusammen. Schreibanfragen je Editor werden
sequenziell abgearbeitet. Der Server bestätigt erst nach atomarem Schreiben.
Ein identischer Retry erzeugt keine zusätzliche Version. Gleichzeitige
Schreibzugriffe werden pro Datei verriegelt; ein veralteter Revisionsstand wird
mit HTTP 409 zurückgewiesen, statt einen fremden neueren Text zu überschreiben.
Jeder Browser hat einen zufälligen Schreibschlüssel. Unterschiedliche
Browserprofile können deshalb eigene Rückmeldungen unter demselben Cluster
hinterlassen, ohne einander zu überschreiben. Aktuelle Rückmeldungen anderer
Personen erscheinen beim erneuten Öffnen der Seite. Ein leer gespeicherter
Kommentar bleibt als aktueller leerer Stand erhalten.

Die private JSON-Datei enthält die aktuellen Fassungen und die jeweils vorherigen
gespeicherten Fassungen mit Name und UTC-Zeitstempel. Die API gibt ausschließlich
die aktuellen Kommentare aus. Es existiert keine Historienroute oder
Historienansicht; die Oberfläche zeigt nach erfolgreichem Schreiben nur den Toast
**„Gespeichert“**. Schreibschlüssel werden auf dem Server nur gehasht gespeichert.

Cross-Origin-Schreibzugriffe, unbekannte Cluster, falsche Content-Types und zu
große Eingaben werden abgewiesen. Namen und Kommentare werden im Dashboard als
Text escaped. Kommentare bleiben lokale Browserentwürfe, bis der Server die
Speicherung bestätigt. Wird der Browser abrupt während einer noch laufenden
Anfrage geschlossen, kann der letzte Entwurf beim Wiederöffnen nochmals zu
speichern sein; ein nicht bestätigter Stand wird nie als erfolgreich gemeldet.

## Daten und fachliche Prüfung

Die Seite liest `web/data/canonical/review/assignment-review.json` als gesonderten
Analysedatensatz. Das Original-Excel liegt unverändert unter `docs/zuordnungsabgleich/`
und als Download unter `web/review/`. Der JSON-Viewer erhält ausschließlich diesen
zusätzlichen ausdrücklich zugelassenen Analysepfad. Er kann keine beliebigen
Dateien lesen. Aktuelle Klassifikationschips bleiben mit den echten kanonischen
Maßnahmen-JSONs verbunden.

Der Übernahmestatus wird beim Öffnen aus dem geladenen Katalog berechnet.
Er prüft die 37 unterschiedlichen Maßnahmenfassungen mit der bevorzugten
Handzuordnung (47 Excel-Einträge). Die dokumentierten Empfehlungen werden mit den
aktuellen CSP-Hauptzuordnungen verglichen, und die 10.3-Änderungsbelege unterscheiden
bereits vorhandene von nachweislich ergänzten Codes. Einträge mit der früheren
Bewertung „Beide zu korrigieren“ werden in den Diskussionsgruppen gezeigt, aber
nicht in die ausdrücklich auf „Handzuordnung“ begrenzte Statussumme eingerechnet.
Eine fachliche Freigabe entsteht weder durch Kommentare noch durch den technischen
Übereinstimmungsstatus. Die Seite schreibt keine Klassifikationen oder Versionen.
