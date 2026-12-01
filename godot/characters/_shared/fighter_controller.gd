## FighterController — shared hierarchical state machine for all characters.
##
## Character-specific modules (stance, install, counter) plug in via composition,
## not deep subclass trees. Consumes InputAdapter action streams; advances on
## MatchDirector sim ticks (FixedTick.FIXED_TICK_HZ).
class_name FighterController
extends CharacterBody3D

signal health_changed(current: float, maximum: float)
signal state_changed(new_state: int)

enum FighterState {
	IDLE,
	WALK,
	DASH,
	JUMP,
	ATTACK,
	BLOCK,
	HITSTUN,
	KNOCKDOWN,
	WAKEUP,
	THROW,
	SPECIAL,
	STUN,
}

const GRAVITY: float = 22.0
const DASH_FRAMES: int = 14
const WAKEUP_FRAMES: int = 18
const KNOCKDOWN_FRAMES: int = 36
## Presentation-only just-guard window — early BLOCK frames read as PERFECT (no rule change).
const PERFECT_BLOCK_FRAMES: int = 6

@export var character_def: CharacterDef
@export var player_slot: int = 0
@export var facing: float = 1.0

var state: FighterState = FighterState.IDLE
var health: float = 1000.0
var current_move: MoveDef
var move_frame: int = 0
var stun_frames: int = 0
var dash_frames_left: int = 0
var move_has_hit: bool = false
var spawn_position: Vector3 = Vector3.ZERO
var opponent: FighterController
var input_enabled: bool = true

var _prev_buttons: Dictionary = {}
var _jump_started: bool = false
var _active_boost_applied: bool = false
## Frames spent in BLOCK this hold — used for soft PERFECT cue only.
var block_age_frames: int = 0
## Presentation-only — held down while grounded free stance reads as DUCK cue.
var holding_down: bool = false

## Visual root — color-block silhouette placeholder until authored meshes land.
@onready var visual_root: Node3D = $Visual
@onready var collision: CollisionShape3D = $CollisionShape3D


func _ready() -> void:
	spawn_position = global_position
	apply_character_def(character_def)


## Used by versus after MatchSetup selection (and by _ready for scene defaults).
func apply_character_def(def: CharacterDef) -> void:
	character_def = def
	if character_def != null:
		health = character_def.max_health
	_apply_collision_shape()
	if visual_root != null:
		SilhouetteVisual.build(visual_root, character_def)
	health_changed.emit(health, get_max_health())


func _apply_collision_shape() -> void:
	if collision == null:
		return
	var shape := CapsuleShape3D.new()
	var h := 1.8
	var r := 0.35
	if character_def != null:
		h = maxf(character_def.body_height, 1.2)
		r = maxf(character_def.body_radius, 0.22) * maxf(character_def.bulk, 0.75)
	shape.height = h
	shape.radius = r
	collision.shape = shape
	collision.position = Vector3(0, h * 0.5, 0)


func get_max_health() -> float:
	if character_def != null:
		return character_def.max_health
	return 1000.0


func reset_for_round(origin: Vector3, face: float) -> void:
	global_position = origin
	spawn_position = origin
	facing = face
	velocity = Vector3.ZERO
	health = get_max_health()
	current_move = null
	move_frame = 0
	stun_frames = 0
	dash_frames_left = 0
	move_has_hit = false
	_jump_started = false
	_active_boost_applied = false
	block_age_frames = 0
	holding_down = false
	_prev_buttons.clear()
	_set_state(FighterState.IDLE)
	health_changed.emit(health, get_max_health())


## Called by MatchDirector once per logical tick (before hit resolution).
func sim_tick(_tick: int) -> void:
	var actions: Dictionary = {}
	if input_enabled:
		actions = InputAdapter.get_actions(player_slot)
	else:
		actions = _neutral_actions()

	holding_down = bool(actions.get("down", false))
	_face_opponent_if_free()
	_update_state(actions)
	if state == FighterState.BLOCK:
		block_age_frames += 1
	_apply_locomotion(actions)
	_store_prev_buttons(actions)
	_update_visual_facing()


## Called by MatchDirector after push/hit resolution so active frames stay valid.
func finalize_sim_tick() -> void:
	if state == FighterState.ATTACK or state == FighterState.SPECIAL:
		_finalize_attack_frame()


