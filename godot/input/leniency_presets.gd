## Touch / device leniency presets for input buffer + command recognition.
##
## Consumed only by InputAdapter / CommandRecognizer — never by move scripts.
class_name LeniencyPresets
extends Object

const PRESET_STRICT := &"strict"
const PRESET_STANDARD := &"standard"
const PRESET_MOBILE := &"mobile"


static func buffer_frames(preset: StringName) -> int:
	match preset:
		PRESET_STRICT:
			return 6
		PRESET_MOBILE:
			return 10
		_:
			return FixedTick.INPUT_BUFFER_FRAMES


## Frames a released Down still counts for down+button specials / launchers.
static func down_hold_frames(preset: StringName) -> int:
	match preset:
		PRESET_STRICT:
			return 2
		PRESET_MOBILE:
			return 8
		_:
			return 4


## Max gap between direction steps in a simplified special motion.
static func motion_gap_frames(preset: StringName) -> int:
	match preset:
		PRESET_STRICT:
			return 6
		PRESET_MOBILE:
			return 14
		_:
			return 10


## Frames after a completed motion during which a button may finish the special.
static func button_window_frames(preset: StringName) -> int:
	match preset:
		PRESET_STRICT:
			return 4
		PRESET_MOBILE:
			return 10
		_:
			return 6


## Stick gate for cardinal directions (normalized stick magnitude).
static func stick_gate(preset: StringName) -> float:
	match preset:
		PRESET_STRICT:
			return 0.55
		PRESET_MOBILE:
			return 0.38
		_:
			return 0.45


static func stick_deadzone(preset: StringName) -> float:
	match preset:
		PRESET_STRICT:
			return 0.22
		PRESET_MOBILE:
			return 0.14
		_:
			return 0.18
