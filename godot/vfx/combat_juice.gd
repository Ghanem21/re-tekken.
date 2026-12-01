## CombatJuice — hit sparks + camera punch + soft hitstop / KO / throw / break / launch / perfect / wall / air / danger / wake / side / crouch / jump / kd flash.
##
## Listens to MatchDirector.hit_connected + round_ended. Does not change combat rules.
## Flash α stays soft (HudStyle ≤ ~0.34) so phones read impact / KO / grab / break / launch / perfect / wall / air / danger / wake / side / crouch / jump / kd without wash.
class_name CombatJuice
extends Node

@export var camera_path: NodePath
@export var spark_pool_path: NodePath
@export var flash_rect_path: NodePath

## Tick→seconds for holding soft flash through presentation hitstop.
const TICK_HZ := 60.0

var _camera: Camera3D
var _sparks: HitSparkPool
var _flash: ColorRect

## Camera punch state (applied by host via consume_punch_offset).
var punch_offset: Vector3 = Vector3.ZERO
var punch_fov_boost: float = 0.0
var _punch_vel: Vector3 = Vector3.ZERO
var _punch_time: float = 0.0
var _base_fov: float = 56.0
var _framing_fov: float = 56.0
var _flash_decay: float = 0.22
var _freeze_hold: float = 0.0
var _freeze_alpha: float = 0.0
var _throw_flash_armed: bool = false
var _throw_break_flash_armed: bool = false
var _wall_flash_armed: bool = false
var _juggle_flash_armed: bool = false
var _danger_flash_armed: bool = false
var _wake_flash_armed: bool = false
var _side_flash_armed: bool = false
var _crouch_flash_armed: bool = false
var _jump_flash_armed: bool = false
var _kd_flash_armed: bool = false
## Soft mint dash ghosts — presentation trail only (α ≤ SIDE_TRAIL_ALPHA_MAX).
var _side_trails: Array[MeshInstance3D] = []
var _side_trail_hold: float = 0.0


func _ready() -> void:
	_resolve_exports()
	var director := _match_director()
	if director != null and not director.hit_connected.is_connected(_on_hit_connected):
		director.hit_connected.connect(_on_hit_connected)
	if director != null and not director.round_ended.is_connected(_on_round_ended):
		director.round_ended.connect(_on_round_ended)
	set_process(true)


func _match_director() -> Node:
	## Prefer autoload node path so headless -s smokes still compile/load.
	var tree := get_tree()
	if tree == null:
		return null
	return tree.root.get_node_or_null("MatchDirector")


func bind_presentation(cam: Camera3D, sparks: HitSparkPool, flash: ColorRect = null) -> void:
	_camera = cam
	_sparks = sparks
	_flash = flash
	if _camera != null:
		_framing_fov = _camera.fov
		_base_fov = _framing_fov
	if _flash != null:
		_flash.modulate.a = 0.0
		_flash.mouse_filter = Control.MOUSE_FILTER_IGNORE


func set_framing_fov(fov: float) -> void:
	## Host fight camera updates the resting FOV so punch boost stays relative.
	_framing_fov = fov
	_base_fov = fov


func _resolve_exports() -> void:
	if camera_path != NodePath(""):
		_camera = get_node_or_null(camera_path) as Camera3D
	if spark_pool_path != NodePath(""):
		_sparks = get_node_or_null(spark_pool_path) as HitSparkPool
	if flash_rect_path != NodePath(""):
		_flash = get_node_or_null(flash_rect_path) as ColorRect
	if _camera != null:
		_framing_fov = _camera.fov
		_base_fov = _framing_fov
	if _flash != null:
		_flash.modulate.a = 0.0
		_flash.mouse_filter = Control.MOUSE_FILTER_IGNORE


func _exit_tree() -> void:
	var director := _match_director()
	if director != null and director.hit_connected.is_connected(_on_hit_connected):
		director.hit_connected.disconnect(_on_hit_connected)
	if director != null and director.round_ended.is_connected(_on_round_ended):
		director.round_ended.disconnect(_on_round_ended)


