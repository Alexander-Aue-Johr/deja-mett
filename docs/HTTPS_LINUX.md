# Linux, VS Code und HTTPS · Wartungsstand 10.3.0

## Versionsordner per SSH veröffentlichen

Task **Deja METT: Version per SSH publishen** starten. Als Ordner `auto` für
`0.<Anzahl aller erreichbaren HEAD-Commits>` oder ausdrücklich z. B. `0.109`
eingeben. Die bisherige Veröffentlichung `0.97` entsprach 97 Commits.
Der Arbeitsstand muss vollständig committed sein; eine flache Git-Kopie genügt
nicht. Danach fragt OpenSSH das Passwort direkt im Terminal ab. Das Passwort
wird nicht in VS-Code-Inputs, Argumenten, Umgebungsvariablen oder Dateien abgelegt.
SSH-Schlüssel können die Anmeldung ebenfalls übernehmen.

```powershell
.venv/Scripts/python.exe -B -X utf8 -m tools.publish_site --version auto
```

Der Befehl baut mit `--verify-pdfs`, erstellt ein Archiv mit Datei-Prüfsummen
und überträgt es an `johr@fslr01-bs.ux.thuenen.de`. Ziel ist
`/home/johr/deja-mett/web/0.<Version>`, erreichbar unter
`https://fslr01-bs.ux.thuenen.de/deja-mett/0.<Version>/`.
Bestehende Versionsordner werden nicht überschrieben. Nach Prüfung des Archivs
wird der vollständige neue Ordner atomar freigeschaltet. Startseite und Dienst
bleiben bestehen. `release.json` dokumentiert Version, Commit und Dateihashes.
HTTP-Ressourcen werden vom Server aus geprüft; die öffentliche HTTPS-Prüfung
meldet Zertifikats-/Verbindungsprobleme ausdrücklich und schaltet die Prüfung
nicht ab. Ein Upload kann bereits veröffentlicht sein, auch wenn eine spätere
HTTP-Prüfung fehlschlägt; dann zuerst das Protokoll prüfen statt erneut zu senden.

Mit `--prepare-only` nur bauen und packen, mit `--upload-prepared` danach das
geprüfte Paket desselben HEAD hochladen. Protokolle und Archive liegen unter
`var/publish-<Version>/`. Der Upload enthält nur `web/` und das Release-Manifest,
keine lokale Reviewqueue oder SCE-Arbeitsverzeichnisse.

## 1. Portabfrage in VS Code

Den Ordner **deja-mett** öffnen, nicht nur den ZIP- oder übergeordneten Ordner.
Unter **Terminal → Aufgabe ausführen** steht **Deja METT: Linux / SSH starten (Port wählen)**.
VS Code zeigt vor dem Start das `promptString`-Eingabefeld für den Port an (Standard 8765).
Der Task verwendet einen echten Prozess mit getrennten Argumenten; Leerzeichen im Projektpfad sind erlaubt.
Mit Remote SSH wird Python auf dem Linux-Server gestartet. Dort öffnet der Task keinen Browser.
Der normale Dashboard-Task mit Portabfrage und die Windows-Tasks bleiben erhalten.

Voraussetzung: Python **3.10 oder neuer** als `python3`, alternativ der vorhandene Task mit freier Interpreterwahl.
Ohne VS Code: `./START.sh --port 8765 --no-browser` oder `python3 start.py --port 8765 --no-browser`.
Falls das ZIP-Programm die Ausführungsrechte nicht erhält: `chmod +x START.sh`.
Standardmäßig wird nur an `127.0.0.1` gebunden. VS-Code-Portweiterleitung/SSH-Tunnel
funktionieren damit; eine Portweiterleitung erzeugt allerdings nicht automatisch ein Zertifikat für einen anderen Hostnamen.
`--strict-port` verhindert den sonst möglichen Wechsel auf einen freien Folgeport.

## 2. Was auf dem Linux-Server noch eingerichtet werden muss

**Diese Lieferung ändert keinen Server und enthält keine privaten Schlüssel.**

* Ein auflösbarer DNS-Name (oder eine bewusst verwendete IP-Adresse) für den vorgesehenen Server.
* Ein Zertifikat mit genau diesem DNS-Namen im Subject Alternative Name, passende Zwischenzertifikate
  als PEM-Fullchain und der dazugehörige private PEM-Schlüssel. Bei IP-Aufruf braucht das Zertifikat
  einen passenden IP-SAN. Zertifikate einer internen CA müssen auf den Clients vertraut sein.
