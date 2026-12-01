## Local versus — graybox stage, C01 vs C02, fixed-tick combat, virtual pad.
extends Node3D

@onready var p1: FighterController = $Fighters/P1
@onready var p2: FighterController = $Fighters/P2
@onready var camera: Camera3D = $Camera3D
@onready var hud = $UI/MatchHUD


func _ready() -> void:
	if hud.has_method("bind_fighters"):
		hud.bind_fighters(p1, p2)
	MatchDirector.start_match([p1, p2])


func _process(_delta: float) -> void:
	_update_camera()


func _update_camera() -> void:
	if p1 == null or p2 == null or camera == null:
		return
	var mid_x := (p1.global_position.x + p2.global_position.x) * 0.5
	var dist := absf(p1.global_position.x - p2.global_position.x)
	var target := Vector3(mid_x, 2.3, clampf(7.5 + dist * 0.35, 7.5, 11.0))
	camera.global_position = camera.global_position.lerp(target, 0.08)
	camera.look_at(Vector3(mid_x, 1.2, 0.0), Vector3.UP)
