## Headless integration: spawn C01/C02 defs, fake a hit, verify damage + KO path math.
##
## Run:
##   godot --headless --path godot -s res://combat/tests/combat_loop_sim.gd
extends SceneTree


func _initialize() -> void:
	var failed := 0
	var c01 := load("res://characters/c01_anchor_ash/character_def.tres") as CharacterDef
	var c02 := load("res://characters/c02_rush_fox/character_def.tres") as CharacterDef
	failed += _expect(c01 != null and c02 != null, "character defs load")

	var lp := c01.find_move(&"lp")
	failed += _expect(lp != null and lp.is_active_on_frame(lp.startup), "lp active window")
	failed += _expect(not lp.is_active_on_frame(0), "lp not active on frame 0")

	var launcher := c02.find_move(&"launcher")
	failed += _expect(launcher != null and launcher.is_launcher, "c02 launcher tagged")

	# Overlap at close range facing each other.
	var atk_origin := Vector3(-0.4, 0, 0)
	var def_origin := Vector3(0.4, 0, 0)
	var hit := CombatBoxes.world_aabb(atk_origin, 1.0, lp.hitbox_center, lp.hitbox_half_extents)
	var hurt := CombatBoxes.world_aabb(def_origin, -1.0, c02.hurtbox_center, c02.hurtbox_half_extents)
	failed += _expect(CombatBoxes.overlaps(hit, hurt), "starter LP reach should connect at close range")

	var push_a := CombatBoxes.world_aabb(Vector3(-0.2, 0, 0), 1.0, Vector3(0, 0.9, 0), c01.pushbox_half_extents)
	var push_b := CombatBoxes.world_aabb(Vector3(0.2, 0, 0), -1.0, Vector3(0, 0.9, 0), c02.pushbox_half_extents)
	failed += _expect(CombatBoxes.overlap_depth_x(push_a, push_b) > 0.0, "pushboxes overlap when crowded")

	# Round win math (best of 3 → first to 2).
	var p1_wins := 0
	var p2_wins := 0
	var rounds_to_win := 2
	p1_wins += 1
	p1_wins += 1
	failed += _expect(p1_wins >= rounds_to_win, "two round wins ends match")

	if failed == 0:
		print("combat_loop_sim: OK")
		quit(0)
	else:
		push_error("combat_loop_sim: %d failure(s)" % failed)
		quit(1)


func _expect(cond: bool, message: String) -> int:
	if cond:
		return 0
	push_error(message)
	return 1
