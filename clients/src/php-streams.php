<?php
real|pcntl_alarm(5);
plain|$homepage = file_get_contents($argv[1]);
usual|$homepage = file_get_contents($argv[1], false, stream_context_create(['http' => ['timeout' => 5]]));
real|$homepage = file_get_contents($argv[1]);
line|pcntl_alarm(5);
line|$homepage = file_get_contents($argv[1]);
line|pcntl_alarm(0);
if ($homepage === false) exit(1);
echo $homepage;
after|sleep(8); echo "still alive\n";
