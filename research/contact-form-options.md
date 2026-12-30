# Kontaktformular auf der statischen GitHub-Pages-Site: Optionen und Anforderungen

> Recherche vom 30.12.2026 · ausschliesslich Primärquellen: offizielles LimeSurvey-Handbuch (limesurvey.org/manual), die offizielle generierte API-Referenz (api.limesurvey.org), der LimeSurvey-Quellcode (github.com/LimeSurvey/LimeSurvey), GitHub-Docs, die offiziellen Docs der Form-Backends (Formspree, FormSubmit, Forminit/getform), Fedlex (revDSG), EDÖB/BJ sowie dataprivacyframework.gov. Jede Aussage ist mit der Quell-URL belegt; Repo-interne Befunde (index.html, Plugin-Quellcode) sind als solche markiert.

**Kontext:** Die statische Site jungegrueneluzern.ch (Repo-Root `index.html`, Branch `updates`, Hosting über GitHub Pages via `lpool234/lpool234.github.io`) hat im Abschnitt `#kontakt` ein reines HTML-Formular ohne Backend. Ziel: Wege, wie dieses Formular tatsächlich funktioniert. Bestehende Bausteine: LimeSurvey-Instanz auf `https://survey.buchon.ch` (lokal auch via Docker), das Plugin `limesurvey-plugin/JgLuPledgeApi/` (read-only JSON-Endpunkt `index.php?r=jglupledgeapi/data&survey=<SID>`) und ein bereits per iframe eingebettetes LimeSurvey-Survey im Unterstützen-Abschnitt (`index.html:199`).

---

## 1. Status quo: Was das Formular heute tut

Das Formular in `index.html:239-257` hat `action="#" method="post"` und **kein** `mailto:`, **keinen** JS-Handler (`maline.js` enthält keinen Formular-/Fetch-Code) und **kein** Backend:

