## HitFeel — presentation-facing hitstop timings derived from MoveDef.
##
## Keeps juice scaling out of move scripts / CharacterDefs. Original feel only.
class_name HitFeel
extends Object

const BASE_HITSTOP := 5
const BLOCK_HITSTOP := 3
const MAX_HITSTOP := 12


static func hitstop_ticks(move: MoveDef, blocked: bool) -> int:
	if move == null:
		return BLOCK_HITSTOP if blocked else BASE_HITSTOP
	if blocked:
		return BLOCK_HITSTOP
	var ticks := BASE_HITSTOP
	if move.damage >= 70.0:
		ticks += 1
	if move.damage >= 100.0:
		ticks += 1
	if move.is_launcher or move.launch_force > 0.0:
		ticks += 3
	if move.causes_knockdown:
		ticks += 1
	return clampi(ticks, BASE_HITSTOP, MAX_HITSTOP)


static func impact_strength(move: MoveDef, blocked: bool) -> float:
	if move == null:
		return 0.4 if blocked else 0.7
	var s := clampf(move.damage / 120.0, 0.35, 1.2)
	if move.is_launcher:
		s = maxf(s, 0.95)
	if blocked:
		s *= 0.5
	return s
