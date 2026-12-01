## CharacterPortraitStub — kid-readable select/portrait presence without muddy gray.
##
## Draws silhouette + color blocks from CharacterDef. Uses material contrast fields
## for sheen/emissive cues. Light idle + focus motion keeps the grid readable.
class_name CharacterPortraitStub
extends Control

@export var character_def: CharacterDef
@export var show_name: bool = true
@export var show_codename: bool = false
@export var compact: bool = false
@export var selected: bool = false
@export var focused: bool = false
@export var player_tag: String = ""

var _pulse: float = 0.0
var _focus_pulse: float = 0.0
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


func set_focused(is_focused: bool) -> void:
	focused = is_focused
	queue_redraw()


func _process(delta: float) -> void:
	var speed := _idle_speed()
	# Focused cells breathe a bit faster so kids can track the active cursor.
	if focused or selected:
		speed *= 1.25
	_idle_phase += delta * speed
	var select_target := 1.0 if selected else 0.0
	var focus_target := 1.0 if (focused or selected) else 0.0
	_pulse = move_toward(_pulse, select_target, delta * 6.0)
	_focus_pulse = move_toward(_focus_pulse, focus_target, delta * 8.0)
	# Subtle breathing idle even when not selected — select-screen presence.
	if character_def != null or _pulse > 0.01 or _focus_pulse > 0.01:
		queue_redraw()


func _idle_speed() -> float:
	if character_def == null:
		return 2.0
	match character_def.silhouette_kind:
		"small_limbs", "athletic_palm":
			return 3.4
		"beast", "dive_coil":
			return 2.0
		"plated_wide", "wide_bulk", "tall_slab", "heavy_apron", "broad_elder":
			return 1.6
		"ghost_offset":
			return 2.8
		_:
			return 2.4


func _draw() -> void:
	var rect := Rect2(Vector2.ZERO, size)
	if rect.size.x < 2.0 or rect.size.y < 2.0:
		return

	if character_def == null:
		_draw_empty(rect)
		return

	var base := character_def.base_color
	var accent := character_def.accent_color
	var punch := character_def.punch_color
	var kind := character_def.silhouette_kind
	var label := character_def.public_name
	var code := character_def.codename
	var roughness := character_def.accent_roughness
	var metallic := character_def.accent_metallic
	var emissive := character_def.punch_emissive

	# Studio panel: dark base wash + soft top light for phone readability.
	var bg := base.darkened(0.42)
	bg.a = 1.0
	draw_rect(rect, bg)
	_draw_studio_wash(rect, base, punch)

	# Floor band — grounds the figure like a select poster crop.
	var band_h := rect.size.y * (0.22 if compact else 0.26)
	var band := Rect2(0, rect.size.y - band_h, rect.size.x, band_h)
	draw_rect(band, base.lightened(0.06))
	draw_rect(Rect2(0, band.position.y, rect.size.x, 2.0), accent.darkened(0.15))

	# Soft rim / select + focus chrome — thicker when locked or hovered.
	var rim := accent if selected else punch.darkened(0.15)
	rim = rim.lerp(Color.WHITE, 0.14 * _pulse + 0.22 * _focus_pulse)
	var rim_w := (2.5 if compact else 3.5) + 2.8 * _pulse + 2.0 * _focus_pulse
	draw_rect(rect, rim, false, rim_w)
	if _focus_pulse > 0.04:
		_draw_focus_halo(rect, accent)

	var breath := _idle_offset(kind)
	var sway := _idle_sway(kind)
	_draw_ground_shadow(rect, breath, sway)
	_draw_silhouette(rect, kind, base, accent, punch, breath, sway)
	_draw_material_sheen(rect, accent, roughness, metallic, breath, sway)
	if emissive > 0.001 or _focus_pulse > 0.2:
		_draw_emissive_glow(rect, punch, maxf(emissive, 0.08 * _focus_pulse), breath, sway)

	# Name / codename plate with scrim so text survives busy silhouettes.
	if show_name and label != "":
		_draw_name_plate(rect, label, code)
	elif show_codename and code != "":
		_draw_codename_chip(rect, code)

	if player_tag != "":
		_draw_player_tag(rect, accent)


