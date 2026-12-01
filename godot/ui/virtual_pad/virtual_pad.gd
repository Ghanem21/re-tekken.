## On-screen virtual pad stub for mobile (landscape).
##
## Left stick / d-pad zone + 4 attack buttons + block/dash.
## Opacity and scale belong in settings later; gesture assist is optional —
## never the only path. Feeds InputAdapter.set_virtual_action.
extends Control

@export var player_slot: int = 0

@onready var stick_area: Control = $StickArea
@onready var btn_lp: Button = $Buttons/LP
@onready var btn_rp: Button = $Buttons/RP
@onready var btn_lk: Button = $Buttons/LK
@onready var btn_rk: Button = $Buttons/RK
@onready var btn_block: Button = $Buttons/Block
@onready var btn_dash: Button = $Buttons/Dash


func _ready() -> void:
	_wire_button(btn_lp, &"lp")
	_wire_button(btn_rp, &"rp")
	_wire_button(btn_lk, &"lk")
	_wire_button(btn_rk, &"rk")
	_wire_button(btn_block, &"block")
	_wire_button(btn_dash, &"dash")
	stick_area.gui_input.connect(_on_stick_input)


func _wire_button(button: Button, action: StringName) -> void:
	button.button_down.connect(func() -> void:
		InputAdapter.set_virtual_action(player_slot, action, true)
	)
	button.button_up.connect(func() -> void:
		InputAdapter.set_virtual_action(player_slot, action, false)
	)


func _on_stick_input(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		if not event.pressed:
			_clear_stick()
			return
	elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and not event.pressed:
		_clear_stick()
		return
	if event is InputEventScreenTouch or event is InputEventScreenDrag or event is InputEventMouseButton or event is InputEventMouseMotion:
		var local := stick_area.get_local_mouse_position()
		var center := stick_area.size * 0.5
		var delta := local - center
		var max_r: float = minf(center.x, center.y)
		if max_r <= 0.0:
			return
		var dir := delta / max_r
		dir.x = clampf(dir.x, -1.0, 1.0)
		dir.y = clampf(dir.y, -1.0, 1.0)
		InputAdapter.set_virtual_axis(player_slot, &"horizontal", dir.x)
		InputAdapter.set_virtual_action(player_slot, &"up", dir.y < -0.45)
		InputAdapter.set_virtual_action(player_slot, &"down", dir.y > 0.45)


func _clear_stick() -> void:
	InputAdapter.set_virtual_axis(player_slot, &"horizontal", 0.0)
	InputAdapter.set_virtual_action(player_slot, &"up", false)
	InputAdapter.set_virtual_action(player_slot, &"down", false)
