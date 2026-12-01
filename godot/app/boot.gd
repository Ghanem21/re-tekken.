## App boot — routes through character select into local versus.
extends Node

@export var select_scene: PackedScene


func _ready() -> void:
	if select_scene == null:
		select_scene = load("res://ui/menus/character_select.tscn") as PackedScene
	if select_scene != null:
		# Deferred so Boot can finish entering the tree before the swap.
		get_tree().change_scene_to_packed.call_deferred(select_scene)
	else:
		push_error("Re-Tekken: missing character_select.tscn")