func _draw_empty(rect: Rect2) -> void:
	draw_rect(rect, Color(0.12, 0.14, 0.18, 1))
	var inset := rect.grow(-8.0)
	draw_rect(inset, Color(0.22, 0.26, 0.32, 1), false, 2.0)
	var font := ThemeDB.fallback_font
	var font_size := clampi(int(rect.size.y * 0.12), 12, 20)
	var hint := "Tap a fighter"
	var tw := font.get_string_size(hint, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x
	draw_string(
		font,
		Vector2((rect.size.x - tw) * 0.5, rect.size.y * 0.52),
		hint,
		HORIZONTAL_ALIGNMENT_LEFT,
		-1,
		font_size,
		Color(0.75, 0.82, 0.88, 0.85)
	)
	if player_tag != "":
		_draw_player_tag(rect, Color(0.55, 0.7, 0.8))


func _draw_studio_wash(rect: Rect2, base: Color, punch: Color) -> void:
	# Cheap vertical “key light” without textures — top third lifts toward punch.
	var steps := 6
	for i in range(steps):
		var t := float(i) / float(steps)
		var c := base.darkened(0.35).lerp(punch.lightened(0.15), 0.22 * (1.0 - t))
		c.a = 0.22 * (1.0 - t)
		var y0 := rect.size.y * t / float(steps) * 2.2
		var h := rect.size.y / float(steps) * 1.15
		draw_rect(Rect2(0, y0, rect.size.x, h), c)


func _idle_offset(kind: String) -> float:
	# Base idle bob + stronger lift when focused/selected (still light, phone-safe).
	var amp := 2.2 + 2.0 * _pulse + 1.8 * _focus_pulse
	match kind:
		"small_limbs", "athletic_palm":
			return absf(sin(_idle_phase)) * (amp + 1.5)
		"beast", "dive_coil":
			return sin(_idle_phase) * amp * 0.7 + cos(_idle_phase * 0.5) * 1.2
		"ghost_offset":
			return sin(_idle_phase * 1.3) * (amp + 1.0)
		"carnival_mask":
			return sin(_idle_phase) * amp * 0.5
		"plated_wide", "wide_bulk", "tall_slab", "heavy_apron", "broad_elder":
			return sin(_idle_phase) * amp * 0.45
		_:
			return sin(_idle_phase) * amp


func _idle_sway(kind: String) -> float:
	# Horizontal micro-sway — focus amplifies so the active cell is obvious.
	var amp := 1.2 + 2.4 * _focus_pulse + 1.0 * _pulse
	match kind:
		"lean_forward", "narrow_lean", "slim_athletic":
			return sin(_idle_phase * 0.85) * (amp + 0.8)
		"beast", "dive_coil":
			return cos(_idle_phase * 0.7) * amp * 0.8
		"ghost_offset":
			return sin(_idle_phase * 1.1) * (amp + 1.2)
		"plated_wide", "wide_bulk", "tall_slab", "heavy_apron", "broad_elder", "broad_cloak":
			return sin(_idle_phase * 0.55) * amp * 0.35
		_:
			return sin(_idle_phase * 0.9) * amp


func _draw_focus_halo(rect: Rect2, accent: Color) -> void:
	## Inner accent ring — pairs with HudStyle cell focus border (no extra badges).
	var halo := accent.lightened(0.28)
	halo.a = 0.14 + 0.28 * _focus_pulse
	var base_w := HudStyle.SELECT_FOCUS_HALO
	draw_rect(rect.grow(-2.0), halo, false, base_w + 2.4 * _focus_pulse)
	# Quiet outer tick so focus survives busy silhouettes on phones.
	var outer := Color(1.0, 0.96, 0.78, 0.18 + 0.28 * _focus_pulse)
	draw_rect(rect.grow(1.0), outer, false, 1.5 + 1.2 * _focus_pulse)


func _draw_ground_shadow(rect: Rect2, breath: float, sway: float) -> void:
	var shadow := Color(0.0, 0.0, 0.0, 0.22 + 0.1 * _focus_pulse)
	var w := rect.size.x * (0.42 + 0.06 * _focus_pulse)
	var h := 8.0 + 2.0 * _focus_pulse
	var cx := rect.size.x * 0.5 + sway * 0.35
	var cy := rect.size.y * 0.72 + breath * 0.15
	draw_rect(Rect2(cx - w * 0.5, cy, w, h), shadow)


func _draw_material_sheen(
	rect: Rect2, accent: Color, roughness: float, metallic: float, breath: float, sway: float = 0.0
) -> void:
	# Glossy / metallic pieces get a bright diagonal streak — toyetic material cue.
	var gloss := clampf(1.0 - roughness, 0.0, 1.0)
	var strength := clampf(gloss * 0.45 + metallic * 0.55, 0.0, 1.0)
	if strength < 0.12 and _focus_pulse < 0.15:
		return
	strength = maxf(strength, 0.18 * _focus_pulse)
	var sheen := Color.WHITE
	sheen.a = 0.12 + 0.28 * strength + 0.08 * _pulse + 0.1 * _focus_pulse
	var x0 := rect.size.x * (0.15 + 0.02 * sin(_idle_phase)) + sway * 0.25
	var y0 := rect.size.y * 0.18 + breath * 0.25
	var w := rect.size.x * (0.12 + 0.1 * metallic + 0.04 * _focus_pulse)
	draw_rect(Rect2(x0, y0, w, rect.size.y * 0.42), sheen)
	# Thin accent specular edge.
	var edge := accent.lightened(0.35)
	edge.a = 0.2 + 0.25 * strength
	draw_rect(Rect2(rect.size.x * 0.72 + sway * 0.2, y0 + 8.0, 3.0 + 2.0 * metallic, rect.size.y * 0.28), edge)


func _draw_emissive_glow(
	rect: Rect2, punch: Color, emissive: float, breath: float, sway: float = 0.0
) -> void:
	var glow := punch.lightened(0.2)
	glow.a = clampf(0.12 + emissive * 0.45, 0.1, 0.55)
	var cx := rect.size.x * 0.5 + sway * 0.2
	var cy := rect.size.y * 0.28 + breath * 0.3
	var r := rect.size.x * (0.12 + 0.1 * emissive)
	draw_circle(Vector2(cx, cy), r * 1.6, glow)
	glow.a *= 1.3
	draw_circle(Vector2(cx, cy), r * 0.7, glow)


func _draw_name_plate(rect: Rect2, label: String, code: String) -> void:
	var font := ThemeDB.fallback_font
	# HudStyle floors — denser plate + larger type so kids can read names on phones.
	var font_size := clampi(
		int(rect.size.y * (0.13 if compact else 0.145)),
		HudStyle.SELECT_NAME_MIN,
		HudStyle.SELECT_NAME_MAX
	)
	var show_bio := show_codename and code != "" and not compact
	var bio_size := clampi(font_size - 2, HudStyle.SELECT_BIO_SIZE - 4, HudStyle.SELECT_BIO_SIZE)
	var plate_h := float(font_size) + (22.0 if show_bio else 16.0)
	var plate := Rect2(0, rect.size.y - plate_h, rect.size.x, plate_h)
	draw_rect(plate, HudStyle.SELECT_NAME_PLATE)
	# Quiet top edge — plate, not a card frame.
	draw_rect(
		Rect2(0, plate.position.y, rect.size.x, 2.0),
		HudStyle.SELECT_NAME_PLATE_EDGE
	)
	var name_y := rect.size.y - (10.0 if show_bio else 8.0)
	var tw := font.get_string_size(label, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x
	var name_x := clampf((rect.size.x - tw) * 0.5, 4.0, rect.size.x)
	var text_pos := Vector2(name_x, name_y)
	draw_string(font, text_pos + Vector2(1, 1), label, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, Color(0, 0, 0, 0.85))
	draw_string(font, text_pos, label, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, Color(1, 1, 1, 0.99))
	if show_bio:
		var bio_tw := font.get_string_size(code, HORIZONTAL_ALIGNMENT_LEFT, -1, bio_size).x
		var bio_x := clampf((rect.size.x - bio_tw) * 0.5, 4.0, rect.size.x)
		draw_string(
			font,
			Vector2(bio_x, rect.size.y - plate_h + bio_size + 3.0),
			code,
			HORIZONTAL_ALIGNMENT_LEFT,
			-1,
			bio_size,
			HudStyle.SELECT_BIO_FG
		)


func _draw_codename_chip(rect: Rect2, code: String) -> void:
	var font := ThemeDB.fallback_font
	var font_size := clampi(int(rect.size.y * 0.1), 11, 18)
	var pad := Vector2(10, 6)
	var tw := font.get_string_size(code, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x
	var chip := Rect2(8, rect.size.y - font_size - pad.y * 2 - 6, tw + pad.x * 2, font_size + pad.y * 2)
	draw_rect(chip, Color(0.05, 0.07, 0.1, 0.72))
	draw_rect(chip, Color(1, 1, 1, 0.2), false, 1.5)
	draw_string(
		font,
		chip.position + Vector2(pad.x, chip.size.y - pad.y),
		code,
		HORIZONTAL_ALIGNMENT_LEFT,
		-1,
		font_size,
		Color(0.95, 0.97, 1.0, 0.95)
	)


func _draw_player_tag(rect: Rect2, accent: Color) -> void:
	var tag_font := ThemeDB.fallback_font
	var tag_size := clampi(int(rect.size.y * (0.12 if compact else 0.15)), 11, 24)
	# Pill backdrop so tag survives punch colors.
	var tw := tag_font.get_string_size(player_tag, HORIZONTAL_ALIGNMENT_LEFT, -1, tag_size).x
	var pill := Rect2(6, 6, tw + 14, tag_size + 10)
	draw_rect(pill, Color(0.04, 0.05, 0.07, 0.7))
	draw_rect(pill, accent.lightened(0.15), false, 1.5)
	draw_string(
		tag_font,
		Vector2(13, tag_size + 8),
		player_tag,
		HORIZONTAL_ALIGNMENT_LEFT,
		-1,
		tag_size,
		accent.lightened(0.3)
	)


func _draw_silhouette(
	rect: Rect2, kind: String, base: Color, accent: Color, punch: Color, breath: float, sway: float = 0.0
) -> void:
	var cx := rect.size.x * 0.5 + sway
	var cy := rect.size.y * (0.44 if compact else 0.46) + breath
	var scale_up := 1.0 + 0.055 * _focus_pulse
	var body_w := rect.size.x * (0.26 if compact else 0.28) * scale_up
	var body_h := rect.size.y * (0.42 if compact else 0.46) * scale_up

	# Dark outline pass under the fill — phone-thumbnail silhouette edge.
	var outline := Color(0.02, 0.03, 0.04, 0.78)
	_draw_silhouette_kind(rect, kind, outline, outline, outline, breath, body_w * 1.12, body_h * 1.07, cx, cy)
	_draw_silhouette_kind(rect, kind, base, accent, punch, breath, body_w, body_h, cx, cy)


func _draw_silhouette_kind(
	_rect: Rect2,
	kind: String,
	base: Color,
	accent: Color,
	punch: Color,
	_breath: float,
	body_w: float,
	body_h: float,
	cx: float,
	cy: float
) -> void:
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
			# Ribbon tip — coral punch flag.
			draw_rect(Rect2(cx + body_w * 0.7, cy - body_h * 0.75, body_w * 0.45, body_h * 0.1), punch)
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
		"athletic_palm":
			_body_capsule(cx, cy, body_w, body_h, base)
			draw_rect(Rect2(cx - body_w * 1.0, cy - body_h * 0.15, body_w * 2.0, body_h * 0.2), accent)
			draw_circle(Vector2(cx + body_w * 1.05, cy + body_h * 0.05), body_w * 0.32, punch)
			draw_circle(Vector2(cx - body_w * 1.05, cy + body_h * 0.05), body_w * 0.32, punch)
		"medium_asym":
			_body_capsule(cx, cy, body_w, body_h, base)
			draw_rect(Rect2(cx - body_w * 0.2, cy - body_h * 0.25, body_w * 1.35, body_h * 0.55), accent)
			draw_circle(Vector2(cx + body_w * 0.95, cy - body_h * 0.05), body_w * 0.22, punch)
		"medium_stance":
			_body_capsule(cx - 4.0, cy, body_w * 0.95, body_h, base)
			_body_capsule(cx + 8.0, cy + 4.0, body_w * 0.7, body_h * 0.85, accent)
			draw_circle(Vector2(cx, cy - body_h * 0.65), body_w * 0.36, punch)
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
