## Headless smoke: MoveDef load + AABB overlap math + C01/C02 move tables.
##
## Run:
##   godot --headless --path godot -s res://combat/tests/combat_smoke.gd
extends SceneTree


func _initialize() -> void:
	var failed := 0
	failed += _expect(
		CombatBoxes.overlaps(
			AABB(Vector3(0, 0, 0), Vector3(1, 1, 1)),
			AABB(Vector3(0.5, 0.5, 0.5), Vector3(1, 1, 1))
		),
		"expected overlapping AABBs"
	)
	failed += _expect(
		not CombatBoxes.overlaps(
			AABB(Vector3(0, 0, 0), Vector3(1, 1, 1)),
			AABB(Vector3(3, 0, 0), Vector3(1, 1, 1))
		),
		"expected separated AABBs"
	)

	var a := CombatBoxes.world_aabb(Vector3.ZERO, 1.0, Vector3(0.5, 1.0, 0.0), Vector3(0.25, 0.25, 0.25))
	var b := CombatBoxes.world_aabb(Vector3.ZERO, -1.0, Vector3(0.5, 1.0, 0.0), Vector3(0.25, 0.25, 0.25))
	failed += _expect(a.position.x > 0.0, "facing +1 hitbox should sit on +X")
	failed += _expect(b.position.x < 0.0, "facing -1 hitbox should sit on -X")

	failed += _check_character("res://characters/c01_anchor_ash/character_def.tres", "c01")
	failed += _check_character("res://characters/c02_rush_fox/character_def.tres", "c02")

	if failed == 0:
		print("combat_smoke: OK")
		quit(0)
	else:
		push_error("combat_smoke: %d failure(s)" % failed)
		quit(1)


func _check_character(path: String, expected_id: String) -> int:
	var def := load(path) as CharacterDef
	if def == null:
		push_error("failed to load %s" % path)
		return 1
	var failed := 0
	failed += _expect(def.character_id == expected_id, "%s id mismatch" % path)
	var required: Array[StringName] = [&"lp", &"rp", &"lk", &"rk", &"launcher", &"special"]
	for move_id in required:
		var move := def.find_move(move_id)
		failed += _expect(move != null, "%s missing move %s" % [expected_id, String(move_id)])
		if move != null:
			failed += _expect(move.total_frames() > 0, "%s %s has zero frames" % [expected_id, String(move_id)])
			failed += _expect(move.damage > 0.0, "%s %s has zero damage" % [expected_id, String(move_id)])
	return failed


func _expect(cond: bool, message: String) -> int:
	if cond:
		return 0
	push_error(message)
	return 1
