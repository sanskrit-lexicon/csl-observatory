<?php
/* reference_render.php: render dictionary entries from a generated web tree.
 *
 * Usage: php reference_render.php <web dir> <requests.jsonl> <out.jsonl>
 *
 * Reads the generated tree and never writes to it. Each request line is
 * {"key": <slp1 headword>, "filter": <output encoding>, "accent": "yes"|"no"}.
 * Each result line adds "status" (ok | not_found | error | fatal) and "html".
 * A fatal error is recorded and stops the process. The caller restarts it
 * after the failed request, so one bad entry cannot hide the rest.
 */
list(, $web, $requests, $outfile) = $argv;
error_reporting(0);
ini_set('display_errors', '0');
$lines = file($requests, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES);
$out = fopen($outfile, 'ab');
$_SERVER['HTTP_HOST'] = $_SERVER['SERVER_NAME'] = 'localhost';
$_SERVER['REQUEST_URI'] = $_SERVER['SCRIPT_NAME'] = '/webtc/getword.php';
$current = null;

function emit($out, $request, $status, $html) {
    $request['status'] = $status;
    $request['html'] = $html;
    $json = json_encode($request, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_INVALID_UTF8_SUBSTITUTE);
    fwrite($out, $json . "\n");
}

register_shutdown_function(function () use (&$current, $out) {
    if ($current === null) return;
    while (ob_get_level() > 0) ob_end_clean();
    $e = error_get_last();
    // Paths differ between machines, so keep only the first line without them.
    $message = $e ? preg_replace('~ in /.*| in [A-Z]:.*~s', '', strtok($e['message'], "\n")) : 'exit';
    emit($out, $current, 'fatal', $message);
});

chdir("$web/webtc") || exit(3);
ob_start();
require_once 'getwordClass.php';
ob_end_clean();
foreach ($lines as $line) {
    $current = json_decode($line, true);
    $_GET = $_REQUEST = array('key' => $current['key'], 'transLit' => 'slp1',
        'filter' => $current['filter'], 'accent' => $current['accent'], 'noLit' => 'off');
    ob_start();
    try {
        $word = new GetwordClass();
        $status = $word->status ? 'ok' : 'not_found';
        $html = $word->table1;
        // The entry exists, but the display code could not show it.
        if (strpos($html, "class='errmsg'") !== false) $status = 'error';
    } catch (Throwable $e) {
        $status = 'fatal';
        $html = get_class($e) . ': ' . $e->getMessage();
    }
    $printed = ob_get_clean();
    emit($out, $current, $status, $printed . $html);
    $current = null;
}
