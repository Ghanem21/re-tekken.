## StageSelectTile — phone-readable venue picker chrome for Circuit arenas.
##
## Draws sky / floor / wall color blocks + a simple backdrop silhouette from
## StageDef. Original venue names only (Saltglass Pier, Quarry Lamp Bowl,
## Iris Rail Cut).
class_name StageSelectTile
extends Button

signal stage_pressed(stage: StageDef)

var stage_def: StageDef
var _selected: bool = false
var _phase: float = 0.0


func setup(stage: StageDef) -> void:
	stage_def = stage
	toggle_mode = true
	flat = true
	focus_mode = Control.FOCUS_ALL
	custom_minimum_size = Vector2(0, 108)
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	clip_contents = true
	tooltip_text = "%s — %s" % [stage.public_name, stage.tagline]
	text = ""  # Drawn manually for kid-readable blocks.
	# Clear default button chrome so venue color blocks read on phone.
	var empty := StyleBoxEmpty.new()
	# Godot 4.3: use Array, not parenthesized tuple (parse error on `for .. in (...)`).
	for key in ["normal", "hover", "pressed", "focus", "disabled"]:
		add_theme_stylebox_override(key, empty)
	pressed.connect(_on_pressed)
	_phase = randf() * TAU
	queue_redraw()


func set_venue_selected(is_selected: bool) -> void:
	_selected = is_selected
	button_pressed = is_selected
	queue_redraw()


func _process(delta: float) -> void:
	_phase += delta * (2.6 if _selected else 1.4)
	if stage_def != null:
		queue_redraw()


func _draw() -> void:
	var rect := Rect2(Vector2.ZERO, size)
	if rect.size.x < 4.0 or rect.size.y < 4.0:
		return

	var sky := Color(0.2, 0.28, 0.36)
	var floor_c := Color(0.25, 0.27, 0.3)
	var wall := Color(0.35, 0.32, 0.28)
	var accent := Color(0.95, 0.78, 0.28)
	var trim := Color(0.15, 0.55, 0.58)
	var kind := "pier"
	var title := "Arena"
	var tag := ""
	if stage_def != null:
		sky = stage_def.sky_color
		floor_c = stage_def.floor_color
		wall = stage_def.wall_color
		accent = stage_def.accent_color
		trim = stage_def.trim_color
		kind = stage_def.backdrop_kind
		title = stage_def.public_name
		tag = stage_def.tagline

	# Sky wash.
	draw_rect(rect, sky.darkened(0.08 if not _selected else 0.0))
	# Wall band mid.
	var wall_band := Rect2(0, rect.size.y * 0.28, rect.size.x, rect.size.y * 0.34)
	draw_rect(wall_band, wall)
	# Floor band.
	var floor_band := Rect2(0, rect.size.y * 0.62, rect.size.x, rect.size.y * 0.38)
	draw_rect(floor_band, floor_c)
	# Horizon trim line.
	draw_rect(Rect2(0, floor_band.position.y - 2.0, rect.size.x, 3.0), trim)

	_draw_backdrop_glyph(rect, kind, accent, trim, wall)

	# Selected chrome.
	var pulse := 0.5 + 0.5 * sin(_phase)
	var rim := accent if _selected else trim.darkened(0.1)
	rim = rim.lerp(Color.WHITE, 0.15 * pulse if _selected else 0.0)
	draw_rect(rect, rim, false, 3.0 + (2.0 if _selected else 0.0))

	# Name plate scrim.
	var font := ThemeDB.fallback_font
	var title_size := clampi(int(rect.size.y * 0.2), 13, 20)
	var plate_h := float(title_size) + 22.0
	var plate := Rect2(0, rect.size.y - plate_h, rect.size.x, plate_h)
	draw_rect(plate, Color(0.02, 0.03, 0.05, 0.72))
	draw_string(
		font,
		Vector2(10, rect.size.y - 10),
		title,
		HORIZONTAL_ALIGNMENT_LEFT,
		-1,
		title_size,
		Color(0.98, 0.97, 0.94, 1)
	)
	if tag != "":
		var short := tag
		if short.length() > 42:
			short = short.substr(0, 40) + "…"
		draw_string(
			font,
			Vector2(10, rect.size.y - plate_h + 14),
			short,
			HORIZONTAL_ALIGNMENT_LEFT,
			-1,
			clampi(title_size - 3, 10, 14),
			Color(0.82, 0.9, 0.94, 0.92)
		)

	if _selected:
		var chip := "SELECTED"
		var chip_size := 11
		var tw := font.get_string_size(chip, HORIZONTAL_ALIGNMENT_LEFT, -1, chip_size).x
		var chip_rect := Rect2(rect.size.x - tw - 18, 8, tw + 12, chip_size + 10)
		draw_rect(chip_rect, Color(0.04, 0.05, 0.07, 0.75))
		draw_rect(chip_rect, accent, false, 1.5)
		draw_string(
			font,
			chip_rect.position + Vector2(6, chip_size + 6),
			chip,
			HORIZONTAL_ALIGNMENT_LEFT,
			-1,
			chip_size,
			accent.lightened(0.2)
		)


func _draw_backdrop_glyph(
	rect: Rect2, kind: String, accent: Color, trim: Color, wall: Color
) -> void:
	var cx := rect.size.x * 0.5
	var mid_y := rect.size.y * 0.42
	match kind:
		"quarry":
			# Bowl silhouette + ember lamp posts.
			var bowl := PackedVector2Array([
				Vector2(cx - rect.size.x * 0.42, mid_y + 18),
				Vector2(cx - rect.size.x * 0.28, mid_y - 8),
				Vector2(cx + rect.size.x * 0.28, mid_y - 8),
				Vector2(cx + rect.size.x * 0.42, mid_y + 18),
			])
			draw_colored_polygon(bowl, wall.lightened(0.08))
			draw_rect(Rect2(cx - 28, mid_y - 28, 8, 36), trim)
			draw_rect(Rect2(cx + 20, mid_y - 32, 8, 40), trim)
			draw_circle(Vector2(cx - 24, mid_y - 32), 7, accent)
			draw_circle(Vector2(cx + 24, mid_y - 36), 7, accent)
		"rail":
			# Night cut + cyan rails + magenta sign.
			draw_rect(Rect2(cx - rect.size.x * 0.4, mid_y - 6, rect.size.x * 0.8, 6), trim)
			draw_rect(Rect2(cx - rect.size.x * 0.38, mid_y + 8, rect.size.x * 0.76, 5), trim.darkened(0.15))
			draw_rect(Rect2(cx + rect.size.x * 0.18, mid_y - 34, 36, 18), accent)
			draw_rect(Rect2(cx - rect.size.x * 0.42, mid_y - 40, 14, 55), wall.lightened(0.12))
			draw_rect(Rect2(cx + rect.size.x * 0.32, mid_y - 36, 14, 50), wall.lightened(0.12))
		_:
			# Pier: deck + posts + banner.
			draw_rect(Rect2(8, mid_y + 10, rect.size.x - 16, 10), trim)
			for i in range(4):
				var x := 18.0 + float(i) * ((rect.size.x - 36.0) / 3.0)
				draw_rect(Rect2(x, mid_y - 18, 7, 38), wall.lightened(0.1))
			draw_rect(Rect2(cx - 40, mid_y - 30, 80, 12), accent)


func _on_pressed() -> void:
	if stage_def != null:
		stage_pressed.emit(stage_def)
