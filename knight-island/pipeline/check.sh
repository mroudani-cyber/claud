#!/bin/bash
# check.sh : import anything new, then load every script and shader and list what does not compile
source "$(dirname "$0")/../env.sh"; python3 $KI/pipeline/imports.py; python3 $KI/pipeline/gdfix.py $KI/game/scripts/*.gd; cat > $KI/game/.check.gd <<'G'
extends SceneTree
func _init() -> void:
	for f in DirAccess.get_files_at( "res://scripts" ): if f.ends_with( ".gd" ): var s: GDScript = load( "res://scripts/" + f ); if s == null or not s.can_instantiate(): print( "BROKEN ", f )
	quit()
G
timeout 280 $GD --headless --path $KI/game --import 2>&1 | grep "ERROR" -A1 | grep -v "^--" | awk '!s[$0]++' | head -${L:-24}; timeout 60 $GD --headless --path $KI/game -s res://.check.gd 2>&1 | grep "BROKEN\|SCRIPT ERROR" -A1 | awk '!s[$0]++' | head -${L:-24}; rm -f $KI/game/.check.gd; echo checked
