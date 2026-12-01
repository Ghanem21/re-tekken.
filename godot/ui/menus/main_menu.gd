## Main menu — brand-first Versus / Training entry into character select.
##
## Phone-readable composition: RE-TEKKEN hero, one tagline, one CTA group,
## light idle + focus motion (original Aegis Circuit IP only — no clutter).
extends Control

@export var select_scene: PackedScene

@onready var versus_button: Button = %VersusButton
@onready var training_button: Button = %TrainingButton
@onready var brand: Label = %Brand
@onready var circuit_tag: Label = %CircuitTag
@onready var tagline: Label = %Tagline
@onready var atmosphere_top: ColorRect = %AtmosphereTop
@onready var atmosphere_floor: ColorRect = %AtmosphereFloor
@onready var rail_left: ColorRect = %RailLeft
@onready var rail_sweep: ColorRect = %RailSweep
@onready var arena_band: ColorRect = %ArenaBand

var _phase: float = 0.0
var _brand_base_size: int = 64
var _versus_focus: float = 0.0
var _training_focus: float = 0.0


func _ready() -> void:
	if select_scene == null:
		select_scene = load("res://ui/menus/character_select.tscn") as PackedScene
	versus_button.pressed.connect(_on_versus)
	training_button.pressed.connect(_on_training)
	_wire_cta_focus(versus_button)
	_wire_cta_focus(training_button)
	if tagline != null:
		tagline.text = "Phone-first arena fights. Original cast. Pick a mode."
	if circuit_tag != null:
		circuit_tag.text = "AEGIS CIRCUIT"
	_brand_base_size = brand.get_theme_font_size("font_size")
	_style_mode_button(versus_button, Color(0.95, 0.78, 0.28), Color(0.08, 0.1, 0.12))
	_style_mode_button(training_button, Color(0.35, 0.78, 0.82), Color(0.04, 0.1, 0.12))
	_prepare_motion_pivots()
	versus_button.grab_focus()


func _prepare_motion_pivots() -> void:
	## Scale/sway from center so layout chrome stays calm.
	if brand != null:
		brand.pivot_offset = brand.size * 0.5
	if versus_button != null:
		versus_button.pivot_offset = Vector2(versus_button.size.x * 0.5, versus_button.size.y * 0.5)
	if training_button != null:
		training_button.pivot_offset = Vector2(
			training_button.size.x * 0.5, training_button.size.y * 0.5
		)


func _wire_cta_focus(btn: Button) -> void:
	if btn == null:
		return
	btn.focus_entered.connect(_on_cta_focus_changed)
	btn.focus_exited.connect(_on_cta_focus_changed)
	btn.mouse_entered.connect(_on_cta_focus_changed)
	btn.mouse_exited.connect(_on_cta_focus_changed)


func _on_cta_focus_changed() -> void:
	## Instant nudge so phone thumbs feel the active CTA without waiting a full lerp.
	if versus_button != null and (versus_button.has_focus() or versus_button.is_hovered()):
		_versus_focus = maxf(_versus_focus, 0.55)
	if training_button != null and (training_button.has_focus() or training_button.is_hovered()):
		_training_focus = maxf(_training_focus, 0.55)


func _process(delta: float) -> void:
	_phase += delta
	_idle_brand_motion()
	_idle_atmosphere_motion()
	_focus_cta_motion(delta)
	# Keep pivots honest after first layout pass.
	if brand != null and brand.pivot_offset == Vector2.ZERO and brand.size.x > 1.0:
		_prepare_motion_pivots()


func _idle_brand_motion() -> void:
	# Brand breath — living hero without noisy UI chrome.
	if brand != null:
		var pulse := 1.0 + 0.04 * sin(_phase * 2.1)
		brand.add_theme_font_size_override("font_size", int(round(float(_brand_base_size) * pulse)))
		var gold := Color(0.97, 0.82, 0.32, 1.0)
		gold = gold.lerp(Color.WHITE, 0.1 + 0.1 * sin(_phase * 2.1))
		brand.add_theme_color_override("font_color", gold)
		# Micro sway — readable on phones, never a bounce carnival.
		var sway := sin(_phase * 1.35) * 0.012
		brand.rotation = sway
		brand.scale = Vector2.ONE * (1.0 + 0.018 * sin(_phase * 1.7))
	if circuit_tag != null:
		var a := 0.78 + 0.18 * (0.5 + 0.5 * sin(_phase * 1.4))
		circuit_tag.modulate = Color(1, 1, 1, a)
	if tagline != null:
		tagline.modulate.a = 0.88 + 0.08 * sin(_phase * 0.9)


