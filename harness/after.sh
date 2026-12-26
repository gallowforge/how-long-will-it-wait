#!/bin/sh
# after.sh COMMAND...   a script that calls a client and, if that went well, goes on for 8 s
"$@" || exit
sleep 8; echo "still alive"
