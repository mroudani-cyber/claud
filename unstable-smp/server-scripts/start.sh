#!/bin/sh
# Unstable SMP start script (Linux/macOS). Put it next to the Fabric server jar.
# When the server stops (e.g. after /update) it starts again by itself.
# Press Ctrl+C during the 10-second wait to stop for real.
JAR="${JAR:-fabric-server-launch.jar}"   # your Fabric server jar's name
RAM="${RAM:-6G}"
while true; do
  java -Xms2G -Xmx"$RAM" -jar "$JAR" nogui
  echo "Server stopped - starting again in 10 seconds (Ctrl+C to quit)..."
  sleep 10
done
