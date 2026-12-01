## WinQuote — kid-readable results nameplate lines (original Circuit IP only).
##
## Quiet "name + short win line" for phones. Prefer CharacterDef.win_quote;
## otherwise a Circuit fallback from public name / codename. No franchise copy.
class_name WinQuote
extends RefCounted

const DRAW_NAME := "EVEN MATCH"
const DRAW_QUOTE := "Share the Cup · tap REMATCH"
const FALLBACK_NAME := "Circuit Fighter"
const FALLBACK_QUOTE := "Circuit clear · rematch ready"


## Winner name for the quiet results plate.
static func nameplate_for(def: CharacterDef) -> String:
	if def == null:
		return FALLBACK_NAME
	var name := def.public_name.strip_edges()
	if name.is_empty():
		name = def.codename.strip_edges()
	if name.is_empty():
		return FALLBACK_NAME
	return name


## Short win quote under the name — one glance, no clutter.
static func quote_for(def: CharacterDef) -> String:
	if def == null:
		return FALLBACK_QUOTE
	var custom := def.win_quote.strip_edges()
	if not custom.is_empty():
		return custom
	var code := def.codename.strip_edges()
	if not code.is_empty():
		return "%s keeps the Cup" % code
	var name := def.public_name.strip_edges()
	if not name.is_empty():
		return "%s takes the Circuit" % name
	return FALLBACK_QUOTE


static func draw_nameplate() -> String:
	return DRAW_NAME


static func draw_quote() -> String:
	return DRAW_QUOTE
