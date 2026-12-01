## CommandList — kid-readable move / command lines for phones.
##
## Quiet "name · button" rows from CharacterDef.moves. Reuses ComboHint
## pad captions (LP / Down+LP) — no arrow-glyph clutter, original IP only.
class_name CommandList
extends RefCounted

const TITLE := "YOUR MOVES"
const EMPTY_LINE := "Pick a fighter to see moves"
const MAX_ROWS := 10

## Preferred pad order so basics land first for kids.
const _ORDER := [
	&"lp",
	&"rp",
	&"lk",
	&"rk",
	&"special",
	&"launcher",
	&"throw",
	&"string_a",
	&"string_b",
]


## One glance line: "Harbor Jab  ·  LP"
static func row_for(move: MoveDef) -> String:
	if move == null:
		return ""
	return ComboHint.primary_line(move)


## Ordered kid-readable rows for a fighter's move table.
static func rows_for(def: CharacterDef) -> PackedStringArray:
	var out := PackedStringArray()
	if def == null or def.moves.is_empty():
		out.append(EMPTY_LINE)
		return out
	var seen: Dictionary = {}
	for move_id in _ORDER:
		var move := def.find_move(move_id)
		if move == null:
			continue
		var line := row_for(move)
		if line.is_empty() or seen.has(line):
			continue
		seen[line] = true
		out.append(line)
		if out.size() >= MAX_ROWS:
			return out
	for move in def.moves:
		if move == null:
			continue
		var line := row_for(move)
		if line.is_empty() or seen.has(line):
			continue
		seen[line] = true
		out.append(line)
		if out.size() >= MAX_ROWS:
			break
	if out.is_empty():
		out.append(EMPTY_LINE)
	return out


## Multiline body for a quiet plate label.
static func body_for(def: CharacterDef) -> String:
	return "\n".join(rows_for(def))