func _neutral_actions() -> Dictionary:
	return {
		"horizontal": 0.0,
		"up": false,
		"down": false,
		"lp": false,
		"rp": false,
		"lk": false,
		"rk": false,
		"block": false,
		"dash": false,
	}


func _face_opponent_if_free() -> void:
	if opponent == null:
		return
	if state in [FighterState.ATTACK, FighterState.HITSTUN, FighterState.KNOCKDOWN, FighterState.WAKEUP, FighterState.DASH]:
		return
	var dx := opponent.global_position.x - global_position.x
	if absf(dx) > 0.05:
		facing = 1.0 if dx > 0.0 else -1.0


func _update_visual_facing() -> void:
	if visual_root == null:
		return
	visual_root.scale.x = 1.0 if facing >= 0.0 else -1.0


func _set_state(next: FighterState) -> void:
	if state == next:
		return
	if next == FighterState.BLOCK:
		block_age_frames = 0
	elif state == FighterState.BLOCK:
		block_age_frames = 0
	state = next
	state_changed.emit(state)


func _update_state(actions: Dictionary) -> void:
	match state:
		FighterState.IDLE, FighterState.WALK:
			_update_ground_neutral(actions)
		FighterState.BLOCK:
			if stun_frames > 0:
				stun_frames -= 1
				if stun_frames <= 0 and not actions.get("block", false):
					_set_state(FighterState.IDLE)
			elif not actions.get("block", false):
				_set_state(FighterState.IDLE)
			elif _wants_attack(actions):
				_begin_attack(actions)
		FighterState.DASH:
			dash_frames_left -= 1
			if dash_frames_left <= 0:
				_set_state(FighterState.IDLE)
		FighterState.JUMP:
			if is_on_floor() and _jump_started and velocity.y <= 0.0:
				_jump_started = false
				_set_state(FighterState.IDLE)
			elif _wants_attack(actions):
				_begin_attack(actions)
		FighterState.ATTACK, FighterState.SPECIAL, FighterState.THROW:
			if _try_cancel(actions):
				pass
			else:
				_tick_attack_active()
		FighterState.HITSTUN:
			stun_frames -= 1
			if stun_frames <= 0:
				if not is_on_floor():
					_set_state(FighterState.JUMP)
					_jump_started = true
				else:
					_set_state(FighterState.IDLE)
		FighterState.KNOCKDOWN:
			stun_frames -= 1
			velocity.x = move_toward(velocity.x, 0.0, 0.4)
			if stun_frames <= 0:
				stun_frames = WAKEUP_FRAMES
				_set_state(FighterState.WAKEUP)
		FighterState.WAKEUP:
			stun_frames -= 1
			if stun_frames <= 0:
				_set_state(FighterState.IDLE)
		_:
			pass


func _update_ground_neutral(actions: Dictionary) -> void:
	if actions.get("block", false):
		_set_state(FighterState.BLOCK)
		return
	if _edge(actions, "dash"):
		_set_state(FighterState.DASH)
		dash_frames_left = DASH_FRAMES
		return
	if actions.get("up", false) and is_on_floor():
		_set_state(FighterState.JUMP)
		_jump_started = false
		return
	if _wants_attack(actions):
		_begin_attack(actions)
		return
	if absf(float(actions.get("horizontal", 0.0))) > 0.1:
		_set_state(FighterState.WALK)
	else:
		_set_state(FighterState.IDLE)


func _wants_attack(actions: Dictionary) -> bool:
	return _wants_throw(actions) or _edge(actions, "lp") or _edge(actions, "rp") \
		or _edge(actions, "lk") or _edge(actions, "rk")


func _wants_throw(actions: Dictionary) -> bool:
	## Compact throw: LP+LK pressed together (either edge while the other is held).
	var lp := bool(actions.get("lp", false))
	var lk := bool(actions.get("lk", false))
	if not (lp and lk):
		return false
	return _edge(actions, "lp") or _edge(actions, "lk")


func _edge(actions: Dictionary, key: String) -> bool:
	return bool(actions.get(key, false)) and not bool(_prev_buttons.get(key, false))


func _store_prev_buttons(actions: Dictionary) -> void:
	for key in ["lp", "rp", "lk", "rk", "block", "dash", "up", "down"]:
		_prev_buttons[key] = bool(actions.get(key, false))


