## StageDef — selectable arena identity + broadcast-readable look data.
##
## Original Circuit venues only. No third-party stage names or likenesses.
class_name StageDef
extends Resource

@export var stage_id: String = "s00"
@export var public_name: String = ""
@export var tagline: String = ""
## Visual recipe key used by StageVisual (pier, quarry, rail, …).
@export var backdrop_kind: String = "pier"

@export_group("Color blocks (phone-readable)")
@export var floor_color: Color = Color(0.22, 0.24, 0.28)
@export var wall_color: Color = Color(0.35, 0.32, 0.28)
@export var accent_color: Color = Color(0.95, 0.78, 0.28)
@export var trim_color: Color = Color(0.15, 0.55, 0.58)
@export var sky_color: Color = Color(0.55, 0.72, 0.86)

@export_group("Fight-rig light triad")
@export var key_color: Color = Color(1.0, 0.96, 0.9)
@export var fill_color: Color = Color(0.65, 0.75, 0.9)
@export var rim_color: Color = Color(0.95, 0.92, 0.85)
@export var key_energy: float = 1.15
@export var fill_energy: float = 0.35
@export var rim_energy: float = 0.55
