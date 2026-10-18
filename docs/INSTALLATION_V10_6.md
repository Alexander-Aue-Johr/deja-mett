# Deja METT 10.6 – bestehende HTTPS-Weiterleitung nutzen

## Update einspielen

Dieses kleine ZIP ist ein Update für den vorhandenen Stand 10.5. Den enthaltenen Ordner `deja-mett` mit dem bisherigen Projektordner zusammenführen und die enthaltenen Anwendungsdateien ersetzen. Nicht den ganzen bisherigen Ordner löschen. Die vorhandene `.vscode/tasks.json`, der Benutzerdienst, PDFs, Klassifikationen und Kommentardateien werden vom Update nicht ersetzt.

Die neue Seite bleibt unter **Nachvollziehen → Zuordnungsabgleich**. Nach dem Update den Dienst neu starten und im Browser einmal mit **Strg+F5** neu laden.

## Kein Schreiben unter `/etc`, keine neue Apache-Regel

Beispiel für einen bereits weitergeleiteten Bereich (Hostnamen anpassen):

```
https://mett.example.org/deja-mett/
```

Apache leitet diesen Bereich an den vorhandenen Python-Server auf Port 8765 weiter. Die Kommentar-API wird unter demselben Bereich aufgerufen:

```
https://mett.example.org/deja-mett/api/review/comments
```

`/api/review/` an der Domainwurzel war der falsche Testpfad. Auch direkt am Python-Server ist die konkrete Route `/api/review/comments`, nicht das Verzeichnis `/api/review/` allein.

Die Anwendung berechnet die Adresse jetzt zuverlässig relativ zur Dashboard-Adresse. Außerdem ist die fehlerhafte Bindung von `fetch` behoben. Beides erfordert keine Änderung an Apache und keinen weiteren offenen Port.

## Öffentliche Adresse einmal beim eigenen Benutzerdienst hinterlegen

Der Python-Server prüft Schreibanfragen. Damit er die HTTPS-Adresse vor dem Reverse Proxy kennt, wird sie ausdrücklich als öffentliche Adresse eingestellt. Das geschieht ausschließlich im eigenen Home-Verzeichnis, nicht unter `/etc`.

Auf dem Linux-Server als derselbe Benutzer wie bisher ausführen:

```bash
mkdir -p ~/.config/systemd/user/deja-mett.service.d
cat > ~/.config/systemd/user/deja-mett.service.d/review-origin.conf <<'EOF'
[Service]
Environment="DEJA_METT_PUBLIC_URL=https://mett.example.org/deja-mett/"
EOF
systemctl --user daemon-reload
systemctl --user restart deja-mett
systemctl --user status deja-mett --no-pager
```

Diese kleine Zusatzdatei verändert weder `ExecStart` noch Port, Arbeitsverzeichnis oder automatische Neustarts. Die bisherigen VS-Code-Tasks bleiben verwendbar. Eine gegebenenfalls bereits vorhandene, selbst angelegte Datei dieses Namens vor dem Ersetzen sichern. Es werden keine Zertifikate, Proxyregeln oder Firewallregeln geändert.

`DEJA_METT_PUBLIC_URL` kann jetzt einen Unterpfad enthalten. Für die Schreibprüfung wird daraus nur die explizit konfigurierte Herkunft (Protokoll und Host/Port) verwendet. Fremde Ursprünge bleiben gesperrt. Die Anwendung vertraut dazu nicht einfach beliebigen Forwarded-Headern und schaltet die Prüfung auch nicht ab.

## Funktion prüfen

Das Dashboard über den oben genannten **`/deja-mett/`-Pfad mit abschließendem Schrägstrich** öffnen. Unter Zuordnungsabgleich Name und einen Testkommentar eingeben. Nach kurzer Pause muss **„Gespeichert“** erscheinen. Neu laden und prüfen, dass der Text wieder da ist.

Ein Lesetest direkt im eigenen Linux-Terminal:

```bash
curl -i http://127.0.0.1:8765/api/review/comments
```

Ein Lesetest in der Browserkonsole, während die HTTPS-Dashboardseite geöffnet ist:

```javascript
window.fetch(new URL("api/review/comments", document.baseURI), {cache: "no-store"})
  .then(async response => console.log(response.status, await response.text()));
```

Erwartet wird **200** mit einem JSON-Objekt, das `clusters` enthält. Für diesen Test ist keine Änderung am Zertifikatsspeicher des Linux-Servers nötig; es wird die bestehende Verbindung des Browsers genutzt. Der Lesetest ersetzt nicht den Speichertest.

## Bei einer Fehlermeldung

- **Apache-HTML mit 404:** Die aufgerufene Adresse prüfen. Sie muss den bestehenden `/deja-mett/`-Bereich und den Endpunkt `api/review/comments` enthalten. Nicht auf die Domainwurzel ausweichen.
- **403 mit Hinweis auf die öffentliche Adresse:** Prüfen, ob der Benutzerdienst die neue Umgebungsvariable geladen hat: `systemctl --user show deja-mett -p Environment`. Nicht die Herkunftsprüfung deaktivieren.
- **503 vom Kommentarspeicher:** Schreibrechte für die vorhandene separate Kommentarablage kontrollieren. Standard ist `var/review-comments.json` im Projektordner, nicht im öffentlich ausgelieferten `web`-Verzeichnis.
- **Alter JavaScript-Fehler:** Nach dem Austausch der Dateien Strg+F5 verwenden und den Dienst neu starten.

Es gibt keinen neuen Kommentarserver neben dem vorhandenen Dienst. Auch die bisherige Einstellung `--host 0.0.0.0` wird vom Update nicht verändert. Zugriffsschutz und Netzfreigaben bleiben wie bisher.

## Rückweg

Zum Entfernen ausschließlich dieser Zusatzkonfiguration die selbst angelegte Datei `~/.config/systemd/user/deja-mett.service.d/review-origin.conf` entfernen, `systemctl --user daemon-reload` und `systemctl --user restart deja-mett` ausführen. Die Daten oder Kommentare sind davon nicht betroffen.

## Prüfung dieses Updates

Der bestehende Prefix-Proxy wurde lokal mit Apache nachgestellt. GET und POST, HTTPS mit Zertifikats- und Hostnamenprüfung sowie die Ablehnung fremder Ursprünge wurden geprüft. Eine funktionierende bestehende Weiterleitung des `/deja-mett/`-Bereichs wird vorausgesetzt; die konkrete öffentliche Adresse kann bei einer anderen Installation entsprechend angepasst werden.
