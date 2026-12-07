@echo off
rem Unstable SMP start script (Windows). Put it next to the Fabric server jar.
rem When the server stops (e.g. after /update) it starts again by itself.
rem Close this window during the 10-second wait to stop for real.
set JAR=fabric-server-launch.jar
set RAM=6G
:loop
java -Xms2G -Xmx%RAM% -jar %JAR% nogui
echo Server stopped - starting again in 10 seconds (close this window to quit)...
rem the 10 seconds also give the update time to swap the jar on Windows
timeout /t 10 /nobreak >nul
goto loop
