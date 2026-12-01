## Headless: every CharacterDef c01–c25 has the starter six MoveDefs.
extends SceneTree

const REQUIRED: Array[StringName] = [&"lp", &"rp", &"lk", &"rk", &"launcher", &"special"]


func _initialize() -> void:
	var failed := 0
	var dir := DirAccess.open("res://characters")
	if dir == null:
		push_error("cannot open res://characters")
		quit(1)
		return
	dir.list_dir_begin()
	var name := dir.get_next()
	var checked := 0
	while name != "":
		if dir.current_is_dir() and name.begins_with("c") and name.length() > 3 and name[1].is_valid_int():
			var path := "res://characters/%s/character_def.tres" % name
			var def := load(path) as CharacterDef
			if def == null:
				push_error("failed load %s" % path)
				failed += 1
			else:
				checked += 1
				for mid in REQUIRED:
					var move := def.find_move(mid)
					if move == null:
						push_error("%s missing %s" % [name, String(mid)])
						failed += 1
					elif move.total_frames() <= 0 or move.damage <= 0.0:
						push_error("%s %s invalid frames/damage" % [name, String(mid)])
						failed += 1
		name = dir.get_next()
	dir.list_dir_end()
	if checked < 25:
		push_error("expected 25 character defs, checked %d" % checked)
		failed += 1
	if failed == 0:
		print("roster_kits_smoke: OK (%d)" % checked)
		quit(0)
	else:
		push_error("roster_kits_smoke: %d failure(s)" % failed)
		quit(1)
