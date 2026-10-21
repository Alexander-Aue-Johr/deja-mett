# Lokale SQLite-Laufzeit für das Abfragelabor

sql.js **1.14.2**, kompiliertes SQLite **3.49.1**. Die drei unveränderten Dateien
werden beim Anwenden des SCE-Patches als geprüfte Downloads bezogen:

| Datei | Öffentliche, versionierte Adresse | SHA-256 |
| --- | --- | --- |
| `1.14.2/sql-wasm.js` | https://cdn.jsdelivr.net/npm/sql.js@1.14.2/dist/sql-wasm.js | `f1c84000dbc856c9d87f4f3aabc4d3654bd436165db4be3da13751db3a9c20d7` |
| `1.14.2/sql-wasm.wasm` | https://cdn.jsdelivr.net/npm/sql.js@1.14.2/dist/sql-wasm.wasm | `38c14f6e379210bc942bdc4ebca44e7bfdb4318ecc1c72ca666a28fdce96670a` |
| `1.14.2/LICENSE` | https://cdn.jsdelivr.net/npm/sql.js@1.14.2/LICENSE | `60a3f6e4d7b29b4321359e683b36cf198d24f58e24582070f56e6fa89d5ee2be` |

Der Betrieb lädt diese Dateien ausschließlich lokal und erst beim Öffnen des
Abfragelabors. Keine automatische Aktualisierung und kein CDN-Fallback.
Upstream: https://github.com/sql-js/sql.js · Dokumentation: https://sql.js.org/
Lizenz: MIT, vollständiger Text unter `1.14.2/LICENSE`; SQLite ist gemeinfrei.
