## DamagePop — short floating damage / block numeral for phone readability.
class_name DamagePop
extends Label

const LIFE := 0.85

var _age: float = 0.0
var _rise: float = 48.0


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
	if blocked:
		HudStyle.apply_outlined_label(
			self, HudStyle.BLOCK_LABEL_SIZE, HudStyle.BLOCK_FG, HudStyle.BLOCK_LABEL_OUTLINE
		)
	else:
		HudStyle.apply_outlined_label(self, 34, Color(1.0, 0.92, 0.35), 6)
	custom_minimum_size = Vector2(120, 40)
	size = custom_minimum_size
	pivot_offset = size * 0.5


func _process(delta: float) -> void:
	_age += delta
	var t := clampf(_age / LIFE, 0.0, 1.0)
	position.y -= _rise * delta
	modulate.a = 1.0 - t
	scale = Vector2.ONE * (1.0 + 0.15 * (1.0 - t))
	if _age >= LIFE:
		queue_free()
