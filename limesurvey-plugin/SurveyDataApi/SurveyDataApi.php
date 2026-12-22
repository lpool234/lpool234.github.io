<?php
/**
 * SurveyDataApi – LimeSurvey-Plugin
 *
 * Schreibgeschützter, öffentlich erreichbarer JSON-Endpunkt, der nur die
 * freigegebenen Antwortfelder einer Umfrage ausgibt – optional gefiltert.
 *
 * Aufruf:  /index.php?r=surveydataapi/data&survey=<SID>
 * Antwort: {"survey": <SID>, "fields": [...], "responses": [...]}
 *
 * Einstellungen pro Umfrage (Survey-Einstellungen → Plugin-Einstellungen),
 * mit Fallback auf die globalen Plugin-Einstellungen:
 *   allowedFields – kommagetrennte Spaltennamen der Antwort-Tabelle (z.B. "Q7,Q8")
 *   filterField   – optional: nur Antworten mit diesem Feld …
 *   filterValue   – … = diesem Wert werden ausgegeben (z.B. Q9="A")
 */
class SurveyDataApi extends PluginBase
{
    protected $storage = 'DbStorage';
    static protected $name = 'SurveyDataApi';
    static protected $description = 'Read-only, field-whitelisted public JSON endpoint for survey responses.';

    /**
     * Deklariert die Plugin-Einstellungen für das Admin-UI
     * (global: Configuration → Plugins → SurveyDataApi → Einstellungen;
     *  pro Umfrage: Survey → Settings → Plugins → SurveyDataApi).
     */
    protected $settings = [
        'allowedFields' => [
            'type' => 'string',
            'label' => 'Erlaubte Felder (Spaltennamen der Antwort-Tabelle, kommagetrennt, z.B. "Q7,Q8")',
            'default' => '',
        ],
        'filterField' => [
            'type' => 'string',
            'label' => 'Filter-Feld (Spaltenname, leer = kein Filter)',
            'default' => '',
        ],
        'filterValue' => [
            'type' => 'string',
            'label' => 'Filter-Wert (nur Antworten mit filterField = filterValue werden ausgegeben)',
            'default' => '',
        ],
    ];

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
        $event->set("surveysettings.{$this->id}", [
            'name' => get_class($this),
            'settings' => [
                'allowedFields' => [
                    'type' => 'string',
                    'label' => $this->gT('Erlaubte Felder (Spaltennamen, kommagetrennt, z.B. "Q7,Q8")'),
                    'current' => $this->get('allowedFields', 'Survey', $sid, ''),
                ],
                'filterField' => [
                    'type' => 'string',
                    'label' => $this->gT('Filter-Feld (Spaltenname, leer = kein Filter)'),
                    'current' => $this->get('filterField', 'Survey', $sid, ''),
                ],
                'filterValue' => [
                    'type' => 'string',
                    'label' => $this->gT('Filter-Wert (nur Antworten mit filterField = filterValue)'),
                    'current' => $this->get('filterValue', 'Survey', $sid, ''),
                ],
            ],
        ]);
    }

    /**
     * Speichert die umfrage-spezifischen Einstellungen (Survey-Modell).
     */
    public function newSurveySettings()
    {
        $event = $this->getEvent();
        foreach ((array) $event->get('settings') as $name => $value) {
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
        $route = (string) $request->getParam('r', '') . ' ' . (string) $request->getPathInfo();
        if (stripos($route, 'surveydataapi/data') === false) {
            return;
        }

        // 1. Survey-ID
        $sid = (int) $request->getParam('survey', 0);
        if ($sid <= 0) {
            $this->jsonResponse(['error' => 'missing survey'], 400);
        }

        // 2. Einstellungen: pro Umfrage (Survey-Modell), Fallback global
        $allowedFields = (string) $this->get('allowedFields', 'Survey', $sid, null);
        if ($allowedFields === null || $allowedFields === '') {
            $allowedFields = (string) $this->get('allowedFields', null, null, '');
        }
        $filterField = (string) $this->get('filterField', 'Survey', $sid, null);
        if ($filterField === null) {
            $filterField = (string) $this->get('filterField', null, null, '');
        }
        $filterValue = (string) $this->get('filterValue', 'Survey', $sid, null);
        if ($filterValue === null) {
            $filterValue = (string) $this->get('filterValue', null, null, '');
        }

        $allowed = array_values(array_filter(array_map('trim', explode(',', $allowedFields))));
        if (!$allowed) {
            $this->jsonResponse(['error' => 'no fields configured'], 500);
        }

        // 3. Nur Whitelist-Spalten aus der Antwort-Tabelle lesen (read-only)
        $db = Yii::app()->db;
        $table = '{{responses_' . $sid . '}}';
        try {
            $exists = $db->createCommand("SHOW TABLES LIKE 'lime_responses_" . $sid . "'")->queryScalar();
            if (!$exists) {
                $this->jsonResponse(['error' => 'unknown survey'], 404);
            }
            $allowed = $this->mapFields($allowed, $sid);
            if (!$allowed) {
                $this->jsonResponse(['error' => 'no valid fields configured'], 500);
            }

            $query = $db->createCommand()
                ->select(implode(',', $allowed))
                ->from($table)
                ->where('submitdate IS NOT NULL');

            // 4. Optionaler Filter: nur Antworten, bei denen filterField = filterValue
            if ($filterField !== '') {
                $filterField = (string) $this->mapFields([$filterField], $sid)[0] ?? '';
            }
            if ($filterField !== '' && preg_match('/^[A-Za-z0-9_]+$/', $filterField)) {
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
     * Übersetzt Fragecodes (z.B. "Q001") in Tabellenspalten (z.B. "Q7").
     * Systemspalten (id, submitdate, token, …) bleiben unverändert.
     * Ungültige Eingaben werden verworfen.
     */
    protected function mapFields(array $fields, $sid)
    {
        $map = [];
        foreach ($fields as $f) {
            $f = trim((string) $f);
            if ($f === '' || !preg_match('/^[A-Za-z0-9_]+$/', $f)) {
                continue;
            }
            $map[$f] = $f;
        }
        $codes = array_keys($map);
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
        header('Content-Type: application/json');
        header('Access-Control-Allow-Origin: *');
        echo json_encode($data, JSON_UNESCAPED_UNICODE);
        Yii::app()->end();
    }
}
