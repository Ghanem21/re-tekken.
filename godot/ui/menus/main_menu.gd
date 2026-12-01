## Main menu — brand-first Versus / Training entry into character select.
##
## Phone-readable composition: RE-TEKKEN hero, one tagline, one CTA group,
## soft atmosphere motion (original Aegis Circuit IP only).
extends Control

@export var select_scene: PackedScene

@onready var versus_button: Button = %VersusButton
@onready var training_button: Button = %TrainingButton
@onready var brand: Label = %Brand
@onready var circuit_tag: Label = %CircuitTag
@onready var tagline: Label = %Tagline
@onready var atmosphere_top: ColorRect = %AtmosphereTop
@onready var rail_left: ColorRect = %RailLeft
@onready var rail_sweep: ColorRect = %RailSweep

var _phase: float = 0.0
var _brand_base_size: int = 64


func _ready() -> void:
	if select_scene == null:
		select_scene = load("res://ui/menus/character_select.tscn") as PackedScene
	versus_button.pressed.connect(_on_versus)
	training_button.pressed.connect(_on_training)
	if tagline != null:
		tagline.text = "Phone-first arena fights. Original cast. Pick a mode."
	if circuit_tag != null:
		circuit_tag.text = "AEGIS CIRCUIT"
	_brand_base_size = brand.get_theme_font_size("font_size")
	_style_mode_button(versus_button, Color(0.95, 0.78, 0.28), Color(0.08, 0.1, 0.12))
	_style_mode_button(training_button, Color(0.35, 0.78, 0.82), Color(0.04, 0.1, 0.12))
	versus_button.grab_focus()


func _process(delta: float) -> void:
	_phase += delta
	# Brand breath — keeps the title as the living hero without noisy UI.
	if brand != null:
		var pulse := 1.0 + 0.035 * sin(_phase * 2.2)
		brand.add_theme_font_size_override("font_size", int(round(float(_brand_base_size) * pulse)))
		var gold := Color(0.97, 0.82, 0.32, 1.0)
		gold = gold.lerp(Color.WHITE, 0.08 + 0.08 * sin(_phase * 2.2))
		brand.add_theme_color_override("font_color", gold)
	# Soft top wash lift.
	if atmosphere_top != null:
		var c := atmosphere_top.color
		c.a = 0.86 + 0.06 * sin(_phase * 1.1)
		atmosphere_top.color = c
	# Gold rail shimmer.
	if rail_left != null:
		var rc := rail_left.color
		rc.a = 0.7 + 0.2 * absf(sin(_phase * 1.6))
		rail_left.color = rc
	# Horizontal sweep cue across the brand band.
	if rail_sweep != null:
		var t := fposmod(_phase * 0.35, 1.0)
		var y := 96.0 + t * 48.0
		rail_sweep.offset_top = y
		rail_sweep.offset_bottom = y + 3.0
		var sc := rail_sweep.color
		sc.a = 0.18 + 0.22 * sin(t * PI)
		rail_sweep.color = sc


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
