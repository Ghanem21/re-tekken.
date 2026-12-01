## Main menu — Versus / Training entry into character select.
extends Control

@export var select_scene: PackedScene

@onready var versus_button: Button = %VersusButton
@onready var training_button: Button = %TrainingButton
@onready var subtitle: Label = %Subtitle


func _ready() -> void:
	if select_scene == null:
		select_scene = load("res://ui/menus/character_select.tscn") as PackedScene
	versus_button.pressed.connect(_on_versus)
	training_button.pressed.connect(_on_training)
	subtitle.text = "Aegis Circuit — pick a mode"


func _on_versus() -> void:
	MatchSetup.set_versus()
	MatchSetup.clear()
	_go_select()


func _on_training() -> void:
	MatchSetup.set_training()
	MatchSetup.clear()
	_go_select()


func _go_select() -> void:
	if select_scene == null:
		push_error("Main menu: missing character_select.tscn")
		return
	get_tree().change_scene_to_packed(select_scene)