func _on_round_ended(_winner_slot: int) -> void:
	## Soft KO / TIME full-screen flash — capped α so shout stays readable.
	var director := _match_director()
	var reason: StringName = &"ko"
	if director != null:
		var raw = director.get("last_round_end_reason")
		if raw is StringName:
			reason = raw
		elif raw is String:
			reason = StringName(raw)
	_trigger_round_end_flash(reason)


func _trigger_round_end_flash(reason: StringName) -> void:
	if _flash == null:
		return
	var tint: Color
	var alpha: float
	if reason == &"time":
		tint = HudStyle.BANNER_TIME
		alpha = HudStyle.TIME_FLASH_ALPHA
	else:
		# KO + draw share warm KO tint; still soft.
		tint = HudStyle.BANNER_KO
		alpha = HudStyle.KO_FLASH_ALPHA
	alpha = minf(alpha, HudStyle.ROUND_END_FLASH_ALPHA_MAX)
	alpha = minf(alpha, HudStyle.HIT_FLASH_ALPHA_MAX)
	_freeze_alpha = alpha
	_freeze_hold = HudStyle.ROUND_END_FLASH_HOLD
	_flash_decay = HudStyle.ROUND_END_FLASH_DECAY
	_flash.color = Color(tint.r, tint.g, tint.b, 1.0)
	_flash.modulate.a = alpha


func _poll_throw_break() -> void:
	## Deepened mint flash once when both fighters enter throw startup — throw-tech cue.
	var breaking := _any_throw_break()
	if breaking and not _throw_break_flash_armed:
		_trigger_throw_break_flash()
		_throw_break_flash_armed = true
	elif not breaking:
		_throw_break_flash_armed = false


func _poll_throw_telegraph() -> void:
	## Soft rose flash once when a grab enters startup — presentation only.
	## Defer to throw-break mint flash when both fighters tech the window.
	if _any_throw_break():
		_throw_flash_armed = false
		return
	var throwing := _any_throw_startup()
	if throwing and not _throw_flash_armed:
		_trigger_throw_telegraph_flash()
		_throw_flash_armed = true
	elif not throwing:
		_throw_flash_armed = false


func _fighter_throw_startup(fighter: FighterController) -> bool:
	if fighter == null:
		return false
	if fighter.state != FighterController.FighterState.THROW:
		return false
	var move: MoveDef = fighter.current_move
	if move == null or not move.is_throw:
		return false
	return fighter.move_frame < move.startup


func _any_throw_startup() -> bool:
	var director := _match_director()
	if director == null:
		return false
	var fighters: Array = director.get("fighters")
	if fighters == null or fighters.is_empty():
		return false
	for f in fighters:
		if f == null or not (f is FighterController):
			continue
		if _fighter_throw_startup(f as FighterController):
			return true
	return false


func _any_throw_break() -> bool:
	## Presentation-only mutual throw startup — both LP+LK techs, no rule change.
	var director := _match_director()
	if director == null:
		return false
	var fighters: Array = director.get("fighters")
	if fighters == null or fighters.size() < 2:
		return false
	var count := 0
	for f in fighters:
		if f == null or not (f is FighterController):
			continue
		if _fighter_throw_startup(f as FighterController):
			count += 1
			if count >= 2:
				return true
	return false


func _trigger_throw_telegraph_flash() -> void:
	if _flash == null:
		return
	var tint := HudStyle.THROW_FG
	var alpha := minf(HudStyle.THROW_FLASH_ALPHA, HudStyle.THROW_FLASH_ALPHA_MAX)
	alpha = minf(alpha, HudStyle.HIT_FLASH_ALPHA_MAX)
	_freeze_alpha = alpha
	_freeze_hold = HudStyle.THROW_FLASH_HOLD
	_flash_decay = HudStyle.THROW_FLASH_DECAY
	_flash.color = Color(tint.r, tint.g, tint.b, 1.0)
	_flash.modulate.a = alpha


func _trigger_throw_break_flash() -> void:
	if _flash == null:
		return
	var tint := HudStyle.THROW_BREAK_FG
	var alpha := minf(HudStyle.THROW_BREAK_FLASH_ALPHA, HudStyle.THROW_BREAK_FLASH_ALPHA_MAX)
	alpha = minf(alpha, HudStyle.HIT_FLASH_ALPHA_MAX)
	_freeze_alpha = alpha
	_freeze_hold = HudStyle.THROW_BREAK_FLASH_HOLD
	_flash_decay = HudStyle.THROW_BREAK_FLASH_DECAY
	_flash.color = Color(tint.r, tint.g, tint.b, 1.0)
	_flash.modulate.a = alpha


