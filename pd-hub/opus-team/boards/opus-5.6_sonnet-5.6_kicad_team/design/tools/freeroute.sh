#!/bin/bash
# freeroute.sh in.dsn out.ses passes [threads]
J=$(find "$PWD/work/ext/jre" -name java -type f | head -1)
"$J" -Djava.awt.headless=true -jar work/ext/fr/freerouting.jar --gui.enabled=false -de "$1" -do "$2" -mp "$3" -mt "${4:-4}" 2>&1 | grep -v -i "connection invalid\|NSXPC" | tail -${5:-25}
