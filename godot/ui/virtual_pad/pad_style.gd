## PadStyle — kid/phone-readable virtual pad chrome (original Circuit UI only).
##
## Oversized hit targets + high-contrast fills so thumbs land cleanly on mid-range
## phones without washing into busy stage lighting. Captions stay glanceable LP/RP.
class_name PadStyle
extends RefCounted

const MIN_ATTACK_BTN := 136.0
const MIN_BLOCK_BTN := Vector2(132.0, 116.0)
const MIN_DASH_BTN := Vector2(132.0, 100.0)
const MIN_STICK := 280.0
const MIN_KNOB := 96.0
## Attack / utility caption floors — short LP/RP/LK/RK beats long spelled words.
const MIN_ATTACK_LABEL := 30
const MIN_UTILITY_LABEL := 26
const MIN_HINT_LABEL := 18
const CAPTION_OUTLINE := 7
const MIN_OPACITY := 0.72

const LABEL_FG := Color(0.99, 0.99, 0.97, 1.0)
const OUTLINE := Color(0.0, 0.0, 0.0, 0.94)
const ATTACK_BG := Color(0.12, 0.16, 0.24, 0.9)
const ATTACK_BORDER := Color(0.95, 0.97, 1.0, 0.78)
const ATTACK_PRESS := Color(0.28, 0.62, 0.95, 0.94)
const BLOCK_BG := Color(0.36, 0.24, 0.1, 0.92)
const BLOCK_BORDER := Color(1.0, 0.82, 0.35, 0.9)
const BLOCK_PRESS := Color(0.72, 0.48, 0.12, 0.96)
const DASH_BG := Color(0.1, 0.28, 0.24, 0.9)
const DASH_BORDER := Color(0.45, 0.98, 0.78, 0.85)
const STICK_BASE := Color(0.08, 0.1, 0.14, 0.86)
const STICK_BASE_BORDER := Color(0.9, 0.94, 1.0, 0.72)
const STICK_KNOB := Color(0.94, 0.96, 1.0, 0.95)
const STICK_KNOB_BORDER := Color(1.0, 1.0, 1.0, 0.9)

## Primary pad captions — match ComboHint / training tips.
const CAP_LP := "LP"
const CAP_RP := "RP"
const CAP_LK := "LK"
const CAP_RK := "RK"
const CAP_BLOCK := "BLOCK"
const CAP_DASH := "DASH"
## Quiet specials coaching in tooltips only (no extra on-pad widgets).
const TIP_LP := "LP — special Down+LP"
const TIP_RP := "RP"
const TIP_LK := "LK"
const TIP_RK := "RK — launcher Down+RK"
const TIP_BLOCK := "BLOCK"
const TIP_DASH := "DASH"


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
	_apply_label(button, MIN_ATTACK_LABEL, LABEL_FG)
	var normal := round_box(ATTACK_BG, ATTACK_BORDER, 68.0)
	var pressed := round_box(ATTACK_PRESS, Color(1, 1, 1, 0.92), 68.0, 4)
	button.add_theme_stylebox_override("normal", normal)
	button.add_theme_stylebox_override("hover", normal)
	button.add_theme_stylebox_override("pressed", pressed)
	button.add_theme_stylebox_override("focus", pressed)


static func apply_block_button(button: Button) -> void:
	if button == null:
		return
	_apply_label(button, MIN_UTILITY_LABEL, Color(1.0, 0.94, 0.72, 1.0))
	var normal := round_box(BLOCK_BG, BLOCK_BORDER, 24.0)
	var pressed := round_box(BLOCK_PRESS, Color(1.0, 0.95, 0.65, 0.95), 24.0, 4)
	button.add_theme_stylebox_override("normal", normal)
	button.add_theme_stylebox_override("hover", normal)
	button.add_theme_stylebox_override("pressed", pressed)
	button.add_theme_stylebox_override("focus", pressed)


static func apply_dash_button(button: Button) -> void:
	if button == null:
		return
	_apply_label(button, MIN_UTILITY_LABEL, Color(0.82, 1.0, 0.92, 1.0))
	var normal := round_box(DASH_BG, DASH_BORDER, 20.0)
	var pressed := round_box(Color(0.18, 0.55, 0.45, 0.95), Color(0.75, 1.0, 0.9, 0.95), 20.0, 4)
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
	label.text = "MOVE"
	label.add_theme_font_size_override("font_size", MIN_HINT_LABEL)
	label.add_theme_color_override("font_color", Color(0.95, 0.97, 1.0, 0.92))
	label.add_theme_color_override("font_outline_color", OUTLINE)
	label.add_theme_constant_override("outline_size", CAPTION_OUTLINE)


## Clearer phone captions — LP/RP/LK/RK glance labels; specials live in tooltips.
static func apply_readable_captions(
	lp: Button, rp: Button, lk: Button, rk: Button, block: Button, dash: Button
) -> void:
	_set_caption(lp, CAP_LP, TIP_LP)
	_set_caption(rp, CAP_RP, TIP_RP)
	_set_caption(lk, CAP_LK, TIP_LK)
	_set_caption(rk, CAP_RK, TIP_RK)
	_set_caption(block, CAP_BLOCK, TIP_BLOCK)
	_set_caption(dash, CAP_DASH, TIP_DASH)


static func _set_caption(button: Button, caption: String, tip: String = "") -> void:
	if button == null:
		return
	button.text = caption
	button.tooltip_text = tip if tip != "" else caption


static func _apply_label(button: Button, size: int, fg: Color) -> void:
	button.add_theme_font_size_override("font_size", size)
	button.add_theme_color_override("font_color", fg)
	button.add_theme_color_override("font_outline_color", OUTLINE)
	button.add_theme_constant_override("outline_size", CAPTION_OUTLINE)
	button.clip_text = false
	button.autowrap_mode = TextServer.AUTOWRAP_OFF
	button.alignment = HORIZONTAL_ALIGNMENT_CENTER
