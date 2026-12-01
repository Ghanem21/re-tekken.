## CharacterDef — per-fighter identity + move table hook.
##
## Stable engineering IDs: c01 … c25. Public names come from the roster bible.
## Visual mandate: silhouette, color blocks, materials, and select-screen presence
## are first-class — PrimitiveMesh capsules are temporary graybox only.
class_name CharacterDef
extends Resource

@export var character_id: String = "c00"
@export var public_name: String = ""
@export var codename: String = ""
@export var archetype: String = ""

@export_group("Presentation (art mandate)")
## Hero color family from roster bible — guide materials / select art.
@export var hero_color_family: String = ""
## Primary albedo for graybox capsule until authored mesh lands.
@export var placeholder_color: Color = Color(0.45, 0.45, 0.5)
## VISUAL MANDATE (new/child-gen graphics): replace capsule placeholders with
## phone-readable silhouette, 2–3 color blocks, material contrast, select idle,
## and fight-camera triad readability. See docs/re-tekken-roster-bible.md §2.
@export var visual_mandate_notes: String = ""

@export_group("Combat")
@export var max_health: float = 1000.0
@export var walk_speed: float = 3.5
@export var dash_speed: float = 8.0
@export var jump_velocity: float = 7.0

@export_group("Boxes")
@export var hurtbox_center: Vector3 = Vector3(0.0, 0.9, 0.0)
@export var hurtbox_half_extents: Vector3 = Vector3(0.32, 0.9, 0.28)
@export var pushbox_half_extents: Vector3 = Vector3(0.38, 0.9, 0.28)

## Move table — populated as MoveDef resources are authored.
@export var moves: Array[MoveDef] = []


func find_move(move_id: StringName) -> MoveDef:
	for move in moves:
		if move != null and move.move_id == move_id:
			return move
	return null
