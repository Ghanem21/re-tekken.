## HudStyle — phone-readable match HUD presentation helpers.
##
## Prefer high-contrast fills + outline text so labels survive noon OLED glare
## and busy stage backdrops (roster bible / preferences: graphics matter).
class_name HudStyle
extends RefCounted

const NAME_SIZE := 22
const TIMER_SIZE := 40
const ROUND_SIZE := 18
const STAGE_SIZE := 16
const BANNER_SIZE := 56
const BANNER_OUTLINE := 10
const BUTTON_SIZE := 18

const P1_FILL := Color(0.18, 0.78, 0.42, 1.0)
const P2_FILL := Color(0.95, 0.42, 0.28, 1.0)
const BAR_BG := Color(0.06, 0.07, 0.09, 0.82)
const OUTLINE := Color(0.0, 0.0, 0.0, 0.9)
const LABEL_FG := Color(0.98, 0.98, 0.96, 1.0)
const TIMER_FG := Color(1.0, 0.95, 0.55, 1.0)
const STAGE_FG := Color(0.88, 0.93, 0.96, 1.0)
const BANNER_ROUND := Color(1.0, 0.92, 0.45, 1.0)
const BANNER_FIGHT := Color(1.0, 0.98, 0.92, 1.0)
const BANNER_KO := Color(1.0, 0.35, 0.28, 1.0)
const BANNER_WIN := Color(0.45, 0.95, 0.55, 1.0)
const BANNER_DRAW := Color(0.75, 0.85, 1.0, 1.0)
const BANNER_PLATE := Color(0.02, 0.03, 0.05, 0.72)


static func apply_outlined_label(label: Label, size: int, fg: Color = LABEL_FG, outline: int = 6) -> void:
	if label == null:
		return
	label.add_theme_font_size_override("font_size", size)
	label.add_theme_color_override("font_color", fg)
	label.add_theme_color_override("font_outline_color", OUTLINE)
	label.add_theme_constant_override("outline_size", outline)


static func banner_color(kind: StringName) -> Color:
	match kind:
		&"fight":
			return BANNER_FIGHT
		&"ko":
			return BANNER_KO
		&"win":
			return BANNER_WIN
		&"draw":
			return BANNER_DRAW
		_:
			return BANNER_ROUND


static func apply_banner(label: Label, kind: StringName = &"round") -> void:
	apply_outlined_label(label, BANNER_SIZE, banner_color(kind), BANNER_OUTLINE)


static func apply_health_bar(bar: ProgressBar, fill_color: Color) -> void:
	if bar == null:
		return
	var fill := StyleBoxFlat.new()
	fill.bg_color = fill_color
	fill.set_corner_radius_all(5)
	fill.content_margin_left = 2
	fill.content_margin_right = 2
	fill.content_margin_top = 2
	fill.content_margin_bottom = 2
	var bg := StyleBoxFlat.new()
	bg.bg_color = BAR_BG
	bg.set_corner_radius_all(5)
	bg.border_color = Color(1, 1, 1, 0.22)
	bg.set_border_width_all(2)
	bar.add_theme_stylebox_override("fill", fill)
	bar.add_theme_stylebox_override("background", bg)
	bar.custom_minimum_size.y = 28


static func apply_button(button: Button) -> void:
	if button == null:
		return
	button.add_theme_font_size_override("font_size", BUTTON_SIZE)
	button.add_theme_color_override("font_color", LABEL_FG)
	button.add_theme_color_override("font_outline_color", OUTLINE)
	button.add_theme_constant_override("outline_size", 4)
	var normal := StyleBoxFlat.new()
	normal.bg_color = Color(0.1, 0.12, 0.16, 0.88)
	normal.set_corner_radius_all(8)
	normal.set_content_margin_all(8)
	normal.border_color = Color(1, 1, 1, 0.28)
	normal.set_border_width_all(2)
	button.add_theme_stylebox_override("normal", normal)
	var hover := normal.duplicate() as StyleBoxFlat
	hover.bg_color = Color(0.16, 0.2, 0.26, 0.92)
	button.add_theme_stylebox_override("hover", hover)
	button.add_theme_stylebox_override("pressed", hover)