func _begin_attack(actions: Dictionary) -> void:
	var move_id := _resolve_move_id(actions)
	_start_move(move_id)


func _start_move(move_id: StringName) -> void:
	var move: MoveDef = null
	if character_def != null:
		move = character_def.find_move(move_id)
	if move == null:
		return
	current_move = move
	move_frame = 0
	move_has_hit = false
	_active_boost_applied = false
	if move.is_throw:
		_set_state(FighterState.THROW)
	elif move_id == &"special":
		_set_state(FighterState.SPECIAL)
	else:
		_set_state(FighterState.ATTACK)


func _try_cancel(actions: Dictionary) -> bool:
	if current_move == null:
		return false
	if current_move.cancel_on_hit_only and not move_has_hit:
		return false
	if not current_move.allows_cancel_at(move_frame):
		return false
	if not _wants_attack(actions):
		return false
	var next_id := _resolve_cancel_move_id(actions)
	if next_id == &"":
		return false
	if not current_move.can_cancel_into(next_id):
		return false
	_start_move(next_id)
	return current_move != null and current_move.move_id == next_id


func _resolve_move_id(actions: Dictionary) -> StringName:
	var down := bool(actions.get("down", false))
	# Throw beats normals when LP+LK land together.
	if _wants_throw(actions) and character_def != null and character_def.find_move(&"throw") != null:
		return &"throw"
	# Simplified mobile special / launcher paths (held down + button).
	if down and _edge(actions, "rk"):
		return &"launcher"
	if down and _edge(actions, "lp"):
		return &"special"
	if _edge(actions, "lp"):
		return &"lp"
	if _edge(actions, "rp"):
		return &"rp"
	if _edge(actions, "lk"):
		return &"lk"
	if _edge(actions, "rk"):
		return &"rk"
	return &"lp"


func _resolve_cancel_move_id(actions: Dictionary) -> StringName:
	## Prefer string follow-ups when listed in cancel_into; fall back to normals.
	if current_move == null:
		return &""
	var candidates: Array[StringName] = []
	if _wants_throw(actions):
		candidates.append(&"throw")
	var down := bool(actions.get("down", false))
	if down and _edge(actions, "rk"):
		candidates.append(&"launcher")
	if down and _edge(actions, "lp"):
		candidates.append(&"special")
	if _edge(actions, "lp"):
		candidates.append(&"string_a")
		candidates.append(&"lp")
	if _edge(actions, "rp"):
		candidates.append(&"string_b")
		candidates.append(&"rp")
	if _edge(actions, "lk"):
		candidates.append(&"lk")
	if _edge(actions, "rk"):
		candidates.append(&"string_b")
		candidates.append(&"rk")
	for candidate in candidates:
		if current_move.can_cancel_into(candidate) and character_def != null \
				and character_def.find_move(candidate) != null:
			return candidate
	return &""


func _tick_attack_active() -> void:
	if current_move == null:
		_set_state(FighterState.IDLE)
		return
	if not _active_boost_applied and current_move.is_active_on_frame(move_frame):
		if current_move.active_forward_boost != 0.0:
			velocity.x += facing * current_move.active_forward_boost
		_active_boost_applied = true


func _finalize_attack_frame() -> void:
	if current_move == null:
		return
	if state != FighterState.ATTACK and state != FighterState.SPECIAL and state != FighterState.THROW:
		return
	move_frame += 1
	if move_frame >= current_move.total_frames():
		current_move = null
		move_frame = 0
		move_has_hit = false
		if is_on_floor():
			_set_state(FighterState.IDLE)
		else:
			_set_state(FighterState.JUMP)
			_jump_started = true


