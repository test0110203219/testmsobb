#!/bin/sh
python /home/site/wwwroot/aux.py &
exec python /opt/functions-worker/worker.py "$@"

