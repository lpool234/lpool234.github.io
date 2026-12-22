<?php
/**
 * JgLuPledgeApi – LimeSurvey-Plugin
 *
 * Schreibgeschützter, öffentlich erreichbarer JSON-Endpunkt, der nur die
 * freigegebenen Antwortfelder einer Umfrage ausgibt – optional gefiltert.
 *
 * Aufruf:  /index.php?r=jglupledgeapi/data&survey=<SID>
 * Antwort: {"survey": <SID>, "fields": [...], "responses": [...]}
 *
 * Einstellungen pro Umfrage (Survey-Einstellungen → Plugin-Einstellungen),
 * mit Fallback auf die globalen Plugin-Einstellungen:
 *   allowedFields – kommagetrennte Fragecodes/Systemspalten (z.B. "Q001,Q002,submitdate")
 *   filterField   – optional: nur Antworten mit diesem Feld …
 *   filterValue   – … = diesem Wert werden ausgegeben (z.B. Q003="A")
 */
class JgLuPledgeApi extends PluginBase
{
    protected $storage = 'DbStorage';
    static protected $name = 'JgLuPledgeApi';
    static protected $description = 'Read-only, field-whitelisted public JSON endpoint for survey responses.';

    /**
     * Deklariert die Plugin-Einstellungen für das Admin-UI
     * (global: Configuration → Plugins → JgLuPledgeApi → Einstellungen;
     *  pro Umfrage: Survey → Settings → Plugins → JgLuPledgeApi).
     */
    protected $settings = [
        'allowedFields' => [
            'type' => 'string',
            'label' => 'Erlaubte Felder (Fragecodes/Systemspalten, kommagetrennt, z.B. "Q001,Q002,submitdate")',
            'default' => '',
        ],
        'filterField' => [
            'type' => 'string',
            'label' => 'Filter-Feld (Fragecode/Spaltenname, leer = kein Filter)',
            'default' => '',
        ],
        'filterValue' => [
            'type' => 'string',
            'label' => 'Filter-Wert (nur Antworten mit filterField = filterValue)',
            'default' => '',
        ],
    ];

    /** Endpunkt-Route, auf die reagiert wird. */
    const ROUTE = 'jglupledgeapi/data';

    /**
     * Systemspalten der Antwort-Tabelle, die freigegeben werden dürfen.
     * Achtung: token/seed sind bewusst NICHT enthalten – der Endpunkt ist öffentlich.
     */
    const SYSTEM_COLS = ['id', 'submitdate', 'lastpage', 'startlanguage', 'startdate', 'datestamp', 'quota_exit'];

    public function init()
    {
        $this->subscribe('beforeControllerAction', 'handleApiRequest');

        // Umfrage-spezifische Einstellungen im Survey-Menü (Plugins-Panel) anzeigen …
        $this->subscribe('beforeSurveySettings');
        // … und speichern.
        $this->subscribe('newSurveySettings');
    }

    /**
     * Wird vom Admin-Panel aufgerufen, um umfrage-spezifische Einstellungen
     * im Plugins-Panel der Umfrage anzuzeigen (analog zum Core-Plugin customToken).
     */
    public function beforeSurveySettings()
    {
        $event = $this->getEvent();
        $sid = (int) $event->get('survey');
        $settings = [];
        foreach (array_keys($this->settings) as $key) {
            $settings[$key] = [
                'type' => $this->settings[$key]['type'],
                'label' => $this->gT($this->settings[$key]['label']),
                'current' => $this->get($key, 'Survey', $sid, ''),
            ];
        }
        $event->set("surveysettings.{$this->id}", [
            'name' => get_class($this),
            'settings' => $settings,
        ]);
    }

    /**
     * Speichert die umfrage-spezifischen Einstellungen (Survey-Modell) –
     * nur die deklarierten Einstellungsnamen werden übernommen.
     */
    public function newSurveySettings()
    {
        $event = $this->getEvent();
        foreach ((array) $event->get('settings') as $name => $value) {
            if (!array_key_exists($name, $this->settings)) {
                continue;
            }
            $this->set($name, $value, 'Survey', $event->get('survey'));
        }
    }

