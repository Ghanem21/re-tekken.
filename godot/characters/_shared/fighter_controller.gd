## FighterController — shared hierarchical state machine for all characters.
##
## Character-specific modules (stance, install, counter) plug in via composition,
## not deep subclass trees. Consumes InputAdapter action streams; advances on
## MatchDirector sim ticks (FixedTick.FIXED_TICK_HZ).
class_name FighterController
extends CharacterBody3D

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

@export var character_def: CharacterDef
@export var player_slot: int = 0
@export var facing: float = 1.0

var state: FighterState = FighterState.IDLE
var health: float = 1000.0
var current_move: MoveDef
var move_frame: int = 0

## Visual root — capsule placeholder until art lands.
@onready var visual: MeshInstance3D = $Visual
@onready var collision: CollisionShape3D = $CollisionShape3D


func _ready() -> void:
	if character_def != null:
		health = character_def.max_health
	_ensure_placeholder_mesh()


func _ensure_placeholder_mesh() -> void:
	# Temporary graybox. Replace with authored mesh/rig per roster visual mandate.
	if visual.mesh == null:
		var capsule := CapsuleMesh.new()
		capsule.radius = 0.35
		capsule.height = 1.8
		visual.mesh = capsule
	if collision.shape == null:
		var shape := CapsuleShape3D.new()
		shape.radius = 0.35
		shape.height = 1.8
		collision.shape = shape


## Called by MatchDirector once per logical tick.
func sim_tick(_tick: int) -> void:
	var actions: Dictionary = InputAdapter.get_actions(player_slot)
	_update_state(actions)
	_apply_locomotion(actions)


func _update_state(actions: Dictionary) -> void:
	match state:
		FighterState.IDLE, FighterState.WALK:
			if actions.get("block", false):
				state = FighterState.BLOCK
			elif actions.get("dash", false):
				state = FighterState.DASH
			elif actions.get("up", false):
				state = FighterState.JUMP
			elif _wants_attack(actions):
				_begin_attack(actions)
			elif absf(float(actions.get("horizontal", 0.0))) > 0.1:
				state = FighterState.WALK
			else:
				state = FighterState.IDLE
		FighterState.BLOCK:
			if not actions.get("block", false):
				state = FighterState.IDLE
		FighterState.DASH, FighterState.JUMP, FighterState.ATTACK:
			# Recovery / landing hooks land in Phase 2.
			pass
		_:
			pass


func _wants_attack(actions: Dictionary) -> bool:
	return actions.get("lp", false) or actions.get("rp", false) \
		or actions.get("lk", false) or actions.get("rk", false)


func _begin_attack(actions: Dictionary) -> void:
	state = FighterState.ATTACK
	move_frame = 0
	var move_id := &"lp"
	if actions.get("rp", false):
		move_id = &"rp"
	elif actions.get("lk", false):
		move_id = &"lk"
	elif actions.get("rk", false):
		move_id = &"rk"
	if character_def != null:
		current_move = character_def.find_move(move_id)
	# Stub: without authored moves, attack exits next tick.
	if current_move == null:
		state = FighterState.IDLE


func _apply_locomotion(actions: Dictionary) -> void:
	if character_def == null:
		return
	var h := float(actions.get("horizontal", 0.0))
	match state:
		FighterState.WALK:
			velocity.x = h * character_def.walk_speed * facing
		FighterState.DASH:
			velocity.x = signf(h if absf(h) > 0.1 else facing) * character_def.dash_speed
		FighterState.BLOCK, FighterState.HITSTUN, FighterState.ATTACK:
			velocity.x = 0.0
		_:
			velocity.x = move_toward(velocity.x, 0.0, character_def.walk_speed)
	# Simple gravity placeholder — stage collision in graybox scene.
	if not is_on_floor():
		velocity.y -= 20.0 * FixedTick.FIXED_DELTA
	elif state == FighterState.JUMP:
		velocity.y = character_def.jump_velocity
	move_and_slide()
