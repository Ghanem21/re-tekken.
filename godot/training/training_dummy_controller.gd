## TrainingDummyController — drives P2 InputAdapter from TrainingDummy recipes.
##
## Used in MatchSetup training mode when dummy is not Simple CPU. Runs before
## MatchDirector sim ticks (same priority pattern as SimpleCpuController).
class_name TrainingDummyController
extends Node

@export var dummy_slot: int = 1

var enabled: bool = false
var mode: StringName = TrainingDummy.MODE_STAND


func _ready() -> void:
	process_physics_priority = -50
	set_physics_process(true)


func configure(slot: int, is_enabled: bool, dummy_mode: StringName) -> void:
	dummy_slot = slot
	mode = dummy_mode
	set_enabled(is_enabled)


func set_mode(dummy_mode: StringName) -> void:
	mode = dummy_mode


func set_enabled(is_enabled: bool) -> void:
	enabled = is_enabled
	InputAdapter.set_device_muted(dummy_slot, enabled)
	if not enabled:
		InputAdapter.clear_virtual(dummy_slot)


func _physics_process(_delta: float) -> void:
	if not enabled:
		return
	if TrainingDummy.is_cpu_mode(mode):
		# SimpleCpuController owns the slot in CPU dummy mode.
		return
	if MatchDirector.phase != MatchDirector.MatchPhase.FIGHTING:
		InputAdapter.clear_virtual(dummy_slot)
		return
	var actions: Dictionary = TrainingDummy.actions_for(mode, MatchDirector.tick)
	_apply_actions(actions)


func _apply_actions(actions: Dictionary) -> void:
	InputAdapter.clear_virtual(dummy_slot)
	InputAdapter.set_virtual_axis(dummy_slot, &"horizontal", float(actions.get("horizontal", 0.0)))
	for key in ["up", "down", "lp", "rp", "lk", "rk", "block", "dash"]:
		if bool(actions.get(key, false)):
			InputAdapter.set_virtual_action(dummy_slot, StringName(key), true)
