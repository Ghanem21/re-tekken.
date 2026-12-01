## PauseStyle — phone-readable pause/resume chrome (original Circuit UI only).
##
## One title + two oversized CTAs. No cards, chips, or secondary clutter.
class_name PauseStyle
extends RefCounted

const TITLE_SIZE := 56
const TITLE_OUTLINE := 10
const HINT_SIZE := 20
const HINT_OUTLINE := 5
const BUTTON_FONT := 28
const BUTTON_MIN := Vector2(320, 76)
const MIN_OPACITY := 0.78

const OUTLINE := Color(0.0, 0.0, 0.0, 0.92)
const TITLE_FG := Color(0.99, 0.96, 0.88, 1.0)
const HINT_FG := Color(0.88, 0.92, 0.96, 0.92)
const SCRIM := Color(0.02, 0.04, 0.07, 0.78)
const PANEL := Color(0.06, 0.09, 0.14, 0.92)
const PANEL_BORDER := Color(0.95, 0.88, 0.45, 0.55)
const RESUME_FILL := Color(0.92, 0.74, 0.22, 0.96)
const RESUME_TEXT := Color(0.08, 0.09, 0.1, 1.0)
const QUIT_FILL := Color(0.14, 0.18, 0.24, 0.94)
const QUIT_BORDER := Color(0.85, 0.9, 0.96, 0.45)
const QUIT_TEXT := Color(0.96, 0.97, 0.98, 1.0)


static func apply_title(label: Label) -> void:
	if label == null:
		return
	label.text = "PAUSED"
	label.add_theme_font_size_override("font_size", TITLE_SIZE)
	label.add_theme_color_override("font_color", TITLE_FG)
	label.add_theme_color_override("font_outline_color", OUTLINE)
	label.add_theme_constant_override("outline_size", TITLE_OUTLINE)


static func apply_hint(label: Label) -> void:
	if label == null:
		return
	label.text = "Tap Resume to keep fighting"
	label.add_theme_font_size_override("font_size", HINT_SIZE)
	label.add_theme_color_override("font_color", HINT_FG)
	label.add_theme_color_override("font_outline_color", OUTLINE)
	label.add_theme_constant_override("outline_size", HINT_OUTLINE)


static func apply_scrim(rect: ColorRect) -> void:
	if rect == null:
		return
	rect.color = SCRIM
	rect.mouse_filter = Control.MOUSE_FILTER_STOP


static func apply_panel(panel: Panel) -> void:
	if panel == null:
		return
	var box := StyleBoxFlat.new()
	box.bg_color = PANEL
	box.border_color = PANEL_BORDER
	box.set_border_width_all(3)
	box.set_corner_radius_all(18)
	box.set_content_margin_all(28.0)
	panel.add_theme_stylebox_override("panel", box)


static func apply_resume_button(button: Button) -> void:
	_apply_cta(button, "RESUME", RESUME_FILL, Color(1.0, 0.95, 0.7, 0.95), RESUME_TEXT)


static func apply_quit_button(button: Button) -> void:
	_apply_cta(button, "QUIT TO MENU", QUIT_FILL, QUIT_BORDER, QUIT_TEXT)


static func _apply_cta(button: Button, caption: String, fill: Color, border: Color, fg: Color) -> void:
	if button == null:
		return
	button.text = caption
	button.custom_minimum_size = BUTTON_MIN
	button.add_theme_font_size_override("font_size", BUTTON_FONT)
	button.add_theme_color_override("font_color", fg)
	button.add_theme_color_override("font_hover_color", fg)
	button.add_theme_color_override("font_pressed_color", fg)
	button.add_theme_color_override("font_focus_color", fg)
	button.add_theme_color_override("font_outline_color", OUTLINE)
	button.add_theme_constant_override("outline_size", 5)
	var normal := StyleBoxFlat.new()
	normal.bg_color = fill
	normal.border_color = border
	normal.set_border_width_all(3)
	normal.set_corner_radius_all(14)
	normal.set_content_margin_all(14.0)
	var hover := normal.duplicate() as StyleBoxFlat
	hover.bg_color = fill.lightened(0.1)
	hover.border_color = Color.WHITE
	var pressed := normal.duplicate() as StyleBoxFlat
	pressed.bg_color = fill.darkened(0.12)
	button.add_theme_stylebox_override("normal", normal)
	button.add_theme_stylebox_override("hover", hover)
	button.add_theme_stylebox_override("pressed", pressed)
	button.add_theme_stylebox_override("focus", hover)
