## PauseStyle — phone-readable pause/resume chrome (original Circuit UI only).
##
## One title + two oversized CTAs. CTA/scrim floors live on HudStyle; this
## keeps title/hint/panel presentation without clutter.
class_name PauseStyle
extends RefCounted

const TITLE_SIZE := 56
const TITLE_OUTLINE := 10
const HINT_SIZE := 22
const HINT_OUTLINE := 6
## Mirrors HudStyle pause CTA floors so smokes can assert either surface.
const BUTTON_FONT := HudStyle.PAUSE_RESUME_FONT
const BUTTON_MIN := HudStyle.PAUSE_RESUME_MIN
const MIN_OPACITY := 0.78

const OUTLINE := Color(0.0, 0.0, 0.0, 0.92)
const TITLE_FG := Color(0.99, 0.96, 0.88, 1.0)
const HINT_FG := Color(0.9, 0.94, 0.98, 0.94)
const SCRIM := HudStyle.PAUSE_SCRIM
const PANEL := Color(0.05, 0.08, 0.12, 0.94)
const PANEL_BORDER := Color(0.95, 0.88, 0.45, 0.55)
const RESUME_FILL := HudStyle.PAUSE_RESUME_FILL
const RESUME_TEXT := HudStyle.PAUSE_RESUME_TEXT
const QUIT_FILL := HudStyle.PAUSE_QUIT_FILL
const QUIT_BORDER := HudStyle.PAUSE_QUIT_BORDER
const QUIT_TEXT := HudStyle.PAUSE_QUIT_TEXT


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
	label.text = "Tap RESUME to keep fighting"
	label.add_theme_font_size_override("font_size", HINT_SIZE)
	label.add_theme_color_override("font_color", HINT_FG)
	label.add_theme_color_override("font_outline_color", OUTLINE)
	label.add_theme_constant_override("outline_size", HINT_OUTLINE)


static func apply_scrim(rect: ColorRect) -> void:
	HudStyle.apply_pause_scrim(rect)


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
	HudStyle.apply_pause_resume_cta(button)


static func apply_quit_button(button: Button) -> void:
	HudStyle.apply_pause_quit_cta(button)
