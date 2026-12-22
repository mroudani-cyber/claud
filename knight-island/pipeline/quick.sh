#!/bin/bash
# quick.sh : does every script compile? No import, a few seconds.
source "$(dirname "$0")/../env.sh"; cat > $KI/game/.check.gd <<'G'
extends SceneTree
func _init() -> void:
	for f in DirAccess.get_files_at( "res://scripts" ): if f.ends_with( ".gd" ): var s: GDScript = load( "res://scripts/" + f ); if s == null or not s.can_instantiate(): print( "BROKEN ", f )
	quit()
G
timeout 60 $GD --headless --path $KI/game -s res://.check.gd 2>&1 | grep "BROKEN\|SCRIPT ERROR" -A1 | awk '!s[$0]++' | head -${L:-24}; rm -f $KI/game/.check.gd; echo checked
