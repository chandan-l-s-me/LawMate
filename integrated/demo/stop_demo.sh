#!/bin/sh
# Stop the LawMate backend (:8000) and web app (:5173). Ollama is left running;
# add --all to stop it as well.
# Only the listening servers: a plain `lsof -ti tcp:PORT` also matches clients, such as the
# browser that has the app open.
for port in 8000 5173; do
  pids=$(lsof -ti tcp:$port -sTCP:LISTEN)
  [ -n "$pids" ] && kill $pids && echo "Stopped :$port"
done
if [ "${1:-}" = "--all" ]; then
  pkill -f "ollama serve" && echo "Stopped Ollama"
fi
exit 0
