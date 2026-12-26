<?php
require '/lab/env/php-lib/vendor/autoload.php';
$client = \Symfony\Component\HttpClient\HttpClient::create();
plain|$response = $client->request('GET', $argv[1]);
usual|$response = $client->request('GET', $argv[1], ['timeout' => 5]);
real|$response = $client->request('GET', $argv[1], ['max_duration' => 5]);
echo $response->getContent();
after|sleep(8); echo "still alive\n";
