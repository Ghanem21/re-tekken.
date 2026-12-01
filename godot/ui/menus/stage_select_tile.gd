## StageSelectTile — phone-readable venue picker chrome for Circuit arenas.
##
## Draws sky / floor / wall color blocks + a simple backdrop silhouette from
## StageDef. Large name plate + clear focus/selected chrome (no clutter).
## Original venue names only (Saltglass Pier, Quarry Lamp Bowl, Iris Rail Cut).
class_name StageSelectTile
extends Button

signal stage_pressed(stage: StageDef)

## Phone glance floors — taller tiles, larger names, denser quiet plate (HudStyle).
const TILE_MIN_HEIGHT := HudStyle.STAGE_TILE_MIN_HEIGHT
const NAME_SIZE_MIN := HudStyle.STAGE_TILE_NAME_MIN
const NAME_SIZE_MAX := HudStyle.STAGE_TILE_NAME_MAX
const TAG_SIZE_MIN := HudStyle.STAGE_TILE_TAG_MIN
const TAG_SIZE_MAX := HudStyle.STAGE_TILE_TAG_MAX
const CHIP_SIZE := HudStyle.STAGE_TILE_CHIP_SIZE
const PLATE_ALPHA := HudStyle.STAGE_TILE_PLATE.a

var stage_def: StageDef
var _selected: bool = false
var _focused: bool = false
var _phase: float = 0.0


func setup(stage: StageDef) -> void:
	stage_def = stage
	toggle_mode = true
	flat = true
	focus_mode = Control.FOCUS_ALL
	custom_minimum_size = Vector2(0, TILE_MIN_HEIGHT)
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
	focus_entered.connect(_on_focus_changed.bind(true))
	focus_exited.connect(_on_focus_changed.bind(false))
	mouse_entered.connect(_on_hover_changed.bind(true))
	mouse_exited.connect(_on_hover_changed.bind(false))
	_phase = randf() * TAU
	queue_redraw()


func set_venue_selected(is_selected: bool) -> void:
	_selected = is_selected
	button_pressed = is_selected
	queue_redraw()


func _on_focus_changed(is_focused: bool) -> void:
	_focused = is_focused or is_hovered()
	queue_redraw()


func _on_hover_changed(is_hovered_now: bool) -> void:
	_focused = is_hovered_now or has_focus()
	queue_redraw()


func _process(delta: float) -> void:
	var hot := _selected or _focused
	_phase += delta * (2.8 if hot else 1.35)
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

	var hot := _selected or _focused
	# Sky wash — brighten when focused/selected so the active venue pops.
	draw_rect(rect, sky.darkened(0.1 if not hot else 0.0))
	# Wall band mid.
	var wall_band := Rect2(0, rect.size.y * 0.28, rect.size.x, rect.size.y * 0.34)
	draw_rect(wall_band, wall)
	# Floor band.
	var floor_band := Rect2(0, rect.size.y * 0.62, rect.size.x, rect.size.y * 0.38)
	draw_rect(floor_band, floor_c)
	# Horizon trim line.
	draw_rect(Rect2(0, floor_band.position.y - 2.0, rect.size.x, 3.0), trim)

	_draw_backdrop_glyph(rect, kind, accent, trim, wall)

	# Focus / selected rim — thicker when locked, soft pulse when hovered.
	var pulse := 0.5 + 0.5 * sin(_phase)
	var rim := accent if _selected else (trim.lightened(0.25) if _focused else trim.darkened(0.1))
	rim = rim.lerp(Color.WHITE, 0.22 * pulse if hot else 0.0)
	var rim_w := 3.0 + (3.0 if _selected else 0.0) + (1.5 if _focused and not _selected else 0.0)
	draw_rect(rect, rim, false, rim_w)
	if _focused and not _selected:
		# Quiet inner focus halo — no badges.
		var halo := Color(1, 1, 1, 0.12 + 0.1 * pulse)
		draw_rect(rect.grow(-4.0), halo, false, 2.0)

	# Name plate scrim — tall enough for phone title floors.
	var font := ThemeDB.fallback_font
	var title_size := clampi(int(rect.size.y * 0.2), NAME_SIZE_MIN, NAME_SIZE_MAX)
	var tag_size := clampi(title_size - 6, TAG_SIZE_MIN, TAG_SIZE_MAX)
	var plate_h := float(title_size) + float(tag_size) + 18.0
	var plate := Rect2(0, rect.size.y - plate_h, rect.size.x, plate_h)
	draw_rect(plate, HudStyle.STAGE_TILE_PLATE)
	# Accent rail under the plate for glance separation.
	draw_rect(Rect2(0, plate.position.y, rect.size.x, 3.0), accent.darkened(0.05 if not hot else 0.0))
	draw_string(
		font,
		Vector2(12, rect.size.y - 12),
		title,
		HORIZONTAL_ALIGNMENT_LEFT,
		-1,
		title_size,
		Color(0.99, 0.98, 0.95, 1)
	)
	if tag != "":
		var short := tag
		if short.length() > 40:
			short = short.substr(0, 38) + "…"
		draw_string(
			font,
			Vector2(12, rect.size.y - plate_h + float(tag_size) + 4.0),
			short,
			HORIZONTAL_ALIGNMENT_LEFT,
			-1,
			tag_size,
			Color(0.84, 0.92, 0.96, 0.95)
		)

	if _selected:
		var chip := "SELECTED"
		var tw := font.get_string_size(chip, HORIZONTAL_ALIGNMENT_LEFT, -1, CHIP_SIZE).x
		var chip_rect := Rect2(rect.size.x - tw - 22, 10, tw + 16, CHIP_SIZE + 12)
		draw_rect(chip_rect, Color(0.04, 0.05, 0.07, 0.82))
		draw_rect(chip_rect, accent, false, 2.0)
		draw_string(
			font,
			chip_rect.position + Vector2(8, CHIP_SIZE + 7),
			chip,
			HORIZONTAL_ALIGNMENT_LEFT,
			-1,
			CHIP_SIZE,
			accent.lightened(0.25)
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
