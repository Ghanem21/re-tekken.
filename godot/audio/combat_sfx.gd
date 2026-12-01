## CombatSfx — stub bus for hit/block/ui cues (no binary samples yet).
##
## Keeps call sites stable so authored audio can drop in without combat rewires.
## Original IP only — no third-party fighter sound packs.
class_name CombatSfx
extends Node

signal cue_requested(cue_id: StringName, strength: float)

var enabled: bool = true


func play_hit(blocked: bool, strength: float = 1.0) -> void:
	if not enabled:
		return
	var id: StringName = &"block" if blocked else &"hit"
	cue_requested.emit(id, clampf(strength, 0.2, 1.5))


func play_ui(cue_id: StringName) -> void:
	if not enabled:
		return
	cue_requested.emit(cue_id, 0.6)


func play_banner(cue_id: StringName) -> void:
	if not enabled:
		return
	cue_requested.emit(cue_id, 0.8)
