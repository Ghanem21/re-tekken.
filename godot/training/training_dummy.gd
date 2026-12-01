## TrainingDummy — practice-dummy action recipes for InputAdapter slot 1.
##
## Stand / block / crouch-block / jump / simple-CPU handoff. Does not change
## combat rules; only emits the same action keys as a human pad.
## Phone labels: one clear word set for HUD + select (no arrow glyphs).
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


## Glanceable mode name — shared by HUD cycle button + select chips.
static func hud_label_for(mode: StringName) -> String:
	match mode:
		MODE_STAND:
			return "Stand Still"
		MODE_STAND_BLOCK:
			return "Block High"
		MODE_CROUCH_BLOCK:
			return "Block Low"
		MODE_JUMP:
			return "Jump"
		MODE_CPU:
			return "Simple CPU"
		_:
			return "Stand Still"


## Character-select practice chips — same wording as HUD (no ↑/↓ clutter).
static func select_label_for(mode: StringName) -> String:
	return hud_label_for(mode)


## One short status line under the dummy row (no redundant "Practice dummy —").
static func hint_for(mode: StringName) -> String:
	match mode:
		MODE_STAND:
			return "Stands still for free punish practice"
		MODE_STAND_BLOCK:
			return "Holds standing block against highs"
		MODE_CROUCH_BLOCK:
			return "Crouch-blocks lows and mids"
		MODE_JUMP:
			return "Hops on a readable timer"
		MODE_CPU:
			return "Simple CPU brain fills the dummy slot"
		_:
			return "Pick a practice dummy mode"


## Compact kid HUD status under the STATE name (shorter than select hints).
static func hud_state_detail(mode: StringName) -> String:
	match mode:
		MODE_STAND:
			return "Free hits · stands still"
		MODE_STAND_BLOCK:
			return "Standing guard · highs"
		MODE_CROUCH_BLOCK:
			return "Crouch guard · lows"
		MODE_JUMP:
			return "Timed hops"
		MODE_CPU:
			return "Auto P2 brain"
		_:
			return "Pick a dummy state"


## Cycle CTA caption — state lives on the quiet STATE plate, not mashed here.
static func hud_button_text(_mode: StringName) -> String:
	return "TAP TO CYCLE"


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
