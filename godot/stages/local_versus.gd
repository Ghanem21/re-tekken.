## Minimal local versus — graybox stage, two fighters, virtual pad overlay.
extends Node3D

@onready var p1: FighterController = $Fighters/P1
@onready var p2: FighterController = $Fighters/P2
@onready var hud: Label = $UI/HUD/RoundLabel


func _ready() -> void:
	# Default scaffold: C01 vs C02 if defs assigned in scene; else bare controllers.
	MatchDirector.start_match([p1, p2])
	MatchDirector.round_started.connect(_on_round_started)
	_on_round_started(0)


func _on_round_started(round_index: int) -> void:
	var n1 := "P1"
	var n2 := "P2"
	if p1.character_def != null:
		n1 = p1.character_def.public_name
	if p2.character_def != null:
		n2 = p2.character_def.public_name
	hud.text = "%s  vs  %s  —  Round %d" % [n1, n2, round_index + 1]
