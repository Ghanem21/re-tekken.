## Main menu — brand-first mode select into character select.
##
## Phone-readable composition: RE-TEKKEN hero, one tagline, large FIGHT /
## TRAINING / OPTIONS tiles (original Aegis Circuit IP only — no clutter).
extends Control

@export var select_scene: PackedScene

@onready var fight_button: Button = %FightButton
@onready var training_button: Button = %TrainingButton
@onready var options_button: Button = %OptionsButton
@onready var brand: Label = %Brand
@onready var circuit_tag: Label = %CircuitTag
@onready var tagline: Label = %Tagline
@onready var mode_hint: Label = %ModeHint
@onready var mode_hint_plate: PanelContainer = %ModeHintPlate
@onready var atmosphere_top: ColorRect = %AtmosphereTop
@onready var atmosphere_floor: ColorRect = %AtmosphereFloor
@onready var rail_left: ColorRect = %RailLeft
@onready var rail_sweep: ColorRect = %RailSweep
@onready var arena_band: ColorRect = %ArenaBand

var _phase: float = 0.0
var _brand_base_size: int = 64
var _fight_focus: float = 0.0
var _training_focus: float = 0.0
var _options_focus: float = 0.0
var _options_tip_index: int = 0
var _hint_pulse: float = 0.0

const _OPTIONS_TIPS := [
	"OPTIONS · Pad ON · Easy touch · Locked landscape",
	"OPTIONS · Big buttons for phones — tap FIGHT when ready",
	"OPTIONS · Training uses a practice dummy with block / jump",
	"OPTIONS · Rematch keeps the same fighters — Quit returns here",
]


func _ready() -> void:
	if select_scene == null:
		select_scene = load("res://ui/menus/character_select.tscn") as PackedScene
	fight_button.pressed.connect(_on_fight)
	training_button.pressed.connect(_on_training)
	options_button.pressed.connect(_on_options)
	_wire_cta_focus(fight_button)
	_wire_cta_focus(training_button)
	_wire_cta_focus(options_button)
	if tagline != null:
		tagline.text = "Phone-first arena fights. Original cast. Pick a mode."
	if circuit_tag != null:
		circuit_tag.text = "AEGIS CIRCUIT"
	_brand_base_size = brand.get_theme_font_size("font_size")
	HudStyle.apply_mode_tile(fight_button, HudStyle.MODE_FIGHT_FILL, HudStyle.MODE_FIGHT_TEXT)
	HudStyle.apply_mode_tile(training_button, HudStyle.MODE_TRAIN_FILL, HudStyle.MODE_TRAIN_TEXT)
	HudStyle.apply_mode_tile(options_button, HudStyle.MODE_OPTIONS_FILL, HudStyle.MODE_OPTIONS_TEXT)
	fight_button.text = "FIGHT"
	training_button.text = "TRAINING"
	options_button.text = "OPTIONS"
	HudStyle.apply_mode_hint_plate(mode_hint_plate)
	HudStyle.apply_mode_hint(mode_hint)
	if mode_hint != null:
		mode_hint.text = "Tap FIGHT for a match · TRAINING to practice"
	_prepare_motion_pivots()
	fight_button.grab_focus()


func _prepare_motion_pivots() -> void:
	## Scale/sway from center so layout chrome stays calm.
	if brand != null:
		brand.pivot_offset = brand.size * 0.5
	for btn in [fight_button, training_button, options_button]:
		if btn != null:
			btn.pivot_offset = Vector2(btn.size.x * 0.5, btn.size.y * 0.5)


func _wire_cta_focus(btn: Button) -> void:
	if btn == null:
		return
	btn.focus_entered.connect(_on_cta_focus_changed)
	btn.focus_exited.connect(_on_cta_focus_changed)
	btn.mouse_entered.connect(_on_cta_focus_changed)
	btn.mouse_exited.connect(_on_cta_focus_changed)


func _on_cta_focus_changed() -> void:
	## Instant nudge so phone thumbs feel the active CTA without waiting a full lerp.
	if fight_button != null and (fight_button.has_focus() or fight_button.is_hovered()):
		_fight_focus = maxf(_fight_focus, 0.55)
	if training_button != null and (training_button.has_focus() or training_button.is_hovered()):
		_training_focus = maxf(_training_focus, 0.55)
	if options_button != null and (options_button.has_focus() or options_button.is_hovered()):
		_options_focus = maxf(_options_focus, 0.55)


func _process(delta: float) -> void:
	_phase += delta
	_idle_brand_motion()
	_idle_atmosphere_motion()
	_focus_cta_motion(delta)
	_tick_hint_pulse(delta)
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
	_fight_focus = _tick_focus_pulse(_fight_focus, fight_button, delta)
	_training_focus = _tick_focus_pulse(_training_focus, training_button, delta)
	_options_focus = _tick_focus_pulse(_options_focus, options_button, delta)
	_apply_cta_pulse(fight_button, _fight_focus, HudStyle.MODE_FIGHT_FILL)
	_apply_cta_pulse(training_button, _training_focus, HudStyle.MODE_TRAIN_FILL)
	_apply_cta_pulse(options_button, _options_focus, HudStyle.MODE_OPTIONS_FILL)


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


func _on_fight() -> void:
	MatchSetup.set_versus()
	MatchSetup.clear()
	_go_select()


func _on_training() -> void:
	MatchSetup.set_training()
	MatchSetup.clear()
	_go_select()


func _tick_hint_pulse(delta: float) -> void:
	## Ease OPTIONS tip pulse back to rest after a cycle tap.
	if _hint_pulse <= 0.0:
		return
	_hint_pulse = maxf(0.0, _hint_pulse - delta * 2.8)
	var t := clampf(_hint_pulse, 0.0, 1.0)
	if mode_hint != null:
		mode_hint.modulate = Color.WHITE.lerp(
			Color(1.0 + HudStyle.MODE_HINT_PULSE, 1.0 + HudStyle.MODE_HINT_PULSE * 0.5, 1.0, 1.0),
			t
		)
	if mode_hint_plate != null:
		mode_hint_plate.modulate = Color(1.0, 1.0, 1.0, 0.92 + 0.08 * t)


func _on_options() -> void:
	## No options panel yet — cycle kid-readable tips on the quiet tip plate.
	HudStyle.apply_mode_hint_plate(mode_hint_plate)
	if mode_hint == null:
		return
	HudStyle.apply_mode_hint(mode_hint)
	mode_hint.text = _OPTIONS_TIPS[_options_tip_index % _OPTIONS_TIPS.size()]
	_options_tip_index = (_options_tip_index + 1) % _OPTIONS_TIPS.size()
	HudStyle.pulse_mode_hint(mode_hint, mode_hint_plate)
	_hint_pulse = 1.0


func _go_select() -> void:
	if select_scene == null:
		push_error("Main menu: missing character_select.tscn")
		return
	get_tree().change_scene_to_packed(select_scene)