func _idle_atmosphere_motion() -> void:
	if atmosphere_top != null:
		var c := atmosphere_top.color
		c.a = 0.86 + 0.07 * sin(_phase * 1.05)
		atmosphere_top.color = c
	if atmosphere_floor != null:
		var fc := atmosphere_floor.color
		fc.a = 0.55 + 0.1 * sin(_phase * 0.85 + 0.6)
		atmosphere_floor.color = fc
	if rail_left != null:
		var rc := rail_left.color
		rc.a = 0.68 + 0.24 * absf(sin(_phase * 1.55))
		rail_left.color = rc
	if rail_sweep != null:
		var t := fposmod(_phase * 0.32, 1.0)
		var y := 96.0 + t * 52.0
		rail_sweep.offset_top = y
		rail_sweep.offset_bottom = y + 3.0
		var sc := rail_sweep.color
		sc.a = 0.16 + 0.26 * sin(t * PI)
		rail_sweep.color = sc
	if arena_band != null:
		var bc := arena_band.color
		bc.a = 0.16 + 0.1 * (0.5 + 0.5 * sin(_phase * 1.2))
		arena_band.color = bc


func _focus_cta_motion(delta: float) -> void:
	_versus_focus = _tick_focus_pulse(
		_versus_focus, versus_button, delta
	)
	_training_focus = _tick_focus_pulse(
		_training_focus, training_button, delta
	)
	_apply_cta_pulse(versus_button, _versus_focus, Color(0.95, 0.78, 0.28))
	_apply_cta_pulse(training_button, _training_focus, Color(0.35, 0.82, 0.86))


func _tick_focus_pulse(current: float, btn: Button, delta: float) -> float:
	if btn == null:
		return 0.0
	var hot := btn.has_focus() or btn.is_hovered()
	var target := 1.0 if hot else 0.0
	return move_toward(current, target, delta * (9.0 if hot else 5.5))


func _apply_cta_pulse(btn: Button, pulse: float, accent: Color) -> void:
	if btn == null:
		return
	if btn.pivot_offset == Vector2.ZERO and btn.size.x > 1.0:
		btn.pivot_offset = btn.size * 0.5
	var scale_up := 1.0 + 0.045 * pulse
	btn.scale = Vector2(scale_up, scale_up)
	# Soft lift in modulate — no extra badges or stickers.
	var lift := Color.WHITE.lerp(accent.lightened(0.35), 0.12 * pulse)
	btn.modulate = lift


func _style_mode_button(btn: Button, fill: Color, text: Color) -> void:
	if btn == null:
		return
	var normal := StyleBoxFlat.new()
	normal.bg_color = fill.darkened(0.12)
	normal.set_corner_radius_all(10)
	normal.set_border_width_all(2)
	normal.border_color = fill.lightened(0.15)
	normal.content_margin_left = 18
	normal.content_margin_right = 18
	normal.content_margin_top = 12
	normal.content_margin_bottom = 12

	var hover := normal.duplicate() as StyleBoxFlat
	hover.bg_color = fill.lightened(0.08)
	hover.border_color = Color.WHITE

	var pressed := normal.duplicate() as StyleBoxFlat
	pressed.bg_color = fill.darkened(0.22)

	var focus := normal.duplicate() as StyleBoxFlat
	focus.border_color = Color(1, 1, 1, 0.95)
	focus.set_border_width_all(3)

	btn.add_theme_stylebox_override("normal", normal)
	btn.add_theme_stylebox_override("hover", hover)
	btn.add_theme_stylebox_override("pressed", pressed)
	btn.add_theme_stylebox_override("focus", focus)
	btn.add_theme_color_override("font_color", text)
	btn.add_theme_color_override("font_hover_color", text)
	btn.add_theme_color_override("font_pressed_color", text)
	btn.add_theme_color_override("font_focus_color", text)


func _on_versus() -> void:
	MatchSetup.set_versus()
	MatchSetup.clear()
	_go_select()


func _on_training() -> void:
	MatchSetup.set_training()
	MatchSetup.clear()
	_go_select()


func _go_select() -> void:
	if select_scene == null:
		push_error("Main menu: missing character_select.tscn")
		return
	get_tree().change_scene_to_packed(select_scene)
