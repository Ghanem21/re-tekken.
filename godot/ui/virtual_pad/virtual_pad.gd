## On-screen virtual pad for mobile (landscape).
##
## Left stick + 4 attack buttons + block (+ dash). Opacity/scale from SettingsStub.
## Feeds InputAdapter only — never bypasses the unified action stream.
## Kid/phone readability: oversized targets + high-contrast Circuit chrome.
extends Control

@export var player_slot: int = 0
@export var auto_hide_on_keyboard_only: bool = false

@onready var root_panel: Control = $PadRoot
@onready var stick_area: Control = $PadRoot/StickArea
@onready var stick_base: Panel = $PadRoot/StickArea/Base
@onready var stick_knob: Panel = $PadRoot/StickArea/Knob
@onready var stick_hint: Label = $PadRoot/StickArea/Hint
@onready var buttons: Control = $PadRoot/Buttons
@onready var btn_lp: Button = $PadRoot/Buttons/LP
@onready var btn_rp: Button = $PadRoot/Buttons/RP
@onready var btn_lk: Button = $PadRoot/Buttons/LK
@onready var btn_rk: Button = $PadRoot/Buttons/RK
@onready var btn_block: Button = $PadRoot/Buttons/Block
@onready var btn_dash: Button = $PadRoot/Buttons/Dash

var _settings: SettingsStub
var _stick_touch_index: int = -1
var _stick_active: bool = false
var _opacity: float = 0.72
var _scale: float = 1.05


func _ready() -> void:
	_settings = SettingsStub.new()
	InputAdapter.apply_settings(_settings)
	_opacity = _settings.virtual_pad_opacity
	_scale = _settings.virtual_pad_scale
	visible = _settings.show_virtual_pad
	_apply_visual_style()
	_wire_button(btn_lp, &"lp")
	_wire_button(btn_rp, &"rp")
	_wire_button(btn_lk, &"lk")
	_wire_button(btn_rk, &"rk")
	_wire_button(btn_block, &"block")
	_wire_button(btn_dash, &"dash")
	stick_area.gui_input.connect(_on_stick_input)
	resized.connect(_layout_pad)
	_layout_pad()
	_reset_knob()


func apply_settings(settings: SettingsStub) -> void:
	if settings == null:
		return
	_settings = settings
	_opacity = settings.virtual_pad_opacity
	_scale = settings.virtual_pad_scale
	visible = settings.show_virtual_pad
	InputAdapter.apply_settings(settings)
	_apply_visual_style()
	_layout_pad()


func _apply_visual_style() -> void:
	modulate = Color(1, 1, 1, clampf(_opacity, PadStyle.MIN_OPACITY, 0.94))
	PadStyle.apply_stick_panels(stick_base, stick_knob)
	PadStyle.apply_hint(stick_hint)
	PadStyle.apply_attack_button(btn_lp)
	PadStyle.apply_attack_button(btn_rp)
	PadStyle.apply_attack_button(btn_lk)
	PadStyle.apply_attack_button(btn_rk)
	PadStyle.apply_block_button(btn_block)
	PadStyle.apply_dash_button(btn_dash)
	PadStyle.apply_readable_captions(btn_lp, btn_rp, btn_lk, btn_rk, btn_block, btn_dash)
	for b in [btn_lp, btn_rp, btn_lk, btn_rk, btn_block, btn_dash]:
		b.focus_mode = Control.FOCUS_NONE
		b.mouse_filter = Control.MOUSE_FILTER_STOP
		b.action_mode = BaseButton.ACTION_MODE_BUTTON_PRESS


func _layout_pad() -> void:
	if root_panel == null:
		return
	var vp := size
	if vp.x <= 1.0 or vp.y <= 1.0:
		vp = get_viewport_rect().size
	var s := clampf(_scale, 0.95, 1.35)
	var margin := 20.0 * s
	var stick_size := Vector2(PadStyle.MIN_STICK, PadStyle.MIN_STICK) * s
	var cluster := Vector2(560, 390) * s

	root_panel.set_anchors_preset(Control.PRESET_FULL_RECT)
	root_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE

	stick_area.position = Vector2(margin, vp.y - stick_size.y - margin)
	stick_area.size = stick_size
	stick_base.set_anchors_preset(Control.PRESET_FULL_RECT)
	stick_base.offset_left = 10
	stick_base.offset_top = 10
	stick_base.offset_right = -10
	stick_base.offset_bottom = -10

	buttons.position = Vector2(vp.x - cluster.x - margin, vp.y - cluster.y - margin)
	buttons.size = cluster
	_place_attack_cluster(s)
	_reset_knob()


