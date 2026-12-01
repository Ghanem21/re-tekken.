## ComboHint — phone-readable training input / cancel cues.
##
## One quiet plate: current move + button notation, optional Next follow-ups.
## No arrow-glyph clutter; pad captions stay LP / RP / Down+LP.
class_name ComboHint
extends RefCounted

const IDLE_LINE := "Try LP · RP · Down+LP"
const IDLE_SUB := "Hit, then cancel into Next"
const MAX_FOLLOWUPS := 3


## Button caption for a move_id (what to press on the pad).
static func input_label(move_id: StringName) -> String:
	match String(move_id):
		"lp", "string_a":
			return "LP"
		"rp", "string_b":
			return "RP"
		"lk":
			return "LK"
		"rk":
			return "RK"
		"special":
			return "Down+LP"
		"launcher":
			return "Down+RK"
		"throw":
			return "LP+LK"
		_:
			return String(move_id).to_upper()


## Primary line: "Harbor Jab  ·  LP" or idle tip.
static func primary_line(move: MoveDef) -> String:
	if move == null:
		return IDLE_LINE
	var name := move.display_name.strip_edges()
	if name.is_empty():
		name = String(move.move_id).capitalize()
	return "%s  ·  %s" % [name, input_label(move.move_id)]


## Secondary line: compact cancel follow-ups, or idle coaching.
static func secondary_line(move: MoveDef) -> String:
	if move == null:
		return IDLE_SUB
	var labels: PackedStringArray = PackedStringArray()
	var seen: Dictionary = {}
	for entry in move.cancel_into:
		var label := input_label(StringName(entry))
		if label.is_empty() or seen.has(label):
			continue
		seen[label] = true
		labels.append(label)
		if labels.size() >= MAX_FOLLOWUPS:
			break
	if labels.is_empty():
		return ""
	return "Next  %s" % " · ".join(labels)
