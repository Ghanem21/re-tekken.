## StageVisual — applies StageDef materials, backdrop props, and light triad.
##
## Keeps combat collision bounds intact; only presentation/lighting swap.
## Phone atmosphere: clear sky fill + ambient + energy floors (no clutter props).
class_name StageVisual
extends RefCounted

const DECOR_NAME := "Decor"
const BACKDROP_NAME := "BackdropPlane"
const ATMOSPHERE_NAME := "Atmosphere"
## Fight-rig floors so faces/hands stay lit on mid-tier phone LCD/OLED.
## Higher key vs fill ratio = readable volume without glow spam (Mobile-safe).
const MIN_KEY_ENERGY := 1.40
const MIN_FILL_ENERGY := 0.42
const MIN_RIM_ENERGY := 0.70
const MIN_AMBIENT_ENERGY := 0.28
const MIN_KEY_FILL_RATIO := 2.4
const MAX_TONEMAP_EXPOSURE := 1.08


static func apply(stage_root: Node3D, def: StageDef) -> void:
	if stage_root == null or def == null:
		return
	_apply_bounds_materials(stage_root, def)
	_apply_lights(stage_root, def)
	_apply_atmosphere(stage_root, def)
	_rebuild_decor(stage_root, def)


static func _apply_bounds_materials(stage_root: Node3D, def: StageDef) -> void:
	# Slightly lifted floor / darker walls so the arena plate reads under glare.
	_tint_mesh(stage_root.get_node_or_null("Floor/MeshInstance3D"), def.floor_color.lightened(0.04), 0.86)
	_tint_mesh(stage_root.get_node_or_null("WallL/MeshInstance3D"), def.wall_color.darkened(0.04), 0.92)
	_tint_mesh(stage_root.get_node_or_null("WallR/MeshInstance3D"), def.wall_color.darkened(0.04), 0.92)


static func _tint_mesh(mi: MeshInstance3D, albedo: Color, roughness: float) -> void:
	if mi == null:
		return
	var mat := StandardMaterial3D.new()
	mat.albedo_color = albedo
	mat.roughness = roughness
	mi.material_override = mat


static func _apply_lights(stage_root: Node3D, def: StageDef) -> void:
	var key_e := maxf(def.key_energy, MIN_KEY_ENERGY)
	var fill_e := maxf(def.fill_energy, MIN_FILL_ENERGY)
	# Enforce key/fill contrast so fighters sculpt on phone fight-cam.
	if fill_e > 0.001 and key_e / fill_e < MIN_KEY_FILL_RATIO:
		key_e = maxf(key_e, fill_e * MIN_KEY_FILL_RATIO)
	_tune_light(
		stage_root.get_node_or_null("Sun") as DirectionalLight3D,
		def.key_color,
		key_e
	)
	_tune_light(
		stage_root.get_node_or_null("Fill") as DirectionalLight3D,
		def.fill_color,
		fill_e
	)
	_tune_light(
		stage_root.get_node_or_null("Rim") as DirectionalLight3D,
		def.rim_color,
		maxf(def.rim_energy, MIN_RIM_ENERGY)
	)


static func _tune_light(light: DirectionalLight3D, color: Color, energy: float) -> void:
	if light == null:
		return
	light.light_color = color
	light.light_energy = energy
	# Soft shadows stay off on fill/rim in the scene; keep energy readable.


static func _apply_atmosphere(stage_root: Node3D, def: StageDef) -> void:
	## Clear sky_color + soft ambient so arenas differ at a glance without fog clutter.
	var node := stage_root.get_node_or_null(ATMOSPHERE_NAME) as WorldEnvironment
	if node == null:
		node = WorldEnvironment.new()
		node.name = ATMOSPHERE_NAME
		stage_root.add_child(node)
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = def.sky_color
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = def.fill_color.lerp(def.sky_color, 0.4)
	# Keep ambient under the key so volume contrast survives OLED glare.
	env.ambient_light_energy = maxf(def.fill_energy * 0.5, MIN_AMBIENT_ENERGY)
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_exposure = minf(1.05, MAX_TONEMAP_EXPOSURE)
	# No fog/glow — keeps Mobile perf and avoids muddy clutter.
	env.fog_enabled = false
	env.glow_enabled = false
	node.environment = env


static func _rebuild_decor(stage_root: Node3D, def: StageDef) -> void:
	var old := stage_root.get_node_or_null(DECOR_NAME)
	if old != null:
		old.queue_free()
	var decor := Node3D.new()
	decor.name = DECOR_NAME
	stage_root.add_child(decor)
	match def.backdrop_kind:
		"quarry":
			_build_quarry(decor, def)
		"rail":
			_build_rail(decor, def)
		_:
			_build_pier(decor, def)


static func _mesh(name: String, mesh: Mesh, mat: Material, xform: Transform3D) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = name
	mi.mesh = mesh
	mi.material_override = mat
	mi.transform = xform
	return mi


static func _box(size: Vector3) -> BoxMesh:
	var m := BoxMesh.new()
	m.size = size
	return m


static func _mat(albedo: Color, roughness: float, metallic: float = 0.0, emissive: float = 0.0) -> StandardMaterial3D:
	var mat := StandardMaterial3D.new()
	mat.albedo_color = albedo
	mat.roughness = roughness
	mat.metallic = metallic
	if emissive > 0.001:
		mat.emission_enabled = true
		mat.emission = albedo
		mat.emission_energy_multiplier = emissive
	return mat


