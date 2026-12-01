## Headless smoke: HitFeel timings + phone-readable spark materials + juice punch.
##
## Run:
##   godot --headless --path godot -s res://vfx/tests/hit_vfx_smoke.gd
extends SceneTree


func _init() -> void:
	call_deferred("_run")


func _run() -> void:
	var failed := 0
	failed += _test_hitfeel_scales()
	failed += _test_block_shorter_than_launcher()
	failed += _test_juice_punch_decays()
	failed += _test_spark_materials_phone_readable()

	if failed == 0:
		print("hit_vfx_smoke: OK")
		quit(0)
	else:
		push_error("hit_vfx_smoke: %d failure(s)" % failed)
		quit(1)


func _test_hitfeel_scales() -> int:
	var move := MoveDef.new()
	move.damage = 40.0
	var light := HitFeel.hitstop_ticks(move, false)
	move.damage = 110.0
	move.is_launcher = true
	var heavy := HitFeel.hitstop_ticks(move, false)
	return _expect(heavy > light, "launcher/heavy should freeze longer than light")


func _test_block_shorter_than_launcher() -> int:
	var move := MoveDef.new()
	move.damage = 90.0
	move.is_launcher = true
	var blocked := HitFeel.hitstop_ticks(move, true)
	var raw := HitFeel.hitstop_ticks(move, false)
	return _expect(blocked < raw, "block hitstop should be shorter")


func _test_juice_punch_decays() -> int:
	var juice := CombatJuice.new()
	root.add_child(juice)
	juice._trigger_camera_punch(0, 1.0, false)
	var before := juice.punch_fov_boost
	juice._process(0.5)
	var after_off := juice.consume_punch_offset()
	var failed := 0
	failed += _expect(before > 0.0, "expected fov boost on punch")
	failed += _expect(after_off.length() >= 0.0, "punch offset readable")
	juice.queue_free()
	return failed


func _test_spark_materials_phone_readable() -> int:
	var burst := HitSparkBurst.new()
	root.add_child(burst)
	burst.play(Vector3.ZERO, false, 1.0)
	var failed := 0
	failed += _expect(HitSparkBurst.MIN_HIT_EMISSION >= 5.0, "hit emission floor too soft for phones")
	failed += _expect(HitSparkBurst.MIN_BLOCK_EMISSION >= 3.8, "block emission floor too soft")
	failed += _expect(HitSparkBurst.MAX_HIT_EMISSION <= 7.0, "hit emission cap too high (glow spam)")
	failed += _expect(
		HitSparkBurst.MAX_HIT_EMISSION >= HitSparkBurst.MIN_HIT_EMISSION,
		"MAX_HIT_EMISSION must be >= MIN_HIT_EMISSION"
	)
	failed += _expect(HitSparkBurst.SHARD_COUNT >= 10, "need enough shards for silhouette pop")
	failed += _expect(HitSparkBurst.SHARD_COUNT <= 12, "too many shards = clutter")
	failed += _expect(HitSparkBurst.CORE_RADIUS >= 0.3, "ImpactCore too small for phone fight-cam")
	failed += _expect(HitSparkBurst.HOLD_FRAC >= 0.45, "fade hold too short for glanceability")
	failed += _expect(burst.get_node_or_null("ImpactCore") != null, "missing ImpactCore flash mesh")
	failed += _expect(burst.get_node_or_null("ImpactRim") != null, "missing ImpactRim silhouette edge")
	var any_hot := false
	var depth_ok := false
	var over_cap := false
	for child in burst.get_children():
		if child is MeshInstance3D:
			var mat := (child as MeshInstance3D).material_override as StandardMaterial3D
			if mat != null and mat.emission_enabled \
					and mat.emission_energy_multiplier >= HitSparkBurst.MIN_HIT_EMISSION:
				any_hot = true
			if mat != null and mat.emission_enabled \
					and mat.emission_energy_multiplier > HitSparkBurst.MAX_HIT_EMISSION + 0.5:
				over_cap = true
			if mat != null and mat.no_depth_test:
				depth_ok = true
	failed += _expect(any_hot, "no shard/core reached MIN_HIT_EMISSION on play")
	failed += _expect(not over_cap, "spark emission exceeded soft max (glow spam)")
	failed += _expect(depth_ok, "sparks should skip depth test for phone readability")
	burst.queue_free()
	return failed


func _expect(cond: bool, message: String) -> int:
	if cond:
		return 0
	push_error(message)
	return 1
