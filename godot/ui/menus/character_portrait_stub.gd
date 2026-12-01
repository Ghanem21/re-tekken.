## CharacterPortraitStub — kid-readable select/portrait presence without muddy gray.
##
## Draws silhouette + color blocks from CharacterDef. Idle micro-motion via pulse.
class_name CharacterPortraitStub
extends Control

@export var character_def: CharacterDef
@export var show_name: bool = true
@export var selected: bool = false
@export var player_tag: String = ""

var _pulse: float = 0.0
var _idle_phase: float = 0.0


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_idle_phase = randf() * TAU


func set_character(def: CharacterDef) -> void:
	character_def = def
	queue_redraw()


func set_selected(is_selected: bool) -> void:
	selected = is_selected
	queue_redraw()


func _process(delta: float) -> void:
	_idle_phase += delta * 2.4
	var target := 1.0 if selected else 0.0
	_pulse = move_toward(_pulse, target, delta * 6.0)
	# Subtle breathing idle even when not selected — select-screen presence.
	if character_def != null:
		queue_redraw()


func _draw() -> void:
	var rect := Rect2(Vector2.ZERO, size)
	if rect.size.x < 2.0 or rect.size.y < 2.0:
		return

	var base := Color(0.18, 0.2, 0.24)
	var accent := Color(0.55, 0.55, 0.58)
	var punch := Color(0.85, 0.85, 0.88)
	var kind := "medium_square"
	var label := ""
	if character_def != null:
		base = character_def.base_color
		accent = character_def.accent_color
		punch = character_def.punch_color
		kind = character_def.silhouette_kind
		label = character_def.public_name

	# Ground bounce + panel.
	var bg := base.darkened(0.35)
	bg.a = 1.0
	draw_rect(rect, bg)
	var band := Rect2(0, rect.size.y * 0.72, rect.size.x, rect.size.y * 0.28)
	draw_rect(band, base.lightened(0.08))

	# Soft rim / select chrome.
	var rim := accent if selected else punch.darkened(0.2)
	rim = rim.lerp(Color.WHITE, 0.15 * _pulse)
	draw_rect(rect, rim, false, 3.0 + 2.0 * _pulse)

	var breath := sin(_idle_phase) * (3.0 + 2.0 * _pulse)
	_draw_silhouette(rect, kind, base, accent, punch, breath)

	if show_name and label != "":
		var font := ThemeDB.fallback_font
		var font_size := clampi(int(rect.size.y * 0.14), 11, 22)
		var text_pos := Vector2(6.0, rect.size.y - 8.0)
		draw_string(font, text_pos + Vector2(1, 1), label, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, Color(0, 0, 0, 0.55))
		draw_string(font, text_pos, label, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, Color(1, 1, 1, 0.95))

	if player_tag != "":
		var tag_font := ThemeDB.fallback_font
		var tag_size := clampi(int(rect.size.y * 0.16), 12, 24)
		draw_string(tag_font, Vector2(8, tag_size + 4), player_tag, HORIZONTAL_ALIGNMENT_LEFT, -1, tag_size, accent.lightened(0.25))


