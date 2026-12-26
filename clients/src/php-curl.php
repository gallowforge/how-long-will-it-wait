<?php
$ch = curl_init($argv[1]);
curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
usual|curl_setopt($ch, CURLOPT_TIMEOUT, 5);
real|curl_setopt($ch, CURLOPT_TIMEOUT, 5);
$body = curl_exec($ch);
if ($body === false) { fwrite(STDERR, curl_errno($ch) . ' ' . curl_error($ch) . "\n"); exit(1); }
echo $body;
after|sleep(8); echo "still alive\n";