func _poll_wall_splat() -> void:
	## Soft dusty flash once when a body hits the graybox wall in hitstun/KD.
	var splatting := _any_wall_splat()
	if splatting and not _wall_flash_armed:
		_trigger_wall_splat_flash()
		_wall_flash_armed = true
	elif not splatting:
		_wall_flash_armed = false


func _any_wall_splat() -> bool:
	var director := _match_director()
	if director == null:
		return false
	var fighters: Array = director.get("fighters")
	if fighters == null or fighters.is_empty():
		return false
	for f in fighters:
		if f == null or not (f is FighterController):
			continue
		var fighter := f as FighterController
		if fighter.state != FighterController.FighterState.HITSTUN \
				and fighter.state != FighterController.FighterState.KNOCKDOWN:
			continue
		if fighter.is_on_wall() or HudStyle.near_wall_edge(fighter.global_position.x):
			return true
	return false


func _trigger_wall_splat_flash() -> void:
	if _flash == null:
		return
	var tint := HudStyle.WALL_FG
	var alpha := minf(HudStyle.WALL_FLASH_ALPHA, HudStyle.WALL_FLASH_ALPHA_MAX)
	alpha = minf(alpha, HudStyle.HIT_FLASH_ALPHA_MAX)
	_freeze_alpha = alpha
	_freeze_hold = HudStyle.WALL_FLASH_HOLD
	_flash_decay = HudStyle.WALL_FLASH_DECAY
	_flash.color = Color(tint.r, tint.g, tint.b, 1.0)
	_flash.modulate.a = alpha


func _poll_juggle_airborne() -> void:
	## Deepened sky flash once when a body crosses juggle height — presentation only.
	var juggling := _any_juggle_airborne()
	if juggling and not _juggle_flash_armed:
		_trigger_juggle_flash()
		_juggle_flash_armed = true
	elif not juggling:
		_juggle_flash_armed = false


func _any_juggle_airborne() -> bool:
	var director := _match_director()
	if director == null:
		return false
	var fighters: Array = director.get("fighters")
	if fighters == null or fighters.is_empty():
		return false
	for f in fighters:
		if f == null or not (f is FighterController):
			continue
		var fighter := f as FighterController
		if fighter.state != FighterController.FighterState.HITSTUN \
				and fighter.state != FighterController.FighterState.JUMP:
			continue
		if fighter.is_on_floor():
			continue
		# Wall splat owns the edge cue; skip sky flash there.
		if fighter.is_on_wall() or HudStyle.near_wall_edge(fighter.global_position.x):
			continue
		if HudStyle.is_juggle_height(fighter.global_position.y):
			return true
	return false


func _trigger_juggle_flash() -> void:
	if _flash == null:
		return
	var tint := HudStyle.JUGGLE_FG
	var alpha := minf(HudStyle.JUGGLE_FLASH_ALPHA, HudStyle.JUGGLE_FLASH_ALPHA_MAX)
	alpha = minf(alpha, HudStyle.HIT_FLASH_ALPHA_MAX)
	_freeze_alpha = alpha
	_freeze_hold = HudStyle.JUGGLE_FLASH_HOLD
	_flash_decay = HudStyle.JUGGLE_FLASH_DECAY
	_flash.color = Color(tint.r, tint.g, tint.b, 1.0)
	_flash.modulate.a = alpha


func _poll_danger_hp() -> void:
	## Soft coral flash once when any fighter crosses the low-HP danger edge.
	var danger := _any_danger_hp()
	if danger and not _danger_flash_armed:
		_trigger_danger_flash()
		_danger_flash_armed = true
	elif not danger:
		_danger_flash_armed = false


func _any_danger_hp() -> bool:
	var director := _match_director()
	if director == null:
		return false
	var fighters: Array = director.get("fighters")
	if fighters == null or fighters.is_empty():
		return false
	for f in fighters:
		if f == null or not (f is FighterController):
			continue
		var fighter := f as FighterController
		if HudStyle.is_danger_hp(fighter.health, fighter.get_max_health()):
			return true
	return false