func _draw_silhouette(rect: Rect2, kind: String, base: Color, accent: Color, punch: Color, breath: float) -> void:
	var cx := rect.size.x * 0.5
	var cy := rect.size.y * 0.48 + breath
	var body_w := rect.size.x * 0.28
	var body_h := rect.size.y * 0.46

	match kind:
		"beast":
			_poly([
				Vector2(cx - body_w * 0.9, cy + body_h * 0.55),
				Vector2(cx + body_w * 0.2, cy + body_h * 0.35),
				Vector2(cx + body_w * 1.1, cy - body_h * 0.1),
				Vector2(cx + body_w * 0.4, cy - body_h * 0.55),
				Vector2(cx - body_w * 0.5, cy - body_h * 0.2),
			], base)
			draw_circle(Vector2(cx + body_w * 0.85, cy - body_h * 0.05), body_w * 0.55, accent)
			draw_circle(Vector2(cx + body_w * 1.05, cy - body_h * 0.15), body_w * 0.12, punch)
		"ghost_offset":
			_body_capsule(cx - 6.0, cy, body_w, body_h, Color(base, 0.45))
			_body_capsule(cx + 4.0, cy, body_w, body_h, base)
			draw_rect(Rect2(cx + body_w * 0.55, cy - body_h * 0.2, body_w * 0.18, body_h * 0.45), accent)
		"carnival_mask":
			_body_capsule(cx, cy, body_w * 1.05, body_h, base)
			draw_rect(Rect2(cx - body_w * 1.1, cy - body_h * 0.15, body_w * 2.2, body_h * 0.35), accent)
			draw_rect(Rect2(cx - body_w * 0.75, cy - body_h * 0.85, body_w * 1.5, body_h * 0.55), punch)
		"dive_coil":
			_body_capsule(cx, cy + 8.0, body_w, body_h * 0.9, base)
			draw_circle(Vector2(cx + body_w * 0.7, cy + body_h * 0.25), body_w * 0.35, accent)
			draw_circle(Vector2(cx + body_w * 1.05, cy + body_h * 0.45), body_w * 0.28, punch)
		"tall_narrow", "tall_slim", "tall_executive":
			_body_capsule(cx, cy, body_w * 0.75, body_h * 1.15, base)
			draw_rect(Rect2(cx + body_w * 0.45, cy - body_h * 0.45, body_w * 0.18, body_h * 0.9), accent)
			draw_circle(Vector2(cx, cy - body_h * 0.72), body_w * 0.35, punch)
		"wide_bulk", "plated_wide", "tall_slab", "heavy_apron", "broad_elder", "broad_cloak":
			_body_capsule(cx, cy, body_w * 1.35, body_h, base)
			draw_rect(Rect2(cx - body_w * 1.2, cy - body_h * 0.15, body_w * 2.4, body_h * 0.28), accent)
			draw_circle(Vector2(cx, cy - body_h * 0.65), body_w * 0.4, punch)
		"small_limbs":
			_body_capsule(cx, cy + 6.0, body_w * 0.85, body_h * 0.8, base)
			draw_rect(Rect2(cx + body_w * 0.55, cy - body_h * 0.5, body_w * 0.12, body_h * 0.55), accent)
			draw_circle(Vector2(cx, cy - body_h * 0.55), body_w * 0.38, punch)
		"lean_forward", "narrow_lean", "slim_athletic":
			_body_capsule(cx + 4.0, cy, body_w * 0.85, body_h, base)
			draw_rect(Rect2(cx + body_w * 0.7, cy - body_h * 0.35, body_w * 0.16, body_h * 0.7), accent)
			draw_circle(Vector2(cx + 6.0, cy - body_h * 0.65), body_w * 0.32, punch)
		"medium_hook":
			_body_capsule(cx, cy, body_w, body_h, base)
			draw_rect(Rect2(cx + body_w * 0.7, cy - body_h * 0.05, body_w * 0.55, body_h * 0.18), accent)
			draw_rect(Rect2(cx + body_w * 1.15, cy + body_h * 0.05, body_w * 0.2, body_h * 0.35), punch)
		"compact_pads":
			_body_capsule(cx, cy, body_w, body_h * 0.9, base)
			draw_rect(Rect2(cx - body_w * 1.15, cy - body_h * 0.1, body_w * 0.55, body_h * 0.35), punch)
			draw_rect(Rect2(cx + body_w * 0.6, cy - body_h * 0.1, body_w * 0.55, body_h * 0.35), punch)
			draw_rect(Rect2(cx - body_w * 0.9, cy - body_h * 0.35, body_w * 1.8, body_h * 0.25), accent)
		"compact_guard":
			_body_capsule(cx, cy, body_w, body_h * 0.9, base)
			_poly([
				Vector2(cx, cy - body_h * 0.35),
				Vector2(cx + body_w * 0.55, cy),
				Vector2(cx, cy + body_h * 0.25),
				Vector2(cx - body_w * 0.55, cy),
			], accent)
		"angular":
			_body_capsule(cx, cy, body_w, body_h, base)
			draw_rect(Rect2(cx - body_w * 0.85, cy - body_h * 0.25, body_w * 1.7, body_h * 0.45), accent)
			draw_rect(Rect2(cx + body_w * 0.75, cy - body_h * 0.05, body_w * 0.18, body_h * 0.4), punch)
		_:
			_body_capsule(cx, cy, body_w, body_h, base)
			draw_rect(Rect2(cx - body_w * 1.05, cy - body_h * 0.2, body_w * 2.1, body_h * 0.22), accent)
			draw_circle(Vector2(cx, cy - body_h * 0.65), body_w * 0.38, punch)


func _body_capsule(cx: float, cy: float, body_w: float, body_h: float, color: Color) -> void:
	draw_circle(Vector2(cx, cy - body_h * 0.35), body_w * 0.55, color)
	draw_rect(Rect2(cx - body_w * 0.55, cy - body_h * 0.35, body_w * 1.1, body_h * 0.75), color)
	draw_circle(Vector2(cx, cy + body_h * 0.4), body_w * 0.55, color)


func _poly(points: PackedVector2Array, color: Color) -> void:
	if points.size() < 3:
		return
	draw_colored_polygon(points, color)