func _place_attack_cluster(s: float) -> void:
	## Arcade diamond: RP top, LP left, RK right, LK bottom; Block / Dash beside.
	var btn := PadStyle.MIN_ATTACK_BTN * s
	var gap := 18.0 * s
	var origin := Vector2(20.0 * s, 24.0 * s)
	_set_btn(btn_rp, origin + Vector2(btn + gap * 0.5, 0.0), btn)
	_set_btn(btn_lp, origin + Vector2(0.0, btn * 0.55), btn)
	_set_btn(btn_rk, origin + Vector2(btn * 1.15 + gap, btn * 0.55), btn)
	_set_btn(btn_lk, origin + Vector2(btn + gap * 0.5, btn * 1.1), btn)
	var side_x := origin.x + btn * 2.4 + gap * 2.0
	_set_btn(btn_block, Vector2(side_x, origin.y + btn * 0.25), PadStyle.MIN_BLOCK_BTN * s)
	_set_btn(btn_dash, Vector2(side_x, origin.y + btn * 1.15), PadStyle.MIN_DASH_BTN * s)


func _set_btn(button: Button, pos: Vector2, size_val) -> void:
	button.position = pos
	if size_val is Vector2:
		button.size = size_val
	else:
		button.size = Vector2(size_val, size_val)
	button.custom_minimum_size = button.size


func _wire_button(button: Button, action: StringName) -> void:
	button.button_down.connect(func() -> void:
		InputAdapter.set_virtual_action(player_slot, action, true)
		button.modulate = Color(1.2, 1.2, 1.15, 1.0)
	)
	button.button_up.connect(func() -> void:
		InputAdapter.set_virtual_action(player_slot, action, false)
		button.modulate = Color(1, 1, 1, 1)
	)


func _on_stick_input(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		var touch := event as InputEventScreenTouch
		if touch.pressed:
			if _stick_touch_index == -1:
				_stick_touch_index = touch.index
				_stick_active = true
				_update_stick_from_local(touch.position)
		elif touch.index == _stick_touch_index:
			_stick_touch_index = -1
			_clear_stick()
		return

	if event is InputEventScreenDrag:
		var drag := event as InputEventScreenDrag
		if drag.index == _stick_touch_index or (_stick_touch_index == -1 and _stick_active):
			_update_stick_from_local(drag.position)
		return

	# Mouse / editor preview path.
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		if event.pressed:
			_stick_active = true
			_update_stick_from_local(stick_area.get_local_mouse_position())
		else:
			_clear_stick()
		return
	if event is InputEventMouseMotion and _stick_active and _stick_touch_index == -1:
		if Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
			_update_stick_from_local(stick_area.get_local_mouse_position())


func _update_stick_from_local(local: Vector2) -> void:
	var center := stick_area.size * 0.5
	var delta := local - center
	var max_r: float = minf(center.x, center.y) * 0.92
	if max_r <= 0.0:
		return
	if delta.length() > max_r:
		delta = delta.normalized() * max_r

	var dead := LeniencyPresets.stick_deadzone(InputAdapter.leniency_preset)
	var gate := LeniencyPresets.stick_gate(InputAdapter.leniency_preset)
	var dir := delta / max_r
	if dir.length() < dead:
		dir = Vector2.ZERO

	InputAdapter.set_virtual_axis(player_slot, &"horizontal", clampf(dir.x, -1.0, 1.0))
	InputAdapter.set_virtual_action(player_slot, &"up", dir.y < -gate)
	InputAdapter.set_virtual_action(player_slot, &"down", dir.y > gate)

	if stick_knob:
		stick_knob.position = center + delta - stick_knob.size * 0.5


func _clear_stick() -> void:
	_stick_active = false
	_stick_touch_index = -1
	InputAdapter.set_virtual_axis(player_slot, &"horizontal", 0.0)
	InputAdapter.set_virtual_action(player_slot, &"up", false)
	InputAdapter.set_virtual_action(player_slot, &"down", false)
	_reset_knob()


func _reset_knob() -> void:
	if stick_knob == null or stick_area == null:
		return
	var center := stick_area.size * 0.5
	var s := clampf(_scale, 0.95, 1.35)
	stick_knob.size = Vector2(PadStyle.MIN_KNOB, PadStyle.MIN_KNOB) * s
	stick_knob.position = center - stick_knob.size * 0.5


func _notification(what: int) -> void:
	if what == NOTIFICATION_RESIZED:
		_layout_pad()