func _trigger_danger_flash() -> void:
	if _flash == null:
		return
	var tint := HudStyle.DANGER_FG
	var alpha := minf(HudStyle.DANGER_FLASH_ALPHA, HudStyle.DANGER_FLASH_ALPHA_MAX)
	alpha = minf(alpha, HudStyle.HIT_FLASH_ALPHA_MAX)
	_freeze_alpha = alpha
	_freeze_hold = HudStyle.DANGER_FLASH_HOLD
	_flash_decay = HudStyle.DANGER_FLASH_DECAY
	_flash.color = Color(tint.r, tint.g, tint.b, 1.0)
	_flash.modulate.a = alpha


func _poll_wakeup() -> void:
	## Soft amber flash once when a fighter enters WAKEUP — presentation only.
	var waking := _any_wakeup()
	if waking and not _wake_flash_armed:
		_trigger_wake_flash()
		_wake_flash_armed = true
	elif not waking:
		_wake_flash_armed = false


func _any_wakeup() -> bool:
	var director := _match_director()
	if director == null:
		return false
	var fighters: Array = director.get("fighters")
	if fighters == null or fighters.is_empty():
		return false
	for f in fighters:
		if f == null or not (f is FighterController):
			continue
		if (f as FighterController).state == FighterController.FighterState.WAKEUP:
			return true
	return false


func _trigger_wake_flash() -> void:
	if _flash == null:
		return
	var tint := HudStyle.WAKE_FG
	var alpha := minf(HudStyle.WAKE_FLASH_ALPHA, HudStyle.WAKE_FLASH_ALPHA_MAX)
	alpha = minf(alpha, HudStyle.HIT_FLASH_ALPHA_MAX)
	_freeze_alpha = alpha
	_freeze_hold = HudStyle.WAKE_FLASH_HOLD
	_flash_decay = HudStyle.WAKE_FLASH_DECAY
	_flash.color = Color(tint.r, tint.g, tint.b, 1.0)
	_flash.modulate.a = alpha


func _poll_sidestep() -> void:
	## Soft mint flash + trail once when a fighter enters DASH — presentation only.
	var stepping := _any_sidestep()
	if stepping and not _side_flash_armed:
		_trigger_side_flash()
		_spawn_side_trails()
		_side_flash_armed = true
	elif not stepping:
		_side_flash_armed = false


func _poll_jump() -> void:
	## Soft violet flash once when a fighter enters JUMP — presentation only.
	## AIR / juggle flash still owns high airborne; this is hop-entry feedback.
	var jumping := _any_jump()
	if jumping and not _jump_flash_armed:
		_trigger_jump_flash()
		_jump_flash_armed = true
	elif not jumping:
		_jump_flash_armed = false


func _any_jump() -> bool:
	var director := _match_director()
	if director == null:
		return false
	var fighters: Array = director.get("fighters")
	if fighters == null or fighters.is_empty():
		return false
	for f in fighters:
		if f == null or not (f is FighterController):
			continue
		if (f as FighterController).state == FighterController.FighterState.JUMP:
			return true
	return false


func _trigger_jump_flash() -> void:
	if _flash == null:
		return
	var tint := HudStyle.JUMP_FG
	var alpha := minf(HudStyle.JUMP_FLASH_ALPHA, HudStyle.JUMP_FLASH_ALPHA_MAX)
	alpha = minf(alpha, HudStyle.HIT_FLASH_ALPHA_MAX)
	_freeze_alpha = alpha
	_freeze_hold = HudStyle.JUMP_FLASH_HOLD
	_flash_decay = HudStyle.JUMP_FLASH_DECAY
	_flash.color = Color(tint.r, tint.g, tint.b, 1.0)
	_flash.modulate.a = alpha


func _poll_knockdown() -> void:
	## Soft rose flash once when a fighter enters KNOCKDOWN — presentation only.
	var downed := _any_knockdown()
	if downed and not _kd_flash_armed:
		_trigger_kd_flash()
		_kd_flash_armed = true
	elif not downed:
		_kd_flash_armed = false


