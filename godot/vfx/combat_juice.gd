## CombatJuice — hit sparks + camera punch + light presentation freeze feedback.
##
## Listens to MatchDirector.hit_connected. Does not change combat rules.
class_name CombatJuice
extends Node

@export var camera_path: NodePath
@export var spark_pool_path: NodePath
@export var flash_rect_path: NodePath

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


func _ready() -> void:
	_resolve_exports()
	var director := _match_director()
	if director != null and not director.hit_connected.is_connected(_on_hit_connected):
		director.hit_connected.connect(_on_hit_connected)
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


func _on_hit_connected(
	attacker_slot: int,
	defender_slot: int,
	damage: float,
	blocked: bool,
	impact_point: Vector3 = Vector3.ZERO,
	is_launcher: bool = false
) -> void:
	var strength := clampf(damage / 120.0, 0.35, 1.25)
	if blocked:
		strength *= 0.55
	if is_launcher:
		strength = maxf(strength, 0.95)

	var at := impact_point
	if at == Vector3.ZERO:
		at = _fallback_impact(defender_slot)

	if _sparks != null:
		_sparks.spawn(at, blocked, strength)

	_trigger_camera_punch(attacker_slot, strength, blocked)
	_trigger_flash(blocked, strength)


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
	var dir := 1.0 if attacker_slot == 0 else -1.0
	var amount := 0.12 if blocked else lerpf(0.18, 0.42, clampf(strength, 0.0, 1.0))
	_punch_vel = Vector3(dir * amount * 0.35, amount * 0.55, amount * 0.85)
	_punch_time = 0.14 if blocked else lerpf(0.16, 0.28, strength)
	punch_fov_boost = 1.2 if blocked else lerpf(1.8, 4.5, strength)


func _trigger_flash(blocked: bool, strength: float) -> void:
	if _flash == null:
		return
	# Hit keeps soft warm flash (lerpf 0.2→0.34). Block uses a separate ice path —
	# HudStyle.BLOCK_FLASH_ALPHA + slower decay — clearer rim cue, no glow spam.
	var c: Color
	if blocked:
		c = Color(0.42, 0.84, 1.0, HudStyle.BLOCK_FLASH_ALPHA)
		_flash_decay = 0.14
	else:
		c = Color(1.0, 0.72, 0.28, lerpf(0.2, 0.34, strength))
		_flash_decay = 0.22
	_flash.color = Color(c.r, c.g, c.b, 1.0)
	_flash.modulate.a = c.a


func _process(delta: float) -> void:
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

	if _flash != null and _flash.modulate.a > 0.001:
		_flash.modulate.a = lerpf(_flash.modulate.a, 0.0, _flash_decay)

	if _camera != null and punch_fov_boost > 0.01:
		_camera.fov = lerpf(_camera.fov, _base_fov + punch_fov_boost, 0.35)
	elif _camera != null:
		_camera.fov = lerpf(_camera.fov, _base_fov, 0.12)


func consume_punch_offset() -> Vector3:
	return punch_offset
