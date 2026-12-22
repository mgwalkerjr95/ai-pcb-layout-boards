#!/bin/zsh
# fr.sh passes
mkdir -p $TMPDIR/frhome; cd $TMPDIR/frhome
rm -f $TMPDIR/r.ses
/opt/homebrew/opt/openjdk@25/bin/java -Djava.awt.headless=true -Djava.io.tmpdir=$TMPDIR/frhome -Duser.home=$TMPDIR/frhome -jar ./tools/freerouting/freerouting.jar -de $TMPDIR/r.dsn -do $TMPDIR/r.ses -mp ${1:-20} -mt 1 --gui.enabled=false --router.optimizer.enabled=false --usage_and_diagnostic_data.disable_analytics=true > $TMPDIR/fr.log 2>&1
tail -15 $TMPDIR/fr.log; ls -la $TMPDIR/r.ses