func _any_knockdown() -> bool:
	var director := _match_director()
	if director == null:
		return false
	var fighters: Array = director.get("fighters")
	if fighters == null or fighters.is_empty():
		return false
	for f in fighters:
		if f == null or not (f is FighterController):
			continue
		if (f as FighterController).state == FighterController.FighterState.KNOCKDOWN:
			return true
	return false


func _trigger_kd_flash() -> void:
	if _flash == null:
		return
	var tint := HudStyle.KD_FG
	var alpha := minf(HudStyle.KD_FLASH_ALPHA, HudStyle.KD_FLASH_ALPHA_MAX)
	alpha = minf(alpha, HudStyle.HIT_FLASH_ALPHA_MAX)
	_freeze_alpha = alpha
	_freeze_hold = HudStyle.KD_FLASH_HOLD
	_flash_decay = HudStyle.KD_FLASH_DECAY
	_flash.color = Color(tint.r, tint.g, tint.b, 1.0)
	_flash.modulate.a = alpha


func _any_sidestep() -> bool:
	var director := _match_director()
	if director == null:
		return false
	var fighters: Array = director.get("fighters")
	if fighters == null or fighters.is_empty():
		return false
	for f in fighters:
		if f == null or not (f is FighterController):
			continue
		if (f as FighterController).state == FighterController.FighterState.DASH:
			return true
	return false


func _trigger_side_flash() -> void:
	if _flash == null:
		return
	var tint := HudStyle.SIDE_FG
	var alpha := minf(HudStyle.SIDE_FLASH_ALPHA, HudStyle.SIDE_FLASH_ALPHA_MAX)
	alpha = minf(alpha, HudStyle.HIT_FLASH_ALPHA_MAX)
	_freeze_alpha = alpha
	_freeze_hold = HudStyle.SIDE_FLASH_HOLD
	_flash_decay = HudStyle.SIDE_FLASH_DECAY
	_flash.color = Color(tint.r, tint.g, tint.b, 1.0)
	_flash.modulate.a = alpha


func _spawn_side_trails() -> void:
	## Soft capsule ghosts behind dashers — trail α ≤ ~0.34, no emission glow.
	_clear_side_trails()
	var director := _match_director()
	if director == null:
		return
	var fighters: Array = director.get("fighters")
	if fighters == null or fighters.is_empty():
		return
	var host: Node = get_parent()
	if host == null:
		host = self
	var base_a := minf(HudStyle.SIDE_TRAIL_ALPHA, HudStyle.SIDE_TRAIL_ALPHA_MAX)
	base_a = minf(base_a, HudStyle.HIT_FLASH_ALPHA_MAX)
	var tint := HudStyle.SIDE_FG
	for f in fighters:
		if f == null or not (f is FighterController):
			continue
		var fighter := f as FighterController
		if fighter.state != FighterController.FighterState.DASH:
			continue
		var dash_dir := fighter.facing
		if absf(fighter.velocity.x) > 0.05:
			dash_dir = signf(fighter.velocity.x)
		for i in 2:
			var ghost := MeshInstance3D.new()
			ghost.name = "SideTrail_%d_%d" % [fighter.player_slot, i]
			var mesh := CapsuleMesh.new()
			mesh.radius = 0.26
			mesh.height = 1.35
			ghost.mesh = mesh
			var mat := StandardMaterial3D.new()
			mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			mat.albedo_color = Color(tint.r, tint.g, tint.b, base_a * (1.0 - float(i) * 0.35))
			mat.emission_enabled = false
			ghost.material_override = mat
			ghost.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			host.add_child(ghost)
			ghost.global_position = fighter.global_position \
				- Vector3(dash_dir * (0.38 + float(i) * 0.42), -0.05, 0.0)
			_side_trails.append(ghost)
	_side_trail_hold = HudStyle.SIDE_TRAIL_HOLD


func _clear_side_trails() -> void:
	for ghost in _side_trails:
		if ghost != null and is_instance_valid(ghost):
			ghost.queue_free()
	_side_trails.clear()
	_side_trail_hold = 0.0


