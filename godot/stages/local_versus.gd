## Local versus / training — graybox stage shell, fixed-tick combat, virtual pad.
##
## CharacterDefs + StageDef come from MatchSetup (select screen). Scene defaults
## remain C01/C02 + Saltglass Pier only as editor fallback when MatchSetup is empty.
## Versus: optional SimpleCpuController. Training: TrainingDummyController recipes.
## CombatJuice adds phone-readable hit sparks + camera punch (presentation only).
extends Node3D

@onready var stage_root: Node3D = $Stage
@onready var p1: FighterController = $Fighters/P1
@onready var p2: FighterController = $Fighters/P2
@onready var camera: Camera3D = $Camera3D
@onready var hud = $UI/MatchHUD
@onready var pause_menu = $UI/PauseMenu
@onready var cpu: SimpleCpuController = $SimpleCpu
@onready var dummy: TrainingDummyController = $TrainingDummy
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
	if hud != null and hud.has_method("bind_pause") and pause_menu != null:
		hud.bind_pause(Callable(pause_menu, "toggle_pause"))
	_apply_control_mode()
	_wire_juice()
	MatchDirector.start_match([p1, p2])


func _wire_juice() -> void:
	if juice == null:
		return
	var flash := get_node_or_null("UI/HitFlash") as ColorRect
	juice.bind_presentation(camera, spark_pool, flash)


func set_cpu_enabled(is_enabled: bool) -> void:
	## Versus HUD CPU toggle.
	if MatchSetup.is_training():
		return
	MatchSetup.p2_is_cpu = is_enabled
	_configure_cpu(is_enabled)
	_configure_dummy(false)


func cycle_dummy_mode() -> void:
	## Training HUD cycles stand / block / crouch-block / jump / simple CPU.
	if not MatchSetup.is_training():
		return
	MatchSetup.cycle_dummy_mode()
	_apply_control_mode()
	if hud != null and hud.has_method("set_dummy_label"):
		hud.set_dummy_label(TrainingDummy.hud_button_text(MatchSetup.dummy_mode))


func _apply_control_mode() -> void:
	if MatchSetup.is_training():
		var use_cpu := TrainingDummy.is_cpu_mode(MatchSetup.dummy_mode)
		_configure_cpu(use_cpu)
		_configure_dummy(not use_cpu)
		if hud != null and hud.has_method("bind_training_dummy"):
			hud.bind_training_dummy(
				TrainingDummy.hud_button_text(MatchSetup.dummy_mode),
				Callable(self, "cycle_dummy_mode")
			)
		if hud != null and hud.has_method("bind_combo_fighter"):
			hud.bind_combo_fighter(p1)
	else:
		_configure_dummy(false)
		_configure_cpu(MatchSetup.p2_is_cpu)
		if hud != null and hud.has_method("bind_cpu_toggle"):
			hud.bind_cpu_toggle(MatchSetup.p2_is_cpu, Callable(self, "set_cpu_enabled"))


func _configure_cpu(is_enabled: bool) -> void:
	if cpu == null:
		return
	cpu.configure(1, p2, p1, is_enabled)


func _configure_dummy(is_enabled: bool) -> void:
	if dummy == null:
		return
	dummy.configure(1, is_enabled, MatchSetup.dummy_mode)


func _exit_tree() -> void:
	get_tree().paused = false
	MatchDirector.set_match_paused(false)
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
	# Phone-readable dual-fighter framing (side pad + soft hit-punch FOV/Z fit).
	var punch := Vector3.ZERO
	if juice != null:
		punch = FightCamera.clamp_punch_offset(juice.consume_punch_offset())
	var base_fov := FightCamera.apply(camera, p1.global_position, p2.global_position, punch)
	if juice != null and juice.has_method("set_framing_fov"):
		juice.set_framing_fov(base_fov)
	else:
		camera.fov = lerpf(camera.fov, base_fov, FightCamera.FOV_LERP)