static func _build_pier(decor: Node3D, def: StageDef) -> void:
	# Cool harbor backdrop + sponsor banner strips — day Circuit broadcast look.
	var water := _box(Vector3(40, 0.2, 18))
	decor.add_child(_mesh(
		BACKDROP_NAME,
		water,
		_mat(def.trim_color.darkened(0.15), 0.25, 0.05, 0.0),
		Transform3D(Basis(), Vector3(0, -0.6, -10))
	))
	# Far pier deck.
	decor.add_child(_mesh(
		"PierDeck",
		_box(Vector3(28, 0.35, 4)),
		_mat(def.floor_color.lightened(0.12), 0.8),
		Transform3D(Basis(), Vector3(0, 0.1, -8.5))
	))
	# Amber sponsor banners (kid-readable tall blocks).
	for x in [-8.0, -3.0, 3.0, 8.0]:
		decor.add_child(_mesh(
			"Banner_%d" % int(x),
			_box(Vector3(1.2, 3.2, 0.18)),
			_mat(def.accent_color, 0.4, 0.1, 0.28),
			Transform3D(Basis(), Vector3(x, 2.0, -7.2))
		))
	# Teal edge rails along floor front.
	decor.add_child(_mesh(
		"RailF",
		_box(Vector3(22, 0.18, 0.25)),
		_mat(def.trim_color, 0.35, 0.2, 0.18),
		Transform3D(Basis(), Vector3(0, 0.15, 5.6))
	))


static func _build_quarry(decor: Node3D, def: StageDef) -> void:
	# Warm quarry bowl rim + lamp posts — distinct from pier silhouette.
	# Raised bowl shelves behind the fight plane.
	decor.add_child(_mesh(
		"BowlBack",
		_box(Vector3(30, 2.4, 6)),
		_mat(def.wall_color.darkened(0.08), 0.92),
		Transform3D(Basis(), Vector3(0, 0.9, -9))
	))
	decor.add_child(_mesh(
		"BowlShelf",
		_box(Vector3(26, 0.5, 3.5)),
		_mat(def.floor_color.lightened(0.08), 0.85),
		Transform3D(Basis(), Vector3(0, 0.35, -7.2))
	))
	# Ochre crater lips left/right outside walls (readable bulk).
	decor.add_child(_mesh(
		"LipL",
		_box(Vector3(3.5, 2.8, 10)),
		_mat(def.accent_color.darkened(0.25), 0.9),
		Transform3D(Basis(), Vector3(-14.5, 1.2, -1))
	))
	decor.add_child(_mesh(
		"LipR",
		_box(Vector3(3.5, 2.8, 10)),
		_mat(def.accent_color.darkened(0.25), 0.9),
		Transform3D(Basis(), Vector3(14.5, 1.2, -1))
	))
	# Forge-ember lamp posts (emissive punch).
	for x in [-6.0, 0.0, 6.0]:
		decor.add_child(_mesh(
			"LampPole_%d" % int(x),
			_box(Vector3(0.25, 3.6, 0.25)),
			_mat(def.trim_color, 0.55, 0.35),
			Transform3D(Basis(), Vector3(x, 1.8, -6.5))
		))
		var lamp := SphereMesh.new()
		lamp.radius = 0.35
		lamp.height = 0.7
		decor.add_child(_mesh(
			"LampGlow_%d" % int(x),
			lamp,
			_mat(def.accent_color.lightened(0.15), 0.3, 0.1, 1.15),
			Transform3D(Basis(), Vector3(x, 3.7, -6.5))
		))


static func _build_rail(decor: Node3D, def: StageDef) -> void:
	# Night alpine rail cut — tall rock ribs + cyan rails + magenta signs.
	# Back cliff face (cool indigo mass, distinct from pier water / quarry bowl).
	decor.add_child(_mesh(
		BACKDROP_NAME,
		_box(Vector3(36, 8, 4)),
		_mat(def.wall_color.darkened(0.05), 0.95),
		Transform3D(Basis(), Vector3(0, 3.2, -10.5))
	))
	# Arch ribs along the cut (phone-readable tall silhouette).
	for x in [-9.0, -4.5, 0.0, 4.5, 9.0]:
		decor.add_child(_mesh(
			"Rib_%d" % int(x),
			_box(Vector3(0.55, 5.5, 1.2)),
			_mat(def.floor_color.lightened(0.08), 0.88),
			Transform3D(Basis(), Vector3(x, 2.5, -8.2))
		))
	# Cyan guide rails (emissive punch vs warm quarry lamps).
	decor.add_child(_mesh(
		"RailL",
		_box(Vector3(22, 0.12, 0.22)),
		_mat(def.trim_color, 0.25, 0.35, 0.95),
		Transform3D(Basis(), Vector3(0, 0.12, 4.8))
	))
	decor.add_child(_mesh(
		"RailR",
		_box(Vector3(22, 0.12, 0.22)),
		_mat(def.trim_color, 0.25, 0.35, 0.95),
		Transform3D(Basis(), Vector3(0, 0.12, -4.2))
	))
	# Magenta Circuit sign boards (tall kid-readable blocks).
	for x in [-7.0, 7.0]:
		decor.add_child(_mesh(
			"Sign_%d" % int(x),
			_box(Vector3(1.6, 2.4, 0.2)),
			_mat(def.accent_color, 0.35, 0.05, 0.8),
			Transform3D(Basis(), Vector3(x, 2.4, -6.8))
		))