func _tick_side_trails(delta: float) -> void:
	if _side_trails.is_empty():
		return
	if _side_trail_hold > 0.0:
		_side_trail_hold = maxf(0.0, _side_trail_hold - delta)
		var fade := clampf(_side_trail_hold / maxf(HudStyle.SIDE_TRAIL_HOLD, 0.01), 0.0, 1.0)
		var peak := minf(HudStyle.SIDE_TRAIL_ALPHA, HudStyle.SIDE_TRAIL_ALPHA_MAX)
		for i in _side_trails.size():
			var ghost := _side_trails[i]
			if ghost == null or not is_instance_valid(ghost):
				continue
			var mat := ghost.material_override as StandardMaterial3D
			if mat == null:
				continue
			var layer := 1.0 - float(i % 2) * 0.35
			mat.albedo_color.a = peak * layer * fade
		return
	_clear_side_trails()


func _poll_crouch() -> void:
	## Soft steel flash once when a fighter enters presentation crouch — no rule change.
	var ducking := _any_crouch()
	if ducking and not _crouch_flash_armed:
		_trigger_crouch_flash()
		_crouch_flash_armed = true
	elif not ducking:
		_crouch_flash_armed = false


func _any_crouch() -> bool:
	var director := _match_director()
	if director == null:
		return false
	var fighters: Array = director.get("fighters")
	if fighters == null or fighters.is_empty():
		return false
	for f in fighters:
		if f == null or not (f is FighterController):
			continue
		if (f as FighterController).is_presentation_crouch():
			return true
	return false


func _trigger_crouch_flash() -> void:
	if _flash == null:
		return
	var tint := HudStyle.CROUCH_FG
	var alpha := minf(HudStyle.CROUCH_FLASH_ALPHA, HudStyle.CROUCH_FLASH_ALPHA_MAX)
	alpha = minf(alpha, HudStyle.HIT_FLASH_ALPHA_MAX)
	_freeze_alpha = alpha
	_freeze_hold = HudStyle.CROUCH_FLASH_HOLD
	_flash_decay = HudStyle.CROUCH_FLASH_DECAY
	_flash.color = Color(tint.r, tint.g, tint.b, 1.0)
	_flash.modulate.a = alpha


func _on_hit_connected(
	attacker_slot: int,
	defender_slot: int,
	damage: float,
	blocked: bool,
	impact_point: Vector3 = Vector3.ZERO,
	is_launcher: bool = false,
	is_counter: bool = false,
	is_perfect: bool = false
) -> void:
	var strength := clampf(damage / 120.0, 0.35, 1.25)
	if blocked:
		strength *= 0.55
	if is_launcher:
		strength = maxf(strength, 0.95)
	if is_counter and not blocked:
		strength = maxf(strength, 0.85)
	if is_perfect and blocked:
		strength = maxf(strength, 0.7)

	var at := impact_point
	if at == Vector3.ZERO:
		at = _fallback_impact(defender_slot)

	if _sparks != null:
		_sparks.spawn(at, blocked, strength)

	_trigger_camera_punch(attacker_slot, strength, blocked)
	_trigger_flash(blocked, strength, is_launcher, is_counter, is_perfect)


func _fallback_impact(defender_slot: int) -> Vector3:
	var director := _match_director()
	if director == null:
		return Vector3.ZERO
	var fighters: Array = director.get("fighters")
	if defender_slot >= 0 and defender_slot < fighters.size():
		var f = fighters[defender_slot]
		if f != null and f is Node3D:
			return (f as Node3D).global_position + Vector3(0.0, 1.05, 0.0)
	return Vector3.ZERO


func _trigger_camera_punch(attacker_slot: int, strength: float, blocked: bool) -> void:
	## Soft phone punch — capped translation + FOV so hits read without nausea.
	var s := clampf(strength, 0.0, 1.0)
	var dir := 1.0 if attacker_slot == 0 else -1.0
	var amount := (
		FightCamera.BLOCK_PUNCH_AMOUNT
		if blocked
		else lerpf(FightCamera.PUNCH_AMOUNT_MIN, FightCamera.PUNCH_AMOUNT_MAX, s)
	)
	_punch_vel = Vector3(dir * amount * 0.35, amount * 0.55, amount * 0.85)
	_punch_time = (
		FightCamera.BLOCK_PUNCH_TIME
		if blocked
		else lerpf(FightCamera.PUNCH_TIME_MIN, FightCamera.PUNCH_TIME_MAX, s)
	)
	var fov := (
		FightCamera.BLOCK_PUNCH_FOV
		if blocked
		else lerpf(FightCamera.PUNCH_FOV_MIN, FightCamera.PUNCH_FOV_MAX, s)
	)
	## Soft outer FOV cap — FightCamera punch stays nausea-safe; FREEZE headroom ≤4.0.
	punch_fov_boost = minf(fov, FightCamera.PUNCH_FOV_MAX)
	punch_fov_boost = minf(punch_fov_boost, HudStyle.FREEZE_FLASH_FOV_MAX)


