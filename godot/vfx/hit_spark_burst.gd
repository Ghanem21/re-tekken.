## One-shot phone-readable hit spark burst (original stylized shards only).
##
## Oversized unshaded emissive shards + bright core flash so impacts still read
## on mid-range phone screens against busy Circuit stages.
class_name HitSparkBurst
extends Node3D

const SHARD_COUNT := 12
## Floor for hit emission so sparks punch through stage lighting.
const MIN_HIT_EMISSION := 4.2
const MIN_BLOCK_EMISSION := 3.2

var _shards: Array[MeshInstance3D] = []
var _velocities: Array[Vector3] = []
var _core: MeshInstance3D
var _life: float = 0.0
var _max_life: float = 0.28
var _active: bool = false
var _blocked: bool = false
var _strength: float = 1.0
var _shard_energy0: float = MIN_HIT_EMISSION
var _core_energy0: float = MIN_HIT_EMISSION


func _ready() -> void:
	visible = false
	set_process(false)
	_build_shards()
	_build_core()


func _build_shards() -> void:
	for i in SHARD_COUNT:
		var mesh := MeshInstance3D.new()
		var box := BoxMesh.new()
		# Larger than graybox limbs so shards read at fight-cam distance.
		box.size = Vector3(0.12, 0.12, 0.38)
		mesh.mesh = box
		mesh.material_override = _make_spark_mat(Color(1, 0.9, 0.4), Color(1, 0.75, 0.2), MIN_HIT_EMISSION)
		mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mesh)
		_shards.append(mesh)
		_velocities.append(Vector3.ZERO)


func _build_core() -> void:
	_core = MeshInstance3D.new()
	_core.name = "ImpactCore"
	var sphere := SphereMesh.new()
	sphere.radius = 0.22
	sphere.height = 0.44
	_core.mesh = sphere
	_core.material_override = _make_spark_mat(Color(1, 1, 0.95), Color(1, 0.95, 0.7), MIN_HIT_EMISSION + 1.5)
	_core.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_core)


static func _make_spark_mat(albedo: Color, emission: Color, energy: float) -> StandardMaterial3D:
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.albedo_color = albedo
	mat.emission_enabled = true
	mat.emission = emission
	mat.emission_energy_multiplier = energy
	mat.disable_receive_shadows = true
	# Keep sparks from washing out under Mobile renderer fog / depth cues.
	mat.proximity_fade_enabled = false
	mat.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_DISABLED
	return mat


func is_busy() -> bool:
	return _active


func play(at: Vector3, blocked: bool, strength: float = 1.0) -> void:
	global_position = at
	_blocked = blocked
	_strength = clampf(strength, 0.0, 1.35)
	_max_life = 0.24 if blocked else lerpf(0.28, 0.42, _strength)
	_life = _max_life
	_active = true
	visible = true
	set_process(true)

	# High-chroma Circuit impact palette — hit = hot amber, block = ice cyan.
	var base := Color(0.45, 0.9, 1.0) if blocked else Color(1.0, 0.82, 0.18)
	var emit := Color(0.35, 0.85, 1.0) if blocked else Color(1.0, 0.48, 0.05)
	var core_albedo := Color(0.85, 0.95, 1.0) if blocked else Color(1.0, 0.98, 0.9)
	var core_emit := Color(0.55, 0.9, 1.0) if blocked else Color(1.0, 0.9, 0.55)
	_shard_energy0 = MIN_BLOCK_EMISSION if blocked else lerpf(MIN_HIT_EMISSION, MIN_HIT_EMISSION + 2.2, _strength)
	_core_energy0 = _shard_energy0 + 1.8
	var speed := 4.8 if blocked else lerpf(6.2, 11.0, _strength)

	if _core != null:
		var core_mat := _core.material_override as StandardMaterial3D
		if core_mat != null:
			core_mat.albedo_color = Color(core_albedo.r, core_albedo.g, core_albedo.b, 1.0)
			core_mat.emission = core_emit
			core_mat.emission_energy_multiplier = _core_energy0
		_core.scale = Vector3.ONE * (0.85 if blocked else lerpf(1.0, 1.55, _strength))
		_core.visible = true

	for i in _shards.size():
		var mesh: MeshInstance3D = _shards[i]
		var mat := mesh.material_override as StandardMaterial3D
		if mat != null:
			mat.albedo_color = Color(base.r, base.g, base.b, 1.0)
			mat.emission = emit
			mat.emission_energy_multiplier = _shard_energy0
		var dir := Vector3(
			randf_range(-1.0, 1.0),
			randf_range(0.2, 1.0),
			randf_range(-0.65, 0.65)
		).normalized()
		_velocities[i] = dir * speed * randf_range(0.8, 1.3)
		mesh.position = dir * 0.08
		var s := lerpf(0.95, 1.7, _strength) * randf_range(0.9, 1.25)
		if blocked:
			s *= 0.8
		mesh.scale = Vector3(s, s, s * 1.55)
		if absf(dir.dot(Vector3.UP)) < 0.95:
			mesh.basis = Basis.looking_at(dir.normalized(), Vector3.UP)


func _process(delta: float) -> void:
	if not _active:
		return
	_life -= delta
	var t := 1.0 - clampf(_life / _max_life, 0.0, 1.0)
	# Hold opacity/emission longer in the first half so phones register the pop.
	var fade := 0.0 if t < 0.35 else ((t - 0.35) / 0.65)
	var energy_mul := lerpf(1.0, 0.45, fade)

	if _core != null:
		var core_mat := _core.material_override as StandardMaterial3D
		if core_mat != null:
			var cc := core_mat.albedo_color
			cc.a = 1.0 - fade
			core_mat.albedo_color = cc
			core_mat.emission_energy_multiplier = _core_energy0 * energy_mul
		_core.scale *= 1.04 if t < 0.2 else 0.94

	for i in _shards.size():
		var mesh: MeshInstance3D = _shards[i]
		mesh.position += _velocities[i] * delta
		_velocities[i] *= 0.9
		var mat := mesh.material_override as StandardMaterial3D
		if mat != null:
			var c := mat.albedo_color
			c.a = 1.0 - fade
			mat.albedo_color = c
			mat.emission_energy_multiplier = _shard_energy0 * energy_mul
		mesh.scale *= 0.965
	if _life <= 0.0:
		_active = false
		visible = false
		set_process(false)
