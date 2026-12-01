## CharacterDef — per-fighter identity + move table hook.
##
## Stable engineering IDs: c01 … c25. Public names come from the roster bible.
## Visual mandate: silhouette, color blocks, materials, and select-screen presence
## are first-class — gray capsules are not acceptable select/fight placeholders.
class_name CharacterDef
extends Resource

@export var character_id: String = "c00"
@export var public_name: String = ""
@export var codename: String = ""
@export var archetype: String = ""
## Optional kid-readable post-match line; empty uses WinQuote Circuit fallback.
@export var win_quote: String = ""

@export_group("Presentation (art mandate)")
## Hero color family from roster bible — guide materials / select art.
@export var hero_color_family: String = ""
## Legacy single-tint field (combat PR). Prefer base/accent/punch blocks.
@export var placeholder_color: Color = Color(0.45, 0.45, 0.5)
## VISUAL MANDATE (new/child-gen graphics): phone-readable silhouette, 2–3 color
## blocks, material contrast, select idle + portrait. See roster bible §2.
@export var visual_mandate_notes: String = ""

## Large color blocks (base / accent / punch) — must read at ~2 cm on phone.
@export var base_color: Color = Color(0.35, 0.35, 0.38)
@export var accent_color: Color = Color(0.85, 0.55, 0.15)
@export var punch_color: Color = Color(0.95, 0.9, 0.75)

## Silhouette profile key used by SilhouetteVisual (lean, bulk, beast, …).
@export var silhouette_kind: String = "medium_square"
@export var body_height: float = 1.8
@export var body_radius: float = 0.35
@export var bulk: float = 1.0

## Material contrast — cloth soft vs plastic/metal gloss.
@export_range(0.0, 1.0) var base_roughness: float = 0.72
@export_range(0.0, 1.0) var accent_roughness: float = 0.32
@export_range(0.0, 1.0) var accent_metallic: float = 0.25
@export_range(0.0, 1.0) var punch_emissive: float = 0.0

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