func _trigger_flash(
	blocked: bool,
	strength: float,
	is_launcher: bool = false,
	is_counter: bool = false,
	is_perfect: bool = false
) -> void:
	if _flash == null:
		return
	# Soft impact-freeze flash — hold through presentation hitstop, then decay.
	# Hit: warm; counter: lime; launcher: violet; perfect: ice-white; block: ice — ≤ ~0.34.
	var c: Color
	if blocked and is_perfect:
		var perfect_a := minf(HudStyle.PERFECT_FLASH_ALPHA, HudStyle.PERFECT_FLASH_ALPHA_MAX)
		perfect_a = minf(perfect_a, HudStyle.HIT_FLASH_ALPHA_MAX)
		var tint := HudStyle.PERFECT_FG
		c = Color(tint.r, tint.g, tint.b, perfect_a)
		_flash_decay = HudStyle.PERFECT_FLASH_DECAY
	elif blocked:
		var block_a := minf(HudStyle.BLOCK_FLASH_ALPHA, HudStyle.FREEZE_FLASH_ALPHA_MAX)
		c = Color(0.42, 0.84, 1.0, block_a)
		_flash_decay = HudStyle.BLOCK_FLASH_DECAY
	elif is_counter:
		var counter_a := minf(HudStyle.COUNTER_FLASH_ALPHA, HudStyle.COUNTER_FLASH_ALPHA_MAX)
		counter_a = minf(counter_a, HudStyle.HIT_FLASH_ALPHA_MAX)
		var tint := HudStyle.COUNTER_FG
		c = Color(tint.r, tint.g, tint.b, counter_a)
		_flash_decay = HudStyle.COUNTER_FLASH_DECAY
	elif is_launcher:
		var launch_a := minf(HudStyle.LAUNCH_FLASH_ALPHA, HudStyle.LAUNCH_FLASH_ALPHA_MAX)
		launch_a = minf(launch_a, HudStyle.HIT_FLASH_ALPHA_MAX)
		var tint := HudStyle.LAUNCH_FG
		c = Color(tint.r, tint.g, tint.b, launch_a)
		_flash_decay = HudStyle.LAUNCH_FLASH_DECAY
	else:
		var hit_a := lerpf(
			HudStyle.FREEZE_FLASH_ALPHA_MIN,
			HudStyle.FREEZE_FLASH_ALPHA_MAX,
			clampf(strength, 0.0, 1.0)
		)
		# Soft HIT strength floor — HudStyle peer + literal for smoke: lerpf(0.30, 0.34, …)
		hit_a = minf(
			hit_a,
			lerpf(
				HudStyle.HIT_FLASH_ALPHA_MIN,
				HudStyle.HIT_FLASH_ALPHA_MAX,
				clampf(strength, 0.0, 1.0)
			)
		)
		hit_a = minf(hit_a, lerpf(0.30, 0.34, clampf(strength, 0.0, 1.0)))
		## Soft STUN peer cap — STUN/BLOCK/PERFECT floors stay unchanged.
		hit_a = minf(hit_a, HudStyle.STUN_FLASH_ALPHA)
		c = Color(1.0, 0.72, 0.28, hit_a)
		_flash_decay = HudStyle.FREEZE_FLASH_DECAY
	_freeze_alpha = c.a
	if blocked and is_perfect:
		## Deepened just-guard flash hold — phone glance beyond base hitstop.
		_freeze_hold = HudStyle.PERFECT_FLASH_HOLD
	elif is_counter and not blocked:
		## Deepened counter-hit flash hold — phone glance for lime COUNTER cue.
		_freeze_hold = HudStyle.COUNTER_FLASH_HOLD
	elif is_launcher and not blocked:
		## Deepened launch flash hold — phone glance for lift cue.
		_freeze_hold = HudStyle.LAUNCH_FLASH_HOLD
	else:
		## Hitstop-mirrored hold, floored by FREEZE peer glance hold.
		_freeze_hold = maxf(
			_freeze_hold_seconds(blocked, strength, is_launcher),
			HudStyle.FREEZE_FLASH_HOLD
		)
	_flash.color = Color(c.r, c.g, c.b, 1.0)
	_flash.modulate.a = c.a


