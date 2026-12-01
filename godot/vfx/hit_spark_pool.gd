## Pooled hit spark bursts for combat juice (presentation only).
class_name HitSparkPool
extends Node3D

@export var pool_size: int = 8

var _bursts: Array[HitSparkBurst] = []


func _ready() -> void:
	for i in pool_size:
		var burst := HitSparkBurst.new()
		burst.name = "HitSpark_%d" % i
		add_child(burst)
		_bursts.append(burst)


func spawn(at: Vector3, blocked: bool, strength: float = 1.0) -> void:
	var pick: HitSparkBurst = null
	for burst in _bursts:
		if not burst.is_busy():
			pick = burst
			break
	if pick == null and not _bursts.is_empty():
		pick = _bursts[0]
	if pick != null:
		pick.play(at, blocked, strength)