* Leserechte des tatsächlich laufenden TLS-Prozesses auf den privaten Schlüssel, aber keine allgemeinen
  Leserechte. Zertifikat und Schlüssel gehören z. B. unter `/etc/deja-mett/tls/`, **niemals unter `web/`**.
  Keine Schlüssel in Git einchecken oder mit dem Projektarchiv verteilen.
* Den gewählten TLS-Port im vorgesehenen Netz erreichbar machen (z. B. 443 oder 8443).
  **Keine unbeschränkte Internetfreigabe**: Das Dashboard besitzt keine Benutzeranmeldung.
  Zugriff auf Institutsnetz/VPN begrenzen oder die institutionelle Authentifizierung vorschalten.
* Erneuerung des Zertifikats organisieren. Bei nginx nach der Erneuerung Konfiguration prüfen und reloaden;
  bei direktem Python-TLS muss der Prozess neu gestartet werden, damit er das neue Zertifikat lädt.

Für Institutsrechner ist ein von der IT bereitgestelltes Zertifikat meist der naheliegende Weg.
Eine öffentliche ACME-CA ist eine Alternative nur bei passender Domainkontrolle und erreichbarer Validierung.
Eine selbstsignierte Datei ist kein Ersatz für eingerichtetes Clientvertrauen; Warnungen nicht einfach umgehen.

## 3. Direkter HTTPS-Start (interner Betrieb / Test)

Beispiel: `mett.example.org` ist ein **Platzhalter** für den Namen im eigenen Zertifikat.
Alle Dateipfade müssen tatsächlich existieren.

```bash
cd /opt/deja-mett
python3 start.py \
  --host 0.0.0.0 --port 8443 --strict-port --no-browser \
  --tls-cert /etc/deja-mett/tls/fullchain.pem \
  --tls-key /etc/deja-mett/tls/privkey.pem \
  --public-url https://mett.example.org:8443/
```

Im Browser `https://mett.example.org:8443/` aufrufen. Der TLS-Port nimmt kein unverschlüsseltes HTTP an.
Eine eventuell vorhandene HTTP-Weiterleitung braucht einen eigenen Listener/Proxy.
Die Bindung an `0.0.0.0` ist ausdrücklich erforderlich, wenn andere Rechner direkt zugreifen sollen;
dafür vorher den Netzzugriff absichern. Für rein lokale Tests die Option `--host` weglassen.

Der zusätzliche Task **Deja METT: Linux HTTPS starten (Port wählen)** fragt Port sowie vorhandene
Zertifikats-/Schlüsselpfade ab und bindet aus Sicherheitsgründen lokal. Für direktes Remote-HTTPS den
obigen Befehl oder eine bewusst angepasste `--host`-Taskkonfiguration verwenden.
Die Task fragt Dateipfade ab, niemals den Inhalt oder ein Passwort des Schlüssels.

Der Starter lädt das Zertifikat vor dem Aufbau des Katalogs. Fehlende, defekte oder nicht passende
Zertifikate führen zum Abbruch, **nicht** zu einem stillen HTTP-Fallback. Unterstützt werden TLS 1.2/1.3
(abhängig von OpenSSL); es wird nicht das erst in Python 3.14 eingeführte HTTPSServer vorausgesetzt.
Auch ein TLS-Client, der seinen Handshake nicht abschließt, blockiert nicht die Annahme weiterer Verbindungen.
Die Anzahl gleichzeitiger Anfragen ist jedoch nicht produktionsmäßig begrenzt; der eingebaute Server ist
kein Ersatz für einen gehärteten Webserver.

Optional: `DEJA_METT_TLS_CERT`, `DEJA_METT_TLS_KEY`, `DEJA_METT_PUBLIC_URL` und `DEJA_METT_PORT` als
Umgebungsvariablen setzen. CLI-Argumente haben Vorrang. Ohne TLS-Parameter bleibt der lokale HTTP-Start erhalten.

## 4. Empfohlen für dauerhaften Mehrbenutzerbetrieb: nginx liefert statisch aus

Die Anwendung braucht zur Laufzeit keine Python-API. `web/` enthält nach dem Katalogaufbau alles für
Dashboard, PDF, JSON, Filter und CSV. Daher kann nginx diesen Ordner direkt per HTTPS ausliefern.
Das vermeidet einen zusätzlichen Backend-Dienst und unterstützt auch Bereichsanfragen für große PDFs.
Die Vorlage liefert `.mjs` ausdrücklich als JavaScript und `.wasm` als WebAssembly aus; diese Zuordnung ist
für den PDF.js-Viewer mit `nosniff` wichtig und darf nicht durch eine pauschale Dateitypregel ersetzt werden.

