## One-shot phone-readable hit spark burst (original stylized shards only).
##
## Shape-first kid readability: chunky unshaded shards + bright core, emission
## capped so impacts stay clear on phones without glow spam or clutter systems.
class_name HitSparkBurst
extends Node3D

const SHARD_COUNT := 11
## Floor for hit emission so sparks punch through stage lighting / OLED glare.
const MIN_HIT_EMISSION := 5.2
const MIN_BLOCK_EMISSION := 4.0
## Caps stop heavy hits from blooming into glow spam on Mobile OLED.
const MAX_HIT_EMISSION := 6.6
const MAX_BLOCK_EMISSION := 5.2
const CORE_RADIUS := 0.34
const SHARD_SIZE := Vector3(0.2, 0.2, 0.58)
## Hold the pop before fade so a glance catches the impact.
const HOLD_FRAC := 0.5


var _shards: Array[MeshInstance3D] = []
var _velocities: Array[Vector3] = []
var _core: MeshInstance3D
var _rim: MeshInstance3D
var _life: float = 0.0
var _max_life: float = 0.3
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
	_build_rim()


func _build_shards() -> void:
	for i in SHARD_COUNT:
		var mesh := MeshInstance3D.new()
		var box := BoxMesh.new()
		# Chunky than graybox limbs so shards read at fight-cam distance.
		box.size = SHARD_SIZE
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
	sphere.radius = CORE_RADIUS
	sphere.height = CORE_RADIUS * 2.0
	_core.mesh = sphere
	_core.material_override = _make_spark_mat(Color(1, 1, 0.95), Color(1, 0.95, 0.7), MIN_HIT_EMISSION + 0.8)
	_core.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_core)


func _build_rim() -> void:
	## Quiet dark hull under the core — silhouette edge without extra glow.
	_rim = MeshInstance3D.new()
	_rim.name = "ImpactRim"
	var sphere := SphereMesh.new()
	sphere.radius = CORE_RADIUS * 1.28
	sphere.height = CORE_RADIUS * 2.56
	_rim.mesh = sphere
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.albedo_color = Color(0.04, 0.03, 0.02, 0.82)
	mat.cull_mode = BaseMaterial3D.CULL_FRONT
	mat.disable_receive_shadows = true
	mat.no_depth_test = true
	mat.render_priority = 0
	_rim.material_override = mat
	_rim.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_rim)
	move_child(_rim, 0)


static func _make_spark_mat(albedo: Color, emission: Color, energy: float) -> StandardMaterial3D:
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.albedo_color = albedo
	mat.emission_enabled = true
	mat.emission = emission
	mat.emission_energy_multiplier = energy
	mat.disable_receive_shadows = true
	# Read over fighter meshes at fight-cam distance on Mobile renderer.
	mat.no_depth_test = true
	mat.render_priority = 1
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
	_max_life = 0.28 if blocked else lerpf(0.32, 0.48, _strength)
	_life = _max_life
	_active = true
	visible = true
	set_process(true)

	# High-chroma Circuit impact palette — hit = hot amber, block = ice cyan.
	# Favor saturated albedo over runaway emission (kid-readable, less glow spam).
	var base := Color(0.62, 0.94, 1.0) if blocked else Color(1.0, 0.9, 0.28)
	var emit := Color(0.45, 0.88, 1.0) if blocked else Color(1.0, 0.48, 0.06)
	var core_albedo := Color(0.92, 0.98, 1.0) if blocked else Color(1.0, 0.99, 0.94)
	var core_emit := Color(0.55, 0.9, 1.0) if blocked else Color(1.0, 0.9, 0.55)
	var energy_floor := MIN_BLOCK_EMISSION if blocked else MIN_HIT_EMISSION
	var energy_ceil := MAX_BLOCK_EMISSION if blocked else MAX_HIT_EMISSION
	_shard_energy0 = clampf(
		lerpf(energy_floor, energy_ceil, _strength if not blocked else 0.55),
		energy_floor,
		energy_ceil
	)
	_core_energy0 = minf(_shard_energy0 + 0.9, energy_ceil + 0.4)
	var speed := 4.6 if blocked else lerpf(5.8, 9.5, _strength)

	if _rim != null:
		var rim_mat := _rim.material_override as StandardMaterial3D
		if rim_mat != null:
			# Block = ice cyan shield rim; hit = dark silhouette edge (no glow spam).
			if blocked:
				rim_mat.albedo_color = Color(0.18, 0.55, 0.78, 0.92)
			else:
				rim_mat.albedo_color = Color(0.04, 0.03, 0.02, 0.88)
		_rim.scale = Vector3.ONE * (1.12 if blocked else lerpf(1.0, 1.35, _strength))
		_rim.visible = true

	if _core != null:
		var core_mat := _core.material_override as StandardMaterial3D
		if core_mat != null:
			core_mat.albedo_color = Color(core_albedo.r, core_albedo.g, core_albedo.b, 1.0)
			core_mat.emission = core_emit
			core_mat.emission_energy_multiplier = _core_energy0
		_core.scale = Vector3.ONE * (0.95 if blocked else lerpf(1.05, 1.4, _strength))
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
			randf_range(-0.55, 0.55)
		).normalized()
		_velocities[i] = dir * speed * randf_range(0.85, 1.2)
		mesh.position = dir * 0.12
		var s := lerpf(1.1, 1.55, _strength) * randf_range(0.92, 1.18)
		if blocked:
			s *= 0.85
		mesh.scale = Vector3(s, s, s * 1.55)
		if absf(dir.dot(Vector3.UP)) < 0.95:
			mesh.basis = Basis.looking_at(dir.normalized(), Vector3.UP)


func _process(delta: float) -> void:
	if not _active:
		return
	_life -= delta
	var t := 1.0 - clampf(_life / _max_life, 0.0, 1.0)
	# Hold opacity longer so phones register the pop; emission eases down sooner.
	var fade := 0.0 if t < HOLD_FRAC else ((t - HOLD_FRAC) / maxf(0.001, 1.0 - HOLD_FRAC))
	var energy_mul := lerpf(1.0, 0.28, fade)

	if _rim != null:
		var rim_mat := _rim.material_override as StandardMaterial3D
		if rim_mat != null:
			var rc := rim_mat.albedo_color
			rc.a = (1.0 - fade) * 0.88
			rim_mat.albedo_color = rc
		_rim.scale *= 1.03 if t < 0.2 else 0.94

	if _core != null:
		var core_mat := _core.material_override as StandardMaterial3D
		if core_mat != null:
			var cc := core_mat.albedo_color
			cc.a = 1.0 - fade
			core_mat.albedo_color = cc
			core_mat.emission_energy_multiplier = _core_energy0 * energy_mul
		_core.scale *= 1.03 if t < 0.2 else 0.94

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
