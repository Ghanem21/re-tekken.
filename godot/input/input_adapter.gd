## InputAdapter — unified action stream for gamepad, keyboard, and virtual pad.
##
## Physical devices and touch UI share the same action keys:
## LP, RP, LK, RK, directions, dash, block.
## Control schemes (classic 4-button, simplified specials, accessibility remaps)
## are selected in the app shell and consumed only here — not in move scripts.
extends Node

const SCHEME_CLASSIC := &"classic_4button"
const SCHEME_SIMPLIFIED := &"simplified_specials"

## Per-player overlay from VirtualPad (touch). Cleared via set_virtual_* API.
var _virtual: Array = [{}, {}]
## Raw snapshots before command overlays (for buffer history).
var _buffers: Array[InputBuffer] = [InputBuffer.new(), InputBuffer.new()]
var _recognizers: Array = [CommandRecognizer.new(), CommandRecognizer.new()]
## Previous merged frame per slot (for edge synthesis helpers).
var _prev_merged: Array = [{}, {}]
## Facing hint per slot so motions are forward-relative (set by stage/fighters).
var _facing: Array[float] = [1.0, -1.0]
## When true, keyboard/gamepad for that slot is ignored (CPU / locked pad).
var _device_muted: Array[bool] = [false, false]

## Optional remaps / scheme id.
var scheme_id: StringName = SCHEME_SIMPLIFIED
var leniency_preset: StringName = LeniencyPresets.PRESET_MOBILE
## When true, virtual-pad presence enables mobile leniency even on desktop preview.
var touch_leniency_active: bool = true


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_apply_preset_to_buffers()


func apply_settings(settings: SettingsStub) -> void:
	if settings == null:
		return
	scheme_id = settings.control_scheme
	leniency_preset = settings.leniency_preset
	touch_leniency_active = settings.touch_leniency
	_apply_preset_to_buffers()
	for rec in _recognizers:
		rec.leniency_preset = leniency_preset
		rec.simplified_specials = scheme_id == SCHEME_SIMPLIFIED


func set_facing_hint(slot: int, facing: float) -> void:
	if slot < 0 or slot > 1:
		return
	_facing[slot] = 1.0 if facing >= 0.0 else -1.0


func set_device_muted(slot: int, muted: bool) -> void:
	if slot < 0 or slot > 1:
		return
	_device_muted[slot] = muted
	if muted:
		# Drop stale physical merges; CPU / virtual owns the slot.
		pass


func is_device_muted(slot: int) -> bool:
	if slot < 0 or slot > 1:
		return false
	return _device_muted[slot]


func set_leniency_preset(preset: StringName) -> void:
	leniency_preset = preset
	_apply_preset_to_buffers()
	for rec in _recognizers:
		rec.leniency_preset = leniency_preset


func set_scheme(scheme: StringName) -> void:
	scheme_id = scheme
	for rec in _recognizers:
		rec.simplified_specials = scheme_id == SCHEME_SIMPLIFIED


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


func has_virtual_overlay(slot: int) -> bool:
	if slot < 0 or slot > 1:
		return false
	return not _virtual[slot].is_empty()


## Snapshot of actions for this logical frame / poll.
func get_actions(slot: int) -> Dictionary:
	var actions := _collect_device_actions(slot)
	_merge_virtual(slot, actions)

	# Push pre-overlay snapshot so recognizer sees raw stick/button history.
	if slot >= 0 and slot < _buffers.size():
		_buffers[slot].push(actions)

	_apply_touch_leniency(slot, actions)
	_prev_merged[slot] = actions.duplicate(true)
	return actions


func get_buffer(slot: int) -> InputBuffer:
	if slot < 0 or slot > 1:
		return _buffers[0]
	return _buffers[slot]


func _apply_preset_to_buffers() -> void:
	var frames := LeniencyPresets.buffer_frames(leniency_preset)
	for buf in _buffers:
		buf.configure(frames)
	for rec in _recognizers:
		rec.leniency_preset = leniency_preset
		rec.simplified_specials = scheme_id == SCHEME_SIMPLIFIED


func _collect_device_actions(slot: int) -> Dictionary:
	if slot >= 0 and slot < _device_muted.size() and _device_muted[slot]:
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

	return {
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


func _merge_virtual(slot: int, actions: Dictionary) -> void:
	if slot < 0 or slot >= _virtual.size():
		return
	var virt: Dictionary = _virtual[slot]
	for key in virt.keys():
		var k := String(key)
		if k == "horizontal":
			actions["horizontal"] = float(virt[key])
		else:
			# Explicit bool — allows false clears if a caller stores them.
			actions[k] = bool(virt[key])


func _apply_touch_leniency(slot: int, actions: Dictionary) -> void:
	var use_touch := touch_leniency_active and (
		scheme_id == SCHEME_SIMPLIFIED or has_virtual_overlay(slot)
	)
	if not use_touch:
		return

	var rec: CommandRecognizer = _recognizers[slot]
	var facing: float = _facing[slot]
	var verdict: Dictionary = rec.recognize(_buffers[slot].history(), facing)

	# Sticky Down so down+button specials / launchers forgive early release.
	if bool(verdict.get("down_sticky", false)):
		actions["down"] = true

	# Simplified special path: completed motion + button → satisfy fighter's
	# existing down+LP / down+RK contracts without rewriting combat rules.
	if scheme_id != SCHEME_SIMPLIFIED:
		return

	var prev: Dictionary = _prev_merged[slot]
	var lp_edge := bool(actions.get("lp", false)) and not bool(prev.get("lp", false))
	var rk_edge := bool(actions.get("rk", false)) and not bool(prev.get("rk", false))
	var motion_ok := bool(verdict.get("special_motion", false))
	var launcher_ok := bool(verdict.get("launcher_motion", false))
	var sticky := bool(verdict.get("down_sticky", false))

	# Motion finish or sticky-down makes the fighter's existing down+button paths fire.
	if lp_edge and (motion_ok or sticky):
		actions["down"] = true
	if rk_edge and (launcher_ok or sticky):
		actions["down"] = true
