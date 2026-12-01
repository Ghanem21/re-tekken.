## InputAdapter — unified action stream for gamepad, keyboard, and virtual pad.
##
## Physical devices and touch UI share the same action keys:
## LP, RP, LK, RK, directions, dash, block.
## Control schemes (classic 4-button, simplified specials, accessibility remaps)
## are selected in the app shell and consumed only here — not in move scripts.
extends Node

## Per-player overlay from VirtualPad (touch). Keys match action dictionary.
## Cleared each frame after merge unless held.
var _virtual: Array = [{}, {}]

## Optional remaps / scheme id (stub).
var scheme_id: StringName = &"classic_4button"


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS


## Inject or clear a virtual-pad action for a player slot (0 or 1).
func set_virtual_action(slot: int, action: StringName, pressed: bool) -> void:
	if slot < 0 or slot > 1:
		return
	if pressed:
		_virtual[slot][String(action)] = true
	else:
		_virtual[slot].erase(String(action))


## Analog axis from on-screen stick (e.g. horizontal ∈ [-1, 1]).
func set_virtual_axis(slot: int, axis: StringName, value: float) -> void:
	if slot < 0 or slot > 1:
		return
	_virtual[slot][String(axis)] = value


func clear_virtual(slot: int) -> void:
	if slot < 0 or slot > 1:
		return
	_virtual[slot].clear()


## Snapshot of actions for this logical frame / poll.
func get_actions(slot: int) -> Dictionary:
	var prefix := "p1_" if slot == 0 else "p2_"
	var left := Input.is_action_pressed(prefix + "left")
	var right := Input.is_action_pressed(prefix + "right")
	var up := Input.is_action_pressed(prefix + "up")
	var down := Input.is_action_pressed(prefix + "down")
	var horizontal := 0.0
	if right:
		horizontal += 1.0
	if left:
		horizontal -= 1.0

	var actions := {
		"horizontal": horizontal,
		"up": up,
		"down": down,
		"lp": Input.is_action_pressed(prefix + "lp"),
		"rp": Input.is_action_pressed(prefix + "rp"),
		"lk": Input.is_action_pressed(prefix + "lk"),
		"rk": Input.is_action_pressed(prefix + "rk"),
		"block": Input.is_action_pressed(prefix + "block"),
		"dash": Input.is_action_pressed(prefix + "dash"),
	}

	# Merge virtual pad (mobile).
	if slot >= 0 and slot < _virtual.size():
		var virt: Dictionary = _virtual[slot]
		for key in virt.keys():
			if key == &"horizontal" or key == "horizontal":
				actions["horizontal"] = float(virt[key])
			else:
				actions[String(key)] = true
	return actions
