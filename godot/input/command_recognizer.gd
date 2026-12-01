## Simplified special-command recognizer for mobile / accessibility schemes.
##
## Detects lenient quarter-circle-forward (down → down-forward → forward) and
## charge-back → forward paths, then maps them onto the existing fighter
## down+button special / launcher contract without changing combat rules.
class_name CommandRecognizer
extends RefCounted

const DIR_N := 5
const DIR_B := 4
const DIR_DB := 1
const DIR_D := 2
const DIR_DF := 3
const DIR_F := 6


var leniency_preset: StringName = LeniencyPresets.PRESET_MOBILE
## When true, completed motions can satisfy specials without holding Down.
var simplified_specials: bool = true


func recognize(history: Array, facing: float = 1.0) -> Dictionary:
	## Returns overlay flags: special_motion, launcher_motion, down_sticky.
	var result := {
		"special_motion": false,
		"launcher_motion": false,
		"down_sticky": false,
	}
	if history.is_empty():
		return result

	var down_hold := LeniencyPresets.down_hold_frames(leniency_preset)
	result["down_sticky"] = _down_recent(history, down_hold)

	if not simplified_specials:
		return result

	var dirs := _direction_sequence(history, facing)
	if _matches_qcf(dirs) or _matches_charge_forward(history, facing):
		result["special_motion"] = true
		# Same motion window can also feed launcher when RK is used.
		result["launcher_motion"] = true
	return result


func _down_recent(history: Array, hold_frames: int) -> bool:
	var start: int = maxi(0, history.size() - hold_frames)
	for i in range(start, history.size()):
		var frame: Dictionary = history[i]
		if bool(frame.get("down", false)):
			return true
	return false


func _direction_sequence(history: Array, facing: float) -> Array[int]:
	var dirs: Array[int] = []
	var last := -1
	for frame in history:
		var d := _dir_from_actions(frame, facing)
		if d == last:
			continue
		dirs.append(d)
		last = d
	return dirs


func _dir_from_actions(actions: Dictionary, facing: float) -> int:
	var h := float(actions.get("horizontal", 0.0))
	# Facing-relative: positive horizontal is "forward".
	var forward := h * facing
	var down := bool(actions.get("down", false))
	var up := bool(actions.get("up", false))
	var gate := LeniencyPresets.stick_gate(leniency_preset) * 0.85
	var back := forward < -gate
	var fwd := forward > gate
	if down and fwd:
		return DIR_DF
	if down and back:
		return DIR_DB
	if down and not up:
		return DIR_D
	if fwd:
		return DIR_F
	if back:
		return DIR_B
	return DIR_N


func _matches_qcf(dirs: Array[int]) -> bool:
	## Accept D, DF, F with optional skipped DF on mobile (D → F).
	var gap := LeniencyPresets.motion_gap_frames(leniency_preset)
	# Scan recent unique dirs only — history already collapsed.
	var n := dirs.size()
	if n < 2:
		return false
	for i in range(n):
		if dirs[i] != DIR_D:
			continue
		var saw_df := false
		var j := i + 1
		var steps := 0
		while j < n and steps <= gap:
			var d: int = dirs[j]
			if d == DIR_DF:
				saw_df = true
			elif d == DIR_F:
				if saw_df or leniency_preset == LeniencyPresets.PRESET_MOBILE:
					return true
				break
			elif d == DIR_D or d == DIR_N:
				pass
			else:
				break
			j += 1
			steps += 1
	return false


func _matches_charge_forward(history: Array, facing: float) -> bool:
	## ~charge-back: hold back for several frames, then forward.
	var need_charge := 8 if leniency_preset == LeniencyPresets.PRESET_MOBILE else 12
	if history.size() < need_charge + 1:
		return false
	var gate := LeniencyPresets.stick_gate(leniency_preset) * 0.85
	var charged := 0
	var end := history.size() - 1
	for i in range(end):
		var h := float(history[i].get("horizontal", 0.0)) * facing
		if h < -gate:
			charged += 1
		elif charged > 0 and charged < need_charge:
			charged = 0
	var last_h := float(history[end].get("horizontal", 0.0)) * facing
	return charged >= need_charge and last_h > gate
