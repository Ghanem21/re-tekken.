## MoveDef — data-driven move resource (startup / active / recovery, boxes, cancels).
##
## Animations reference move IDs; combat logic must not hardcode frame numbers
## in FighterController scripts. Import path from CSV/JSON lands later.
class_name MoveDef
extends Resource

enum HitHeight { HIGH, MID, LOW }

@export var move_id: StringName = &""
@export var display_name: String = ""

@export_group("Frames")
@export var startup: int = 0
@export var active: int = 0
@export var recovery: int = 0

@export_group("Damage")
@export var damage: float = 0.0
@export var chip_damage: float = 0.0
@export var hitstun: int = 12
@export var blockstun: int = 8
@export var knockback: float = 2.0
@export var launch_force: float = 0.0
@export var hit_height: HitHeight = HitHeight.MID

@export_group("Tags")
@export var is_launcher: bool = false
@export var is_throw: bool = false
@export var causes_knockdown: bool = false
@export var juggle_ok: bool = false
@export var wall_bounce: bool = false

@export_group("Cancel")
## Logical frame indices (from move start) where cancels are allowed.
@export var cancel_windows: PackedInt32Array = PackedInt32Array()
## Move IDs that may be cancelled into during cancel_windows (data-driven strings).
@export var cancel_into: PackedStringArray = PackedStringArray()
## When true, cancels only arm after this move has connected (hit or block).
@export var cancel_on_hit_only: bool = true

@export_group("Movement")
## Forward displacement applied once when the move becomes active (fighter-local +X * facing).
@export var active_forward_boost: float = 0.0

@export_group("Boxes")
## Hitbox center relative to fighter origin (feet). X is mirrored by facing.
@export var hitbox_center: Vector3 = Vector3(0.65, 1.0, 0.0)
@export var hitbox_half_extents: Vector3 = Vector3(0.35, 0.3, 0.28)
@export var hitbox_notes: String = ""
@export var hurtbox_notes: String = ""


func total_frames() -> int:
	return startup + active + recovery


func is_active_on_frame(frame: int) -> bool:
	return frame >= startup and frame < startup + active


func allows_cancel_at(frame: int) -> bool:
	if cancel_windows.is_empty():
		return false
	for window_frame in cancel_windows:
		if int(window_frame) == frame:
			return true
	return false


func can_cancel_into(move_id: StringName) -> bool:
	if move_id == &"" or cancel_into.is_empty():
		return false
	var needle := String(move_id)
	for entry in cancel_into:
		if String(entry) == needle:
			return true
	return false
