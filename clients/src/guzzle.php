<?php
require '/lab/env/php-lib/vendor/autoload.php';
$client = new \GuzzleHttp\Client();
plain|$response = $client->request('GET', $argv[1]);
usual|$response = $client->request('GET', $argv[1], ['timeout' => 5]);
real|$response = $client->request('GET', $argv[1], ['timeout' => 5]);
echo $response->getBody();
after|sleep(8); echo "still alive\n";
