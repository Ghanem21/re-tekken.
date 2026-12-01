## One-shot phone-readable hit spark burst (original stylized shards only).
##
## Large emissive shards so impact reads on a mid-range phone screen.
class_name HitSparkBurst
extends Node3D

const SHARD_COUNT := 10

var _shards: Array[MeshInstance3D] = []
var _velocities: Array[Vector3] = []
var _life: float = 0.0
var _max_life: float = 0.28
var _active: bool = false


func _ready() -> void:
	visible = false
	set_process(false)
	_build_shards()


func _build_shards() -> void:
	for i in SHARD_COUNT:
		var mesh := MeshInstance3D.new()
		var box := BoxMesh.new()
		box.size = Vector3(0.08, 0.08, 0.22)
		mesh.mesh = box
		var mat := StandardMaterial3D.new()
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.albedo_color = Color(1, 1, 1, 1)
		mat.emission_enabled = true
		mat.emission = Color(1, 0.85, 0.35)
		mat.emission_energy_multiplier = 2.4
		mesh.material_override = mat
		add_child(mesh)
		_shards.append(mesh)
		_velocities.append(Vector3.ZERO)


func is_busy() -> bool:
	return _active


func play(at: Vector3, blocked: bool, strength: float = 1.0) -> void:
	global_position = at
	_max_life = 0.22 if blocked else lerpf(0.26, 0.38, clampf(strength, 0.0, 1.0))
	_life = _max_life
	_active = true
	visible = true
	set_process(true)
	var base := Color(0.55, 0.85, 1.0) if blocked else Color(1.0, 0.72, 0.22)
	var emit := Color(0.45, 0.75, 1.0) if blocked else Color(1.0, 0.55, 0.12)
	var speed := 4.2 if blocked else lerpf(5.5, 9.0, clampf(strength, 0.0, 1.0))
	for i in _shards.size():
		var mesh: MeshInstance3D = _shards[i]
		var mat := mesh.material_override as StandardMaterial3D
		if mat != null:
			mat.albedo_color = Color(base.r, base.g, base.b, 1.0)
			mat.emission = emit
			mat.emission_energy_multiplier = 1.8 if blocked else lerpf(2.2, 3.4, strength)
		var dir := Vector3(
			randf_range(-1.0, 1.0),
			randf_range(0.15, 1.0),
			randf_range(-0.55, 0.55)
		).normalized()
		_velocities[i] = dir * speed * randf_range(0.75, 1.25)
		mesh.position = dir * 0.05
		var s := lerpf(0.7, 1.35, strength) * randf_range(0.85, 1.2)
		if blocked:
			s *= 0.75
		mesh.scale = Vector3(s, s, s * 1.4)
		# Orient shard along burst direction without look_at edge cases.
		if absf(dir.dot(Vector3.UP)) < 0.95:
			mesh.basis = Basis.looking_at(dir.normalized(), Vector3.UP)


func _process(delta: float) -> void:
	if not _active:
		return
	_life -= delta
	var t := 1.0 - clampf(_life / _max_life, 0.0, 1.0)
	for i in _shards.size():
		var mesh: MeshInstance3D = _shards[i]
		mesh.position += _velocities[i] * delta
		_velocities[i] *= 0.92
		var mat := mesh.material_override as StandardMaterial3D
		if mat != null:
			var c := mat.albedo_color
			c.a = 1.0 - t
			mat.albedo_color = c
		mesh.scale *= 0.97
	if _life <= 0.0:
		_active = false
		visible = false
		set_process(false)
