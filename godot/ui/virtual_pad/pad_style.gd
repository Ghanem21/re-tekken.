## PadStyle — kid/phone-readable virtual pad chrome (original Circuit UI only).
##
## Oversized hit targets + high-contrast fills so thumbs land cleanly on mid-range
## phones without washing into busy stage lighting.
class_name PadStyle
extends RefCounted

const MIN_ATTACK_BTN := 120.0
const MIN_STICK := 260.0
const MIN_KNOB := 88.0
const MIN_LABEL := 24
const MIN_OPACITY := 0.68

const LABEL_FG := Color(0.99, 0.99, 0.97, 1.0)
const OUTLINE := Color(0.0, 0.0, 0.0, 0.9)
const ATTACK_BG := Color(0.12, 0.16, 0.24, 0.88)
const ATTACK_BORDER := Color(0.95, 0.97, 1.0, 0.72)
const ATTACK_PRESS := Color(0.28, 0.62, 0.95, 0.92)
const BLOCK_BG := Color(0.36, 0.24, 0.1, 0.9)
const BLOCK_BORDER := Color(1.0, 0.82, 0.35, 0.85)
const BLOCK_PRESS := Color(0.72, 0.48, 0.12, 0.95)
const DASH_BG := Color(0.1, 0.28, 0.24, 0.88)
const DASH_BORDER := Color(0.45, 0.98, 0.78, 0.8)
const STICK_BASE := Color(0.08, 0.1, 0.14, 0.82)
const STICK_BASE_BORDER := Color(0.9, 0.94, 1.0, 0.65)
const STICK_KNOB := Color(0.94, 0.96, 1.0, 0.92)
const STICK_KNOB_BORDER := Color(1.0, 1.0, 1.0, 0.85)


static func round_box(bg: Color, border: Color, radius: float, border_w: int = 3) -> StyleBoxFlat:
	var box := StyleBoxFlat.new()
	box.bg_color = bg
	box.border_color = border
	box.set_border_width_all(border_w)
	box.set_corner_radius_all(int(radius))
	box.set_content_margin_all(10.0)
	return box


static func apply_attack_button(button: Button) -> void:
	if button == null:
		return
	_apply_label(button, MIN_LABEL, LABEL_FG)
	var normal := round_box(ATTACK_BG, ATTACK_BORDER, 60.0)
	var pressed := round_box(ATTACK_PRESS, Color(1, 1, 1, 0.9), 60.0, 4)
	button.add_theme_stylebox_override("normal", normal)
	button.add_theme_stylebox_override("hover", normal)
	button.add_theme_stylebox_override("pressed", pressed)
	button.add_theme_stylebox_override("focus", pressed)


static func apply_block_button(button: Button) -> void:
	if button == null:
		return
	_apply_label(button, MIN_LABEL - 2, Color(1.0, 0.94, 0.72, 1.0))
	var normal := round_box(BLOCK_BG, BLOCK_BORDER, 22.0)
	var pressed := round_box(BLOCK_PRESS, Color(1.0, 0.95, 0.65, 0.95), 22.0, 4)
	button.add_theme_stylebox_override("normal", normal)
	button.add_theme_stylebox_override("hover", normal)
	button.add_theme_stylebox_override("pressed", pressed)
	button.add_theme_stylebox_override("focus", pressed)


static func apply_dash_button(button: Button) -> void:
	if button == null:
		return
	_apply_label(button, MIN_LABEL - 4, Color(0.82, 1.0, 0.92, 1.0))
	var normal := round_box(DASH_BG, DASH_BORDER, 18.0)
	var pressed := round_box(Color(0.18, 0.55, 0.45, 0.95), Color(0.75, 1.0, 0.9, 0.95), 18.0, 4)
	button.add_theme_stylebox_override("normal", normal)
	button.add_theme_stylebox_override("hover", normal)
	button.add_theme_stylebox_override("pressed", pressed)
	button.add_theme_stylebox_override("focus", pressed)


static func apply_stick_panels(base: Panel, knob: Panel) -> void:
	if base != null:
		base.add_theme_stylebox_override("panel", round_box(STICK_BASE, STICK_BASE_BORDER, 999.0, 4))
	if knob != null:
		knob.add_theme_stylebox_override("panel", round_box(STICK_KNOB, STICK_KNOB_BORDER, 999.0, 3))


static func apply_hint(label: Label) -> void:
	if label == null:
		return
	label.add_theme_font_size_override("font_size", 16)
	label.add_theme_color_override("font_color", Color(0.95, 0.97, 1.0, 0.85))
	label.add_theme_color_override("font_outline_color", OUTLINE)
	label.add_theme_constant_override("outline_size", 5)


static func _apply_label(button: Button, size: int, fg: Color) -> void:
	button.add_theme_font_size_override("font_size", size)
	button.add_theme_color_override("font_color", fg)
	button.add_theme_color_override("font_outline_color", OUTLINE)
	button.add_theme_constant_override("outline_size", 5)
