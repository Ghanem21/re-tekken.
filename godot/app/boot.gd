## App boot — routes through main menu (Versus / Training).
extends Node

@export var menu_scene: PackedScene


func _ready() -> void:
	if menu_scene == null:
		menu_scene = load("res://ui/menus/main_menu.tscn") as PackedScene
	if menu_scene != null:
		get_tree().change_scene_to_packed.call_deferred(menu_scene)
	else:
		push_error("Re-Tekken: missing main_menu.tscn")
