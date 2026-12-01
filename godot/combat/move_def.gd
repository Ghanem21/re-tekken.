## MoveDef — data-driven move resource (startup / active / recovery, boxes, cancels).
##
## Animations reference move IDs; combat logic must not hardcode frame numbers
## in FighterController scripts. Import path from CSV/JSON lands later.
class_name MoveDef
extends Resource

@export var move_id: StringName = &""
@export var display_name: String = ""

@export_group("Frames")
@export var startup: int = 0
@export var active: int = 0
@export var recovery: int = 0

@export_group("Damage")
@export var damage: float = 0.0
@export var chip_damage: float = 0.0

@export_group("Tags")
@export var is_launcher: bool = false
@export var is_throw: bool = false
@export var juggle_ok: bool = false
@export var wall_bounce: bool = false

@export_group("Cancel")
## Logical frame indices (from move start) where cancels are allowed.
@export var cancel_windows: PackedInt32Array = PackedInt32Array()

@export_group("Boxes (stubs)")
## Placeholder shape descriptors; real hit/hurt resources come in Phase 2.
@export var hitbox_notes: String = ""
@export var hurtbox_notes: String = ""

func total_frames() -> int:
	return startup + active + recovery
