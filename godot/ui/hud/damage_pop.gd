## DamagePop — short floating damage / block numeral for phone readability.
class_name DamagePop
extends Label

const LIFE := 0.9

var _age: float = 0.0
var _rise: float = 56.0


static func spawn(parent: Control, at: Vector2, amount: float, blocked: bool) -> void:
	if parent == null:
		return
	var pop := DamagePop.new()
	parent.add_child(pop)
	pop._setup(at, amount, blocked)


func _setup(at: Vector2, amount: float, blocked: bool) -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	position = at
	z_index = 20
	text = "BLOCK" if blocked else str(int(round(amount)))
	horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	# Distinct HIT amber vs BLOCK ice via HudStyle floors — outline only, no glow.
	HudStyle.apply_damage_pop(self, blocked)
	size = custom_minimum_size
	pivot_offset = size * 0.5


func _process(delta: float) -> void:
	_age += delta
	var t := clampf(_age / LIFE, 0.0, 1.0)
	position.y -= _rise * delta
	# Fade only — keep solid color readable; no brighten/glow pulse.
	modulate.a = 1.0 - t
	scale = Vector2.ONE * (1.0 + 0.12 * (1.0 - t))
	if _age >= LIFE:
		queue_free()
