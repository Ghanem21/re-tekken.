## Local versus — graybox stage, fixed-tick combat, virtual pad.
##
## CharacterDefs come from MatchSetup (select screen). Scene defaults remain
## C01/C02 only as editor fallback when MatchSetup is empty.
extends Node3D

@onready var p1: FighterController = $Fighters/P1
@onready var p2: FighterController = $Fighters/P2
@onready var camera: Camera3D = $Camera3D
@onready var hud = $UI/MatchHUD


func _ready() -> void:
	if MatchSetup.p1_character != null:
		p1.apply_character_def(MatchSetup.p1_character)
	if MatchSetup.p2_character != null:
		p2.apply_character_def(MatchSetup.p2_character)
	if hud != null and hud.has_method("bind_fighters"):
		hud.bind_fighters(p1, p2)
	MatchDirector.start_match([p1, p2])


func _process(_delta: float) -> void:
	_update_camera()
	_sync_input_facing()


func _sync_input_facing() -> void:
	## Forward-relative special motions need facing hints (input layer only).
	if p1 != null:
		InputAdapter.set_facing_hint(0, p1.facing)
	if p2 != null:
		InputAdapter.set_facing_hint(1, p2.facing)


func _update_camera() -> void:
	if p1 == null or p2 == null or camera == null:
		return
	var mid_x := (p1.global_position.x + p2.global_position.x) * 0.5
	var dist := absf(p1.global_position.x - p2.global_position.x)
	var target := Vector3(mid_x, 2.3, clampf(7.5 + dist * 0.35, 7.5, 11.0))
	camera.global_position = camera.global_position.lerp(target, 0.08)
	camera.look_at(Vector3(mid_x, 1.2, 0.0), Vector3.UP)