- `action="#"` bedeutet: Beim Abschicken sendet der Browser einen **POST auf die eigene Seiten-URL** (die GitHub-Pages-URL des Kandidatinnen-Seite). Dort werden die Felder `name`, `email`, `betreff`, `nachricht` als POST-Body gesendet — aber GitHub Pages ist reines Static Hosting und beantwortet POST mit **„405 Method Not Allowed“**; es gibt serverseitige Formularverarbeitung nicht. (Quellen: https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages ; https://docs.github.com/en/pages)
- Lokal unter `serve.py` (ein `http.server.SimpleHTTPRequestHandler`) würde der POST ebenfalls nicht verarbeitet — `SimpleHTTPRequestHandler` implementiert nur GET/HEAD. (Repo-Befund: `serve.py`; Python-stdlib-Doku: https://docs.python.org/3/library/http.server.html)

**Fazit:** Heute landet jede abgeschickte Nachricht im Nirgendwo (405-Fehlerseite auf GitHub Pages). Es gibt keinen mailto-Fallback.

---

## 2. Option A: Eigene LimeSurvey-Instanz + JgLuPledgeApi / RemoteControl / E-Mail-Benachrichtigungen

### 2.1 JgLuPledgeApi-Plugin (bereits im Repo) — nur lesend

Das vorhandene Plugin `limesurvey-plugin/JgLuPledgeApi/JgLuPledgeApi.php` ist ein **schreibgeschützter Lese-Endpunkt**: Es beantwortet `index.php?r=jglupledgeapi/data&survey=<SID>` mit whitelisten-gefilterten Antwortdaten (`{"survey", "fields", "responses"}`) und setzt bewusst `Access-Control-Allow-Origin: *` (Repo-Befund: `jsonResponse()` im Plugin-Quellcode). Es kann **keine Formulardaten empfangen** — für einen Kontaktformular-Eingang ist es nicht geeignet. Es bleibt nützlich, um z. B. eine Dankes-/Bestätigungsseite oder Zähler anzuzeigen.

### 2.2 RemoteControl 2 API zum Einspielen von Antworten (`add_response`)

LimeSurvey bietet in der RemoteControl-2-API (JSON-RPC/XML-RPC) die Methode **`add_response(sSessionKey, iSurveyID, aResponseData)`**, die eine neue Antwort in eine Umfrage einfügt (Feld-Keys = Fragecodes, z. B. `"847366X1X1"`); Rückgabe ist die Response-ID. (Quellen: https://api.limesurvey.org/classes/remotecontrol-handle.html ; https://manual.limesurvey.org/RemoteControl_2_API)

**Erforderlich dafür:**

1. **Aktivierung der RPC-Schnittstelle:** LSRC2 ist standardmässig deaktiviert; aktivieren unter *Global settings → Interfaces* (JSON-RPC empfohlen). Endpunkt: `https://<host>/index.php/admin/remotecontrol`, POST mit `Content-Type: application/json`. (Quellen: https://manual.limesurvey.org/RemoteControl_2_API ; https://manual.limesurvey.org/Global_settings/en)
2. **Session Key:** Jeder Aufruf braucht einen gültigen Session Key aus `get_session_key(username, password)` — die Zugangsdaten eines Admin-Accounts mit entsprechenden Rechten. **Diese Credentials dürfen nicht im clientseitigen JS einer öffentlichen GitHub-Pages-Seite liegen** (sie wären für jeden Besucher sichtbar). (Quellen: https://manual.limesurvey.org/RemoteControl_2_API ; https://api.limesurvey.org/classes/remotecontrol-handle.html)
3. **CORS:** Für einen direkten Browser-Aufruf von `*.github.io`/`jungegrueneluzern.ch` aus müsste LimeSurvey `Access-Control-Allow-Origin` senden — konfigurierbar über `$config['add_access_control_header']` in `application/config/config.php` (Default im RPC-Interface: Header wird gesendet). (Quellen: https://manual.limesurvey.org/Optional_settings/en ; https://github.com/LimeSurvey/LimeSurvey/blob/master/application/config/config-defaults.php)
4. **Umfrage-Struktur:** eine aktivierte Umfrage mit passenden Fragen (Codes als Keys in `aResponseData`), optional Tokens/Anonymität je nach gewünschtem Datenschutz.

**Fazit A (direkt aus dem Browser):** technisch möglich (CORS-Header + `add_response`), aber **sicherheitsmässig nicht vertretbar** — die Admin-Credentials lägen öffentlich im JS. Sinnvoll nur **serverseitig** (GitHub Actions / Cron / kleiner Proxy), was für ein simples Kontaktformular Overhead ist. (Quellen wie oben)

### 2.3 E-Mail-Benachrichtigungen bei Submission (LimeSurvey-Feature)

Damit Eingaben per Mail bei der Kandidatin ankommen: In den Umfrage-Einstellungen unter **Notifications & data** die Felder *„Send basic admin notification email to“* und *„Send detailed admin notification email to“* (Empfänger, mehrere mit `;` getrennt, Platzhalter wie `{TOKEN:EMAIL}` möglich) setzen; Vorlagen unter *Email templates*. Versand ggf. über SMTP laut globalen E-Mail-Einstellungen (*Global settings → Email*). (Quellen: https://www.limesurvey.org/manual/Notifications_&_data/en ; https://manual.limesurvey.org/Email_templates ; https://manual.limesurvey.org/Global_settings/en)

Das löst die Zustellung, nicht aber das **Einreichen** vom statischen Formular — dafür siehe 2.2 oder Option B.

### 2.4 Plugin-Installation allgemein (falls JgLuPledgeApi o. Ä. aktiviert werden soll)

*Configuration → Plugins → Upload & install* (ZIP hochladen, Danach „Activate“); manuell alternativ Ablegen in `upload/plugins/`. Nur Superadmins sehen den Plugin-Manager; nur vertrauenswürdige Plugins installieren. (Quelle: https://manual.limesurvey.org/Plugin_manager)

---

## 3. Option B: LimeSurvey-Survey als Kontaktformular per iframe (wie der bestehende Unterstützen-Embed)

Der Unterstützen-Abschnitt bettet bereits `https://survey.buchon.ch/index.php/847366?lang=de-easy` per `<iframe>` ein (`index.html:199`) — genau dieser Mechanismus ist offiziell dokumentiert:

1. **Globale Sicherheitseinstellung:** Unter *Global settings → Security* muss **„IFrame embedding allowed“** auf **„Allow“** stehen (Default „Same origin“ erlaubt nur Einbettung auf derselben Domain/Port; LimeSurvey sendet sonst `X-Frame-Options: SAMEORIGIN`). (Quellen: https://www.limesurvey.org/manual/Embed_your_survey_on_a_website ; https://www.limesurvey.org/manual/Global_settings)
2. **Survey-URL:** `https://<host>/index.php/<SID>?lang=<code>` (optional `&token=<TOKEN>`), LimeSurvey über HTTPS. (Quelle: https://www.limesurvey.org/manual/Embed_your_survey_on_a_website)
3. **Einbettung:** `<iframe src="…" …>` wie beim bestehenden Embed; ggf. Session-/CSRF-Cookie-Einstellungen in `config.php` anpassen, wenn die Einbettung cross-domain erfolgt. (Quellen: https://www.limesurvey.org/manual/Embed_your_survey_on_a_website ; https://manual.limesurvey.org/Optional_settings/en)
4. **Zustellung:** E-Mail-Benachrichtigung an die Admin-Adresse einrichten (siehe 2.3), damit jede neue „Kontakt“-Antwort per Mail ankommt; Antworten landen in der LimeSurvey-Response-Tabelle.

**Limitationen:** Look & Feel ist das LimeSurvey-Theme, nicht das Site-Design (nur per iframe-Höhe/Scrolling annäherbar); Laden und Absenden laufen sichtbar auf survey.buchon.ch; DSG-Hinweis/Impressum der Umfrage muss stimmen; bei Deaktivierung des iframe-Embeddings bricht das Formular. (Quellen: https://www.limesurvey.org/manual/Embed_your_survey_on_a_website)

---

## 4. Option C: Drittanbieter-Form-Backends für statische Sites

GitHub Pages selbst kann keine Formulare verarbeiten — dafür sind Drittanbieter oder ein eigener Backend-Server nötig. (Quelle: https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages)

| Backend | Was nötig ist | Offizielle Docs |
| --- | --- | --- |
| **Formspree** | Account/Form anlegen, Endpunkt `https://formspree.io/f/<FORM_ID>` als `action` + `method="POST"`; für AJAX (ohne Reload) offizielles `@formspree/ajax` oder eigener `fetch` mit `Accept: application/json` | https://help.formspree.io/articles/building-your-form/building-an-html-form ; https://help.formspree.io/articles/building-your-form/submit-forms-with-javascript-ajax |
| **FormSubmit** | Action `https://formsubmit.co/<empfänger-mail>` (AJAX: `https://formsubmit.co/ajax/<mail>` mit `Accept: application/json`); erster Submit löst Bestätigungsmail an die Empfängeradresse aus; Control-Felder z. B. `_captcha=false`, `_next`, `_subject`, `_autoresponse` | https://formsubmit.app/docs/endpoint ; https://formsubmit.app/docs/ajax-javascript ; https://formsubmit.app/docs/control-fields |
| **Forminit (ehem. getform)** | Form anlegen, Endpunkt `https://forminit.com/f/<formId>` (alte `getform.io/f/<id>`-Links funktionieren weiter); Felder mit `fi-<block>-<name>` benennen; optional API-Key im Header `X-API-KEY`; Spam-Schutz (Honeypot, Turnstile, reCAPTCHA v3, Rate-Limit) | https://docs.getform.io/features/getform-api/submission-endpoint/ ; https://docs.getform.io/features/spam-filtering/recaptcha-v3 ; https://docs.getform.io/ |

**Datenschutz für eine Schweizer politische Site (DSG/ePrivacy, EU-US/Swiss-US DPF):**

- In der Schweiz gilt seit **1.9.2023 das revidierte DSG (SR 235.1)** (mit DSV SR 235.11); Aufsicht: EDÖB; Angemessenheitsbeschlüsse für Drittländer fällt der Bundesrat. (Quellen: https://www.fedlex.admin.ch/eli/cc/2022/491/de ; https://www.bj.admin.ch/de/neues-datenschutzrecht)
- Für USA-Transfers: Der Bundesrat hat die Angemessenheit des **Swiss-US Data Privacy Framework** anerkannt (wirksam für Transfers aus der Schweiz ab **15.9.2024**); zertifizierte US-Unternehmen sind in der offiziellen DPF-Liste prüfbar. (Quellen: https://www.dataprivacyframework.gov/s/article/Swiss-US-Data-Privacy-Framework ; https://www.dataprivacyframework.gov/list)
- Formular-Daten sind Personendaten; über ePrivacy/DSG sind Zweckbindung, Datenschutzerklärung auf der Site und ggf. Einwilligung (Newsletter ≠ Kontaktformular) zu beachten. (Quelle: https://eur-lex.europa.eu/eli/dir/2002/58/oj)
- Formspree (US, Hosting AWS US) ist laut offizieller DPF-Liste **nicht (mehr) zertifiziert** („Inactive – Withdrawal“) — für Swiss-US-DPF-Deckung nicht geeignet; SCCs/TIA dann nötig. (Quellen: https://www.dataprivacyframework.gov/list ; https://formspree.io/legal/privacy-policy/ ; https://formspree.io/security/)
- Praxishinweis: Vor Einsatz Datenschutzerklärung der Site um das Formular-Backend ergänzen (Verantwortlicher, Zweck, Empfänger, Drittland-Transfermechanismus).

---

## 5. Empfehlung für dieses Repo

**Option B (LimeSurvey-iframe) als primärer Weg**, weil die Infrastruktur bereits existiert und datenschutzrechtlich unproblematisch ist (Daten bleiben auf der eigenen Schweizer LimeSurvey-Instanz, kein Drittland-Transfer):

1. Neue LimeSurvey-Umfrage „Kontakt“ anlegen (Fragen: Name, E-Mail, Betreff, Nachricht; E-Mail als Pflichtfeld), aktivieren.
2. *Global settings → Security*: „IFrame embedding allowed“ = **Allow** (einmalig; gilt auch für den bestehenden Unterstützen-Embed, der damit stabiler wird).
3. Unter *Notifications & data* Basic/Detailed-Admin-Benachrichtigung an die gewünschte E-Mail-Adresse; SMTP in den globalen E-Mail-Einstellungen konfigurieren.
4. In `index.html` `#kontakt` das bestehende `<form action="#" method="post">` durch ein `<iframe src="https://survey.buchon.ch/index.php/<SID>?lang=de"> … </iframe>` ersetzen (analog `index.html:199`).
5. Optional: JgLuPledgeApi-Endpunkt behalten, um z. B. eine öffentliche „Danke“-Zählung anzuzeigen — das Plugin bleibt read-only.

**Fallback/Alternative:** Option C (FormSubmit ohne Account oder Formspree mit Account), wenn das Kontaktformular im Site-Design bleiben soll — dann Datenschutzerklärung ergänzen und Swiss-US-DPF-Status des Anbieters auf https://www.dataprivacyframework.gov/list prüfen (Formspree derzeit nicht zertifiziert).

**Nicht empfohlen:** Option A mit `add_response` direkt aus dem Browser (Admin-Credentials würden im öffentlichen JS liegen); serverseitiges `add_response` (GitHub Actions/Cron) nur, wenn ohnehin regelmässig Responses abgeholt werden.

---

## Quellenverzeichnis (Primärquellen)

- LimeSurvey Manual: https://manual.limesurvey.org/RemoteControl_2_API · https://manual.limesurvey.org/Plugin_manager · https://manual.limesurvey.org/Optional_settings/en · https://manual.limesurvey.org/Global_settings/en · https://manual.limesurvey.org/Email_templates · https://www.limesurvey.org/manual/Embed_your_survey_on_a_website · https://www.limesurvey.org/manual/Notifications_&_data/en
- LimeSurvey API-Referenz: https://api.limesurvey.org/classes/remotecontrol-handle.html
- LimeSurvey Quellcode: https://github.com/LimeSurvey/LimeSurvey/blob/master/application/config/config-defaults.php
- GitHub Pages: https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages
- Form-Backends: https://help.formspree.io/articles/building-your-form/building-an-html-form · https://help.formspree.io/articles/building-your-form/submit-forms-with-javascript-ajax · https://formsubmit.app/docs/endpoint · https://formsubmit.app/docs/ajax-javascript · https://formsubmit.app/docs/control-fields · https://docs.getform.io/features/getform-api/submission-endpoint/ · https://docs.getform.io/features/spam-filtering/recaptcha-v3
- Datenschutz: https://www.fedlex.admin.ch/eli/cc/2022/491/de · https://www.bj.admin.ch/de/neues-datenschutzrecht · https://www.dataprivacyframework.gov/list · https://www.dataprivacyframework.gov/s/article/Swiss-US-Data-Privacy-Framework · https://eur-lex.europa.eu/eli/dir/2002/58/oj · https://formspree.io/legal/privacy-policy/ · https://formspree.io/security/
- Repo-interne Befunde (keine externen Quellen): `index.html:199,239-257`, `maline.js`, `serve.py`, `limesurvey-plugin/JgLuPledgeApi/JgLuPledgeApi.php`
