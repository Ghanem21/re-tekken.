## App boot — loads local versus for the scaffold milestone.
extends Node

@export var versus_scene: PackedScene


func _ready() -> void:
	if versus_scene == null:
		versus_scene = load("res://stages/local_versus.tscn") as PackedScene
	if versus_scene != null:
		# Deferred so Boot can finish entering the tree before the swap.
		get_tree().change_scene_to_packed.call_deferred(versus_scene)
	else:
		push_error("Re-Tekken: missing local_versus.tscn")