func _apply_locomotion(actions: Dictionary) -> void:
	var walk := 3.5
	var dash := 8.0
	var jump_v := 7.0
	if character_def != null:
		walk = character_def.walk_speed
		dash = character_def.dash_speed
		jump_v = character_def.jump_velocity

	var h := float(actions.get("horizontal", 0.0))
	# Convert stick X into stage space: positive = toward +X world.
	# "Forward" relative to facing uses stick toward opponent for walk feel.
	match state:
		FighterState.WALK:
			velocity.x = h * walk
		FighterState.DASH:
			var dash_dir := facing
			if absf(h) > 0.1:
				dash_dir = signf(h)
			velocity.x = dash_dir * dash
		FighterState.BLOCK, FighterState.ATTACK, FighterState.SPECIAL, FighterState.THROW, FighterState.WAKEUP:
			velocity.x = move_toward(velocity.x, 0.0, walk * 0.35)
		FighterState.HITSTUN, FighterState.KNOCKDOWN:
			pass
		FighterState.JUMP:
			if absf(h) > 0.1:
				velocity.x = h * walk * 0.85
		_:
			velocity.x = move_toward(velocity.x, 0.0, walk)

	if not is_on_floor():
		velocity.y -= GRAVITY * FixedTick.FIXED_DELTA
	elif state == FighterState.JUMP and not _jump_started:
		velocity.y = jump_v
		_jump_started = true
	elif state != FighterState.JUMP:
		velocity.y = 0.0

	move_and_slide()


func get_hurtbox_aabb() -> AABB:
	var center := Vector3(0.0, 0.9, 0.0)
	var half := Vector3(0.32, 0.9, 0.28)
	if character_def != null:
		center = character_def.hurtbox_center
		half = character_def.hurtbox_half_extents
	if state == FighterState.KNOCKDOWN or state == FighterState.WAKEUP:
		center = Vector3(0.0, 0.35, 0.0)
		half = Vector3(0.55, 0.35, 0.28)
	return CombatBoxes.world_aabb(global_position, facing, center, half)


func get_pushbox_aabb() -> AABB:
	var half := Vector3(0.38, 0.9, 0.28)
	if character_def != null:
		half = character_def.pushbox_half_extents
	return CombatBoxes.world_aabb(global_position, facing, Vector3(0.0, half.y, 0.0), half)


func get_active_hitbox_aabb() -> AABB:
	if current_move == null or move_has_hit:
		return AABB()
	if state != FighterState.ATTACK and state != FighterState.SPECIAL and state != FighterState.THROW:
		return AABB()
	if not current_move.is_active_on_frame(move_frame):
		return AABB()
	return CombatBoxes.world_aabb(
		global_position,
		facing,
		current_move.hitbox_center,
		current_move.hitbox_half_extents
	)


func can_be_hit() -> bool:
	return state != FighterState.WAKEUP and health > 0.0


func is_blocking() -> bool:
	return state == FighterState.BLOCK


func is_presentation_crouch() -> bool:
	## Soft DUCK cue (presentation-only) — down held on floor in free stance / block; no combat rule change.
	if not holding_down or not is_on_floor():
		return false
	return state == FighterState.IDLE or state == FighterState.WALK or state == FighterState.BLOCK


func apply_hit(move: MoveDef, attack_facing: float) -> Dictionary:
	## Returns { blocked: bool, damage: float, perfect: bool }.
	## `perfect` is presentation-only (early BLOCK window) — same chip / stun.
	var result := {"blocked": false, "damage": 0.0, "perfect": false}
	if move == null or health <= 0.0:
		return result

	var blocked := false
	# Throws are unblockable by design (close-range command grab).
	if is_blocking() and not move.is_throw:
		if move.hit_height == MoveDef.HitHeight.LOW:
			blocked = false
		else:
			blocked = true

	if blocked:
		var chip := move.chip_damage
		health = maxf(0.0, health - chip)
		result["blocked"] = true
		result["damage"] = chip
		# Soft PERFECT / just-guard cue when BLOCK is still fresh — no rule change.
		result["perfect"] = block_age_frames <= PERFECT_BLOCK_FRAMES
		stun_frames = move.blockstun
		velocity.x = attack_facing * move.knockback * 0.35
		_set_state(FighterState.BLOCK)
	else:
		health = maxf(0.0, health - move.damage)
		result["damage"] = move.damage
		velocity.x = attack_facing * move.knockback
		if move.is_launcher or move.launch_force > 0.0:
			velocity.y = maxf(move.launch_force, 6.5)
			stun_frames = move.hitstun + 8
			_set_state(FighterState.HITSTUN)
			_jump_started = true
		elif move.causes_knockdown:
			stun_frames = KNOCKDOWN_FRAMES
			_set_state(FighterState.KNOCKDOWN)
		else:
			stun_frames = move.hitstun
			_set_state(FighterState.HITSTUN)
		current_move = null
		move_frame = 0
		move_has_hit = false

	health_changed.emit(health, get_max_health())
	return result


func mark_move_hit() -> void:
	move_has_hit = true