func _freeze_hold_seconds(blocked: bool, strength: float, is_launcher: bool) -> float:
	## Mirror HitFeel hitstop bands so flash hold matches presentation freeze.
	var ticks := HitFeel.BLOCK_HITSTOP if blocked else HitFeel.BASE_HITSTOP
	if not blocked:
		if strength >= 0.7:
			ticks += 1
		if strength >= 0.95:
			ticks += 1
		if is_launcher:
			ticks += 3
		ticks = clampi(ticks, HitFeel.BASE_HITSTOP, HitFeel.MAX_HITSTOP)
	return float(ticks) / TICK_HZ


func _process(delta: float) -> void:
	_poll_throw_break()
	_poll_throw_telegraph()
	_poll_wall_splat()
	_poll_juggle_airborne()
	_poll_danger_hp()
	_poll_wakeup()
	_poll_sidestep()
	_poll_crouch()
	_poll_jump()
	_poll_knockdown()
	_tick_side_trails(delta)
	if _punch_time > 0.0:
		_punch_time = maxf(0.0, _punch_time - delta)
		punch_offset = punch_offset.lerp(_punch_vel, 0.55)
		_punch_vel = _punch_vel.lerp(Vector3.ZERO, 0.18)
		if _punch_time <= 0.0:
			punch_offset = Vector3.ZERO
			_punch_vel = Vector3.ZERO
			punch_fov_boost = 0.0
	else:
		punch_offset = punch_offset.lerp(Vector3.ZERO, 0.25)
		punch_fov_boost = lerpf(punch_fov_boost, 0.0, 0.2)

	if _flash != null:
		if _freeze_hold > 0.0:
			_freeze_hold = maxf(0.0, _freeze_hold - delta)
			# Soft hold at peak α — readable freeze/KO/throw/break/wall/air/danger, never wash above floors.
			_flash.modulate.a = minf(
				_freeze_alpha,
				minf(
					HudStyle.FREEZE_FLASH_ALPHA_MAX,
					minf(
						HudStyle.ROUND_END_FLASH_ALPHA_MAX,
						minf(
							HudStyle.THROW_FLASH_ALPHA_MAX,
							minf(
								HudStyle.THROW_BREAK_FLASH_ALPHA_MAX,
								minf(
									HudStyle.WALL_FLASH_ALPHA_MAX,
									minf(
										HudStyle.JUGGLE_FLASH_ALPHA_MAX,
										minf(
											HudStyle.DANGER_FLASH_ALPHA_MAX,
											minf(
												HudStyle.LAUNCH_FLASH_ALPHA_MAX,
												minf(
													HudStyle.PERFECT_FLASH_ALPHA_MAX,
													minf(
														HudStyle.WAKE_FLASH_ALPHA_MAX,
														minf(
															HudStyle.SIDE_FLASH_ALPHA_MAX,
															minf(
																HudStyle.CROUCH_FLASH_ALPHA_MAX,
																minf(HudStyle.JUMP_FLASH_ALPHA_MAX, HudStyle.KD_FLASH_ALPHA_MAX)
															)
														)
													)
												)
											)
										)
									)
								)
							)
						)
					)
				)
			)
		elif _flash.modulate.a > 0.001:
			_flash.modulate.a = lerpf(_flash.modulate.a, 0.0, _flash_decay)

	if _camera != null and punch_fov_boost > 0.01:
		_camera.fov = lerpf(
			_camera.fov, _base_fov + punch_fov_boost, FightCamera.PUNCH_FOV_LERP
		)
	elif _camera != null:
		_camera.fov = lerpf(_camera.fov, _base_fov, 0.12)


func consume_punch_offset() -> Vector3:
	return FightCamera.clamp_punch_offset(punch_offset)
