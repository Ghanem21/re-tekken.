## Local versus — graybox stage shell, fixed-tick combat, virtual pad.
##
## CharacterDefs + StageDef come from MatchSetup (select screen). Scene defaults
## remain C01/C02 + Saltglass Pier only as editor fallback when MatchSetup is empty.
## Optional SimpleCpuController drives P2 through InputAdapter when enabled.
## CombatJuice adds phone-readable hit sparks + camera punch (presentation only).
extends Node3D

@onready var stage_root: Node3D = $Stage
@onready var p1: FighterController = $Fighters/P1
@onready var p2: FighterController = $Fighters/P2
@onready var camera: Camera3D = $Camera3D
@onready var hud = $UI/MatchHUD
@onready var cpu: SimpleCpuController = $SimpleCpu
@onready var juice: CombatJuice = $CombatJuice
@onready var spark_pool: HitSparkPool = $HitSparkPool


func _ready() -> void:
	var stage_def := MatchSetup.ensure_stage()
	StageVisual.apply(stage_root, stage_def)
	if MatchSetup.p1_character != null:
		p1.apply_character_def(MatchSetup.p1_character)
	if MatchSetup.p2_character != null:
		p2.apply_character_def(MatchSetup.p2_character)
	if hud != null and hud.has_method("bind_fighters"):
		hud.bind_fighters(p1, p2)
	if hud != null and hud.has_method("set_stage_name") and stage_def != null:
		hud.set_stage_name(stage_def.public_name)
	_configure_cpu(MatchSetup.p2_is_cpu)
	if hud != null and hud.has_method("bind_cpu_toggle"):
		hud.bind_cpu_toggle(MatchSetup.p2_is_cpu, Callable(self, "set_cpu_enabled"))
	_wire_juice()
	MatchDirector.start_match([p1, p2])


func _wire_juice() -> void:
	if juice == null:
		return
	var flash := get_node_or_null("UI/HitFlash") as ColorRect
	juice.bind_presentation(camera, spark_pool, flash)


func set_cpu_enabled(is_enabled: bool) -> void:
	MatchSetup.p2_is_cpu = is_enabled
	_configure_cpu(is_enabled)


func _configure_cpu(is_enabled: bool) -> void:
	if cpu == null:
		return
	cpu.configure(1, p2, p1, is_enabled)


func _exit_tree() -> void:
	InputAdapter.set_device_muted(1, false)
	InputAdapter.clear_virtual(1)


func _process(_delta: float) -> void:
	_update_camera()
	_sync_input_facing()


func _sync_input_facing() -> void:
	## Forward-relative special motions need facing hints (input layer only).
	if p1 != null:
		InputAdapter.set_facing_hint(0, p1.facing)
	if p2 != null:
		InputAdapter.set_facing_hint(1, p2.facing)


func _update_camera() -> void:
	if p1 == null or p2 == null or camera == null:
		return
	var mid_x := (p1.global_position.x + p2.global_position.x) * 0.5
	var dist := absf(p1.global_position.x - p2.global_position.x)
	var target := Vector3(mid_x, 2.3, clampf(7.5 + dist * 0.35, 7.5, 11.0))
	if juice != null:
		target += juice.consume_punch_offset()
	camera.global_position = camera.global_position.lerp(target, 0.08)
	camera.look_at(Vector3(mid_x, 1.2, 0.0), Vector3.UP)
