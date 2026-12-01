## SimpleCpuController — drives InputAdapter for a CPU-controlled slot.
##
## Does not bypass InputAdapter or rewrite combat. Toggle via MatchSetup /
## versus HUD. Runs at high physics priority so actions land before sim ticks.
class_name SimpleCpuController
extends Node

@export var cpu_slot: int = 1

var enabled: bool = false
var self_fighter: FighterController
var foe_fighter: FighterController

var _brain := SimpleCpuBrain.new()


func _ready() -> void:
	process_physics_priority = -50
	set_physics_process(true)


func configure(slot: int, self_ref: FighterController, foe_ref: FighterController, is_enabled: bool) -> void:
	cpu_slot = slot
	self_fighter = self_ref
	foe_fighter = foe_ref
	set_enabled(is_enabled)


func set_enabled(is_enabled: bool) -> void:
	enabled = is_enabled
	InputAdapter.set_device_muted(cpu_slot, enabled)
	if not enabled:
		InputAdapter.clear_virtual(cpu_slot)
		_brain.reset()
	else:
		_brain.reset()


func _physics_process(_delta: float) -> void:
	if not enabled:
		return
	if self_fighter == null or foe_fighter == null:
		return
	if MatchDirector.phase != MatchDirector.MatchPhase.FIGHTING:
		InputAdapter.clear_virtual(cpu_slot)
		return
	if not self_fighter.input_enabled:
		InputAdapter.clear_virtual(cpu_slot)
		return

	var dx: float = foe_fighter.global_position.x - self_fighter.global_position.x
	var distance := absf(dx)
	var toward := 1.0 if dx > 0.0 else -1.0
	var foe_attacking := foe_fighter.state == FighterController.FighterState.ATTACK \
		or foe_fighter.state == FighterController.FighterState.SPECIAL

	var actions: Dictionary = _brain.decide({
		"distance": distance,
		"toward": toward,
		"foe_attacking": foe_attacking,
		"can_act": true,
		"tick": MatchDirector.tick,
	})
	_apply_actions(actions)


func _apply_actions(actions: Dictionary) -> void:
	InputAdapter.clear_virtual(cpu_slot)
	InputAdapter.set_virtual_axis(cpu_slot, &"horizontal", float(actions.get("horizontal", 0.0)))
	for key in ["up", "down", "lp", "rp", "lk", "rk", "block", "dash"]:
		if bool(actions.get(key, false)):
			InputAdapter.set_virtual_action(cpu_slot, StringName(key), true)