    /**
     * Wird vor jedem Controller-Aufruf ausgeführt; beantwortet unseren Endpunkt
     * und beendet die Anfrage, sobald er adressiert ist.
     */
    public function handleApiRequest()
    {
        $request = Yii::app()->request;
        // Exakter Routen-Match (kein Substring). Massgeblich ist die effektiv
        // aufgelöste Route: bei pathinfo-URLs der Pfad, sonst der r-Parameter.
        // Damit feuert der Handler NICHT auf Admin-Routen, wenn bloss
        // ?r=jglupledgeapi/data angehängt wird (beforeControllerAction läuft vor der Admin-Auth).
        $path = trim((string) $request->getPathInfo(), '/');
        $route = (string) $request->getParam('r', '');
        $effectiveRoute = $path !== '' ? $path : $route;
        if ($effectiveRoute !== self::ROUTE) {
            return;
        }

        // 1. Survey-ID (int-cast: kann nicht in SQL injiziert werden)
        $sid = (int) $request->getParam('survey', 0);
        if ($sid <= 0) {
            $this->jsonResponse(['error' => 'missing survey'], 400);
        }

        // 2. Einstellungen: pro Umfrage (Survey-Modell), Fallback global
        $allowedFields = $this->resolveSetting('allowedFields', $sid);
        $filterFieldRaw = $this->resolveSetting('filterField', $sid);
        $filterValue = $this->resolveSetting('filterValue', $sid);

        $allowed = array_values(array_filter(array_map('trim', explode(',', $allowedFields))));
        if (!$allowed) {
            $this->jsonResponse(['error' => 'no fields configured'], 500);
        }

        // 3. Nur Whitelist-Spalten aus der Antwort-Tabelle lesen (read-only)
        $db = Yii::app()->db;
        try {
            $exists = $db->createCommand("SHOW TABLES LIKE 'lime_responses_" . $sid . "'")->queryScalar();
            if (!$exists) {
                $this->jsonResponse(['error' => 'unknown survey'], 404);
            }

            // Fragecodes und Filter-Feld in einem Durchlauf auflösen
            $allowed = $this->mapFields($allowed, $sid);
            $filterMapped = $filterFieldRaw !== '' ? $this->mapFields([$filterFieldRaw], $sid) : [];
            $filterField = $filterMapped[0] ?? '';
            if (!$allowed) {
                $this->jsonResponse(['error' => 'no valid fields configured'], 500);
            }

            // Nur Spalten auswählen, die in der Antwort-Tabelle tatsächlich existieren
            // (Frage evtl. nach der letzten Aktivierung hinzugekommen).
            $existing = $db->createCommand("SHOW COLUMNS FROM `lime_responses_" . $sid . "`")->queryAll(true, []);
            $existingCols = array_map(function ($c) { return $c['Field']; }, $existing);
            // Q<qid> erweitern auf vorhandene Subquestion-Spalten (Q<qid>_S<n>),
            // falls die Frage Subquestions hat und keine eigene Spalte existiert.
            $expanded = [];
            foreach ($allowed as $col) {
                if (in_array($col, $existingCols, true)) {
                    $expanded[] = $col;
                } elseif (preg_match('/^Q\d+$/', $col)) {
                    foreach ($existingCols as $ec) {
                        if (strpos($ec, $col . '_S') === 0) {
                            $expanded[] = $ec;
                        }
                    }
                }
            }
            $allowed = array_values(array_unique($expanded));
            if (!$allowed) {
                $this->jsonResponse(['error' => 'none of the configured fields exist in the response table'], 500);
            }

            // select() quotet die Spalten selbst; die Namen kommen nur aus SHOW COLUMNS.
            $query = $db->createCommand()
                ->select(implode(',', $allowed))
                ->from('{{responses_' . $sid . '}}')
                ->where('submitdate IS NOT NULL');

            // 4. Optionaler Filter: nur Antworten, bei denen filterField = filterValue.
            //    Spaltenname gequotet, Wert als bound parameter.
            if ($filterField !== '' && in_array($filterField, $existingCols, true)) {
                $query->andWhere($db->quoteColumnName($filterField) . ' = :filterValue')
                      ->bindValue(':filterValue', $filterValue);
            }

            $rows = $query->queryAll();
        } catch (Exception $e) {
            $this->jsonResponse(['error' => 'query failed'], 500);
        }

        $this->jsonResponse(['survey' => $sid, 'fields' => $allowed, 'responses' => $rows]);
    }

    /**
     * Liefert eine Einstellung: zuerst pro Umfrage (Survey-Modell), dann global.
     */
    protected function resolveSetting($key, $sid)
    {
        $value = $this->get($key, 'Survey', $sid, null);
        if ($value === null || $value === '') {
            $value = $this->get($key, null, null, '');
        }
        // Falls mehrere Setting-Zeilen existieren, liefert DbStorage ein Array – erstes Element nehmen.
        if (is_array($value)) {
            $value = $value[0] ?? '';
        }
        return (string) $value;
    }

    /**
     * Übersetzt Fragecodes (z.B. "Q001") in Tabellenspalten (z.B. "Q7").
     * Erlaubte Systemspalten bleiben unverändert; ungültige/unbekannte
     * Eingaben werden verworfen, damit die Abfrage nicht fehlschlägt.
     */
    protected function mapFields(array $fields, $sid)
    {
        $map = [];
        $codes = [];
        foreach ($fields as $f) {
            $f = trim((string) $f);
            if ($f === '' || !preg_match('/^[A-Za-z0-9_]+$/', $f)) {
                continue; // ungültig -> wird verworfen
            }
            if (in_array($f, self::SYSTEM_COLS, true)) {
                $map[$f] = $f;
            } else {
                $codes[] = $f; // Fragecode -> wird unten per bound param nachgeschlagen
            }
        }
        if ($codes) {
            $db = Yii::app()->db;
            $in = implode(',', array_fill(0, count($codes), '?'));
            $qrows = $db->createCommand("SELECT title, qid FROM {{questions}} WHERE sid = ? AND title IN ($in)")
                ->queryAll(true, array_merge([$sid], $codes));
            foreach ($qrows as $r) {
                $map[$r['title']] = 'Q' . $r['qid'];
            }
        }
        $out = [];
        foreach ($fields as $f) {
            $f = trim((string) $f);
            if (isset($map[$f])) {
                $out[] = $map[$f];
            }
        }
        return array_values(array_unique($out));
    }

    protected function jsonResponse(array $data, $status = 200)
    {
        http_response_code($status);
        header('Content-Type: application/json; charset=utf-8');
        header('X-Content-Type-Options: nosniff');
        header('Access-Control-Allow-Origin: *');
        echo json_encode($data, JSON_UNESCAPED_UNICODE | JSON_HEX_TAG | JSON_HEX_AMP | JSON_HEX_APOS | JSON_HEX_QUOT);
        Yii::app()->end();
    }
}
