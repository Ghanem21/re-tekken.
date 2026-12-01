## TrainingDummy — practice-dummy action recipes for InputAdapter slot 1.
##
## Stand / block / crouch-block / jump / simple-CPU handoff. Does not change
## combat rules; only emits the same action keys as a human pad.
## Phone labels: short HUD glance text + clearer select-chip names.
class_name TrainingDummy
extends RefCounted

const MODE_STAND := &"stand"
const MODE_STAND_BLOCK := &"stand_block"
const MODE_CROUCH_BLOCK := &"crouch_block"
const MODE_JUMP := &"jump"
const MODE_CPU := &"cpu_simple"

const MODE_ORDER: Array[StringName] = [
	MODE_STAND,
	MODE_STAND_BLOCK,
	MODE_CROUCH_BLOCK,
	MODE_JUMP,
	MODE_CPU,
]


## Full label (logs / legacy). Prefer hud_label_for / select_label_for on UI.
static func label_for(mode: StringName) -> String:
	return "Dummy: %s" % hud_label_for(mode)


## Glanceable HUD cycle-button text (phone thumb + OLED noon).
static func hud_label_for(mode: StringName) -> String:
	match mode:
		MODE_STAND:
			return "Idle"
		MODE_STAND_BLOCK:
			return "Block High"
		MODE_CROUCH_BLOCK:
			return "Block Low"
		MODE_JUMP:
			return "Hop"
		MODE_CPU:
			return "Simple CPU"
		_:
			return "Idle"


## Character-select practice chips — short but explicit.
static func select_label_for(mode: StringName) -> String:
	match mode:
		MODE_STAND:
			return "Idle"
		MODE_STAND_BLOCK:
			return "Block↑"
		MODE_CROUCH_BLOCK:
			return "Block↓"
		MODE_JUMP:
			return "Hop"
		MODE_CPU:
			return "CPU"
		_:
			return "Idle"


## Tooltip / status hint under the dummy row.
static func hint_for(mode: StringName) -> String:
	match mode:
		MODE_STAND:
			return "Dummy stands still — free punish practice"
		MODE_STAND_BLOCK:
			return "Dummy holds standing block"
		MODE_CROUCH_BLOCK:
			return "Dummy crouch-blocks lows"
		MODE_JUMP:
			return "Dummy hops on a readable timer"
		MODE_CPU:
			return "Simple CPU brain takes the dummy slot"
		_:
			return "Practice dummy"


## Two-line HUD button caption: DUMMY + mode.
static func hud_button_text(mode: StringName) -> String:
	return "DUMMY\n%s" % hud_label_for(mode)


static func next_mode(current: StringName) -> StringName:
	var idx := MODE_ORDER.find(current)
	if idx < 0:
		return MODE_STAND
	return MODE_ORDER[(idx + 1) % MODE_ORDER.size()]


static func is_cpu_mode(mode: StringName) -> bool:
	return mode == MODE_CPU


## Returns InputAdapter-shaped actions for scripted dummy modes (not CPU).
static func actions_for(mode: StringName, tick: int) -> Dictionary:
	var actions := {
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
	match mode:
		MODE_STAND_BLOCK:
			actions["block"] = true
		MODE_CROUCH_BLOCK:
			actions["block"] = true
			actions["down"] = true
		MODE_JUMP:
			# Periodic hop so jump-train stays readable.
			actions["up"] = (tick % 90) < 8
		_:
			pass
	return actions