```bash
cd /opt/deja-mett
python3 -m tools.build_catalog --verify-pdfs
```

Die Vorlage **deploy/nginx-static.conf.example** in die bestehende nginx-Installation einfügen:
Hostname, `root`, Zertifikat und Schlüsselpfad anpassen. Die Vorlage gehört in den `http`-Kontext,
nicht als Ersatz für eine komplette nginx.conf. Andere Sites nicht überschreiben.
Die nginx-Prozesse brauchen Lese-/Durchgangsrechte auf den veröffentlichten Ordner, keine Schreibrechte auf
Quell-JSONs. Das Kopieren nach `/etc/nginx/sites-available/` und Aktivieren über `sites-enabled` ist nur ein
Beispiel für Distributionen, die diese Struktur verwenden.

Danach durch die Serveradministration:

```bash
sudo nginx -t
sudo systemctl reload nginx
```

Port 443 bereitstellen. Der optionale Port-80-Block leitet auf HTTPS um; löschen, wenn Port 80 nicht geöffnet
werden soll. Keine HSTS-Policy wird automatisch eingeschaltet, solange DNS und Zertifikatsvertrauen nicht geklärt sind.
Nach Änderungen an den kanonischen JSON-Daten **den Katalog erneut bauen** und den neuen `web/data/`-Stand
veröffentlichen. `--check` prüft nur und baut ihn nicht neu.

## 5. Alternative: nginx vor dem laufenden Python-Backend

**deploy/nginx-proxy.conf.example** ist eine alternative Site, nicht gleichzeitig mit der statischen Site
aktivieren. Python bleibt ausschließlich auf `127.0.0.1:8765` erreichbar; nginx terminiert TLS auf 443.
Der Browser verwendet nur die HTTPS-Adresse, auch PDF und JSON bleiben auf demselben Ursprung.

```bash
python3 start.py --host 127.0.0.1 --port 8765 --strict-port --no-browser
```

Für Autostart gibt es **deploy/deja-mett.service.example**. Ein unprivilegiertes Konto `dejamett` und die
Projektpfade müssen vorab eingerichtet sein. Der Dienst braucht Schreibrechte für `web/data/`, weil der
Starter diesen Index erzeugt. `--strict-port` ist wichtig: Ein heimlicher Folgeport würde am Proxy vorbeilaufen.
Das TLS-Zertifikat braucht in dieser Variante nur nginx, nicht das Python-Konto. Port 8765 nicht extern öffnen.

## 6. Abnahme und Fehlerdiagnose

* `python3 start.py --check`: Katalog und PDF-Prüfsummen.
* `curl --fail --head https://mett.example.org/`: vertrauenswürdiges Zertifikat und HTTP-Antwort.
* Bei interner Test-CA: `curl --cacert /pfad/zur/ca.pem --fail --head https://mett.example.org/`.
* `ERR_SSL_PROTOCOL_ERROR`: häufig wird ein HTTP-Port als HTTPS angesprochen. Die Adresse muss zum tatsächlich
  gedruckten Listener passen; ein Zertifikat allein macht einen bestehenden HTTP-Listener nicht zu TLS.
* Namensfehler: SAN und tatsächlich eingegebenen Hostnamen prüfen. `--public-url` ändert nur die ausgegebene
  Browseradresse, nicht DNS, Zertifikat oder Bind-Adresse.
* 502 beim Proxy: festen Backend-Port, Prozessstatus und loopback-Verbindung prüfen.
* Nach Zertifikatswechsel Prozess bzw. nginx wie oben neu laden; nach Datenwechsel den Katalog neu bauen.

## Technische Referenzen (offizielle Dokumentation)

- Python http.server: https://docs.python.org/3/library/http.server.html (Warnung: nicht für Produktionsbetrieb empfohlen)
- Python ssl: https://docs.python.org/3/library/ssl.html#ssl.SSLContext.load_cert_chain
- nginx HTTPS: https://nginx.org/en/docs/http/configuring_https_servers.html
- nginx proxy_pass: https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_pass
- VS Code Eingabevariablen: https://code.visualstudio.com/docs/reference/variables-reference#_input-variables
