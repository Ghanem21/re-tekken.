## Builds phone-readable color-block silhouette placeholders from CharacterDef.
##
## Not final art — but must pass the select-grid test: distinct outline + 2–3
## saturated blocks + material contrast (no muddy gray capsules).
class_name SilhouetteVisual
extends RefCounted

const BODY_NAME := "Body"
const ACCENT_NAME := "Accent"
const PUNCH_NAME := "Punch"
const PROP_NAME := "Prop"
const OUTLINE_NAME := "Outline"
## Phone fight-cam floors — keep bodies edged against busy Circuit stages.
const MIN_PUNCH_EMISSIVE := 0.14
## Inverted-hull scale floors — thicker than body, Mobile-safe (no glow).
const OUTLINE_GROW_X := 1.2
const OUTLINE_GROW_Y := 1.12
const OUTLINE_GROW_Z := 1.2
const OUTLINE_GROW := Vector3(OUTLINE_GROW_X, OUTLINE_GROW_Y, OUTLINE_GROW_Z)
const OUTLINE_COLOR := Color(0.01, 0.015, 0.025, 1.0)


static func clear(root: Node3D) -> void:
	if root == null:
		return
	for child in root.get_children():
		child.queue_free()


static func build(root: Node3D, def: CharacterDef) -> void:
	clear(root)
	if root == null or def == null:
		return

	var kind := def.silhouette_kind
	var h := maxf(def.body_height, 1.2)
	var r := maxf(def.body_radius, 0.22) * maxf(def.bulk, 0.75)
	var base_col := def.base_color
	var accent_col := _boost_accent_contrast(def.base_color, def.accent_color)
	var punch_col := _boost_punch_contrast(def.base_color, def.punch_color)
	# Floor punch glow for phone select/fight readability when unset.
	var punch_emit := maxf(def.punch_emissive, MIN_PUNCH_EMISSIVE)
	var base_mat := _make_mat(base_col, def.base_roughness, 0.0, 0.0)
	var accent_mat := _make_mat(accent_col, def.accent_roughness, def.accent_metallic, 0.0)
	var punch_mat := _make_mat(punch_col, 0.26, maxf(def.accent_metallic * 0.35, 0.12), punch_emit)

	match kind:
		"beast":
			_build_beast(root, h, r, base_mat, accent_mat, punch_mat)
		"tall_narrow", "tall_slim":
			_build_tall(root, h, r * 0.85, base_mat, accent_mat, punch_mat, kind == "tall_slim")
		"wide_bulk", "plated_wide", "tall_slab", "heavy_apron", "broad_elder":
			_build_bulk(root, h, r * 1.2, base_mat, accent_mat, punch_mat, kind)
		"small_limbs":
			_build_small(root, h * 0.85, r * 0.8, base_mat, accent_mat, punch_mat)
		"lean_forward", "narrow_lean", "slim_athletic":
			_build_lean(root, h, r * 0.9, base_mat, accent_mat, punch_mat)
		"ghost_offset":
			_build_ghost(root, h, r, base_mat, accent_mat, punch_mat)
		"carnival_mask":
			_build_carnival(root, h, r, base_mat, accent_mat, punch_mat)
		"dive_coil":
			_build_coil(root, h, r, base_mat, accent_mat, punch_mat)
		"tall_executive":
			_build_executive(root, h, r, base_mat, accent_mat, punch_mat)
		"medium_hook":
			_build_hook(root, h, r, base_mat, accent_mat, punch_mat)
		"compact_pads":
			_build_pads(root, h, r, base_mat, accent_mat, punch_mat)
		"compact_guard":
			_build_guard(root, h, r, base_mat, accent_mat, punch_mat)
		"broad_cloak":
			_build_cloak(root, h, r, base_mat, accent_mat, punch_mat)
		"angular":
			_build_angular(root, h, r, base_mat, accent_mat, punch_mat)
		"athletic_palm":
			_build_medium(root, h, r, base_mat, accent_mat, punch_mat, "medium_square")
			root.add_child(_mesh_instance(PROP_NAME, _box(Vector3(r * 0.7, r * 0.2, r * 0.7)), accent_mat, Transform3D(Basis(), Vector3(r * 1.15, h * 0.7, r * 0.4))))
		_:
			_build_medium(root, h, r, base_mat, accent_mat, punch_mat, kind)
	# One quiet body outline shell — no extra prop clutter.
	_attach_body_outline(root)


static func _make_mat(albedo: Color, roughness: float, metallic: float, emissive: float) -> StandardMaterial3D:
	var mat := StandardMaterial3D.new()
	mat.albedo_color = albedo
	mat.roughness = roughness
	mat.metallic = metallic
	if emissive > 0.001:
		mat.emission_enabled = true
		mat.emission = albedo
		mat.emission_energy_multiplier = emissive
	# Mobile-friendly clearcoat cue on glossier / metallic pieces.
	if roughness < 0.42 or metallic > 0.35:
		mat.clearcoat_enabled = true
		mat.clearcoat = 0.28 + 0.25 * clampf(metallic, 0.0, 1.0)
		mat.clearcoat_roughness = clampf(roughness, 0.05, 0.55)
	return mat


static func _attach_body_outline(root: Node3D) -> void:
	## Inverted-hull outline from the Body mesh — C01–C25 fight-cam edge on phones.
	## Unshaded dark shell only: CULL_FRONT, no emission/glow spam, Mobile-friendly.
	if root == null or root.get_node_or_null(OUTLINE_NAME) != null:
		return
	var body := root.get_node_or_null(BODY_NAME) as MeshInstance3D
	if body == null or body.mesh == null:
		return
	var outline := MeshInstance3D.new()
	outline.name = OUTLINE_NAME
	outline.mesh = body.mesh
	var t := body.transform
	outline.transform = Transform3D(t.basis.scaled(OUTLINE_GROW), t.origin)
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = OUTLINE_COLOR
	mat.cull_mode = BaseMaterial3D.CULL_FRONT
	mat.transparency = BaseMaterial3D.TRANSPARENCY_DISABLED
	mat.emission_enabled = false
	mat.render_priority = -2
	mat.disable_receive_shadows = true
	# Avoid fog wash / proximity fade eating the edge under Mobile renderer.
	mat.proximity_fade_enabled = false
	mat.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_DISABLED
	outline.material_override = mat
	outline.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(outline)
	root.move_child(outline, 0)


static func _chroma(c: Color) -> float:
	return maxf(c.r, maxf(c.g, c.b)) - minf(c.r, minf(c.g, c.b))


static func _rgb_distance(a: Color, b: Color) -> float:
	## Color has no distance_to in Godot 4.3 — compare RGB as Vector3.
	return Vector3(a.r, a.g, a.b).distance_to(Vector3(b.r, b.g, b.b))


static func _boost_accent_contrast(base: Color, accent: Color) -> Color:
	# Keep accent from collapsing into the body block on mid-tier phone LCDs.
	if _chroma(accent) >= 0.16 and _rgb_distance(accent, base) >= 0.22:
		return accent
	return accent.lerp(Color.WHITE, 0.22).lightened(0.1)


static func _boost_punch_contrast(base: Color, punch: Color) -> Color:
	if _chroma(punch) >= 0.18 and _rgb_distance(punch, base) >= 0.26:
		return punch
	return punch.lerp(Color(1.0, 0.92, 0.55), 0.3).lightened(0.12)


static func _mesh_instance(name: String, mesh: Mesh, mat: Material, xform: Transform3D) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = name
	mi.mesh = mesh
	mi.material_override = mat
	mi.transform = xform
	return mi


static func _capsule(h: float, r: float) -> CapsuleMesh:
	var m := CapsuleMesh.new()
	m.height = h
	m.radius = r
	return m


static func _sphere(radius: float) -> SphereMesh:
	var m := SphereMesh.new()
	m.radius = radius
	m.height = radius * 2.0
	return m


static func _box(size: Vector3) -> BoxMesh:
	var m := BoxMesh.new()
	m.size = size
	return m


static func _build_medium(root: Node3D, h: float, r: float, base_mat: Material, accent_mat: Material, punch_mat: Material, kind: String) -> void:
	root.add_child(_mesh_instance(BODY_NAME, _capsule(h, r), base_mat, Transform3D(Basis(), Vector3(0, h * 0.5, 0))))
	# Shoulder / stripe block — kid-readable accent (slightly thicker for phone edge).
	var stripe_h := h * 0.24
	root.add_child(_mesh_instance(ACCENT_NAME, _box(Vector3(r * 2.55, stripe_h, r * 1.15)), accent_mat, Transform3D(Basis(), Vector3(0, h * 0.72, 0))))
	var head_r := r * 0.76
	root.add_child(_mesh_instance(PUNCH_NAME, _sphere(head_r), punch_mat, Transform3D(Basis(), Vector3(0, h + head_r * 0.35, 0))))
	if kind == "medium_asym" or kind == "medium_stance":
		root.add_child(_mesh_instance(PROP_NAME, _box(Vector3(r * 0.45, h * 0.35, r * 0.2)), accent_mat, Transform3D(Basis(), Vector3(r * 1.3, h * 0.55, 0))))


static func _build_lean(root: Node3D, h: float, r: float, base_mat: Material, accent_mat: Material, punch_mat: Material) -> void:
	var basis := Basis().rotated(Vector3(1, 0, 0), deg_to_rad(-12.0))
	root.add_child(_mesh_instance(BODY_NAME, _capsule(h, r * 0.85), base_mat, Transform3D(basis, Vector3(0, h * 0.5, 0.08))))
	root.add_child(_mesh_instance(ACCENT_NAME, _box(Vector3(r * 0.35, h * 0.55, r * 0.2)), accent_mat, Transform3D(Basis(), Vector3(r * 0.95, h * 0.7, 0.1))))
	root.add_child(_mesh_instance(PUNCH_NAME, _sphere(r * 0.55), punch_mat, Transform3D(Basis(), Vector3(0.05, h + r * 0.2, 0.12))))


static func _build_tall(root: Node3D, h: float, r: float, base_mat: Material, accent_mat: Material, punch_mat: Material, slim: bool) -> void:
	var height := h * (1.12 if slim else 1.18)
	var rad := r * (0.75 if slim else 0.82)
	root.add_child(_mesh_instance(BODY_NAME, _capsule(height, rad), base_mat, Transform3D(Basis(), Vector3(0, height * 0.5, 0))))
	# Coat panel / reach cue.
	root.add_child(_mesh_instance(ACCENT_NAME, _box(Vector3(rad * 0.25, height * 0.7, rad * 2.0)), accent_mat, Transform3D(Basis(), Vector3(rad * 1.1, height * 0.45, 0))))
	root.add_child(_mesh_instance(PUNCH_NAME, _sphere(rad * 0.65), punch_mat, Transform3D(Basis(), Vector3(0, height + rad * 0.25, 0))))


static func _build_bulk(root: Node3D, h: float, r: float, base_mat: Material, accent_mat: Material, punch_mat: Material, kind: String) -> void:
	var height := h * (1.05 if kind != "tall_slab" else 1.2)
	var rad := r * (1.35 if kind in ["wide_bulk", "plated_wide"] else 1.2)
	root.add_child(_mesh_instance(BODY_NAME, _capsule(height, rad), base_mat, Transform3D(Basis(), Vector3(0, height * 0.5, 0))))
	root.add_child(_mesh_instance(ACCENT_NAME, _box(Vector3(rad * 2.6, height * 0.18, rad * 1.2)), accent_mat, Transform3D(Basis(), Vector3(0, height * 0.65, 0))))
	if kind == "plated_wide":
		root.add_child(_mesh_instance(PROP_NAME, _box(Vector3(rad * 2.2, height * 0.35, rad * 0.9)), accent_mat, Transform3D(Basis(), Vector3(0, height * 0.45, rad * 0.55))))
	elif kind == "heavy_apron":
		root.add_child(_mesh_instance(PROP_NAME, _box(Vector3(rad * 2.0, height * 0.45, rad * 0.35)), base_mat, Transform3D(Basis(), Vector3(0, height * 0.35, rad * 0.7))))
	elif kind == "broad_elder":
		root.add_child(_mesh_instance(PROP_NAME, _box(Vector3(rad * 2.8, height * 0.2, rad * 1.6)), accent_mat, Transform3D(Basis(), Vector3(0, height * 0.25, 0))))
	root.add_child(_mesh_instance(PUNCH_NAME, _sphere(rad * 0.55), punch_mat, Transform3D(Basis(), Vector3(0, height + rad * 0.15, 0))))


static func _build_small(root: Node3D, h: float, r: float, base_mat: Material, accent_mat: Material, punch_mat: Material) -> void:
	root.add_child(_mesh_instance(BODY_NAME, _capsule(h, r), base_mat, Transform3D(Basis(), Vector3(0, h * 0.5, 0))))
	root.add_child(_mesh_instance(ACCENT_NAME, _box(Vector3(r * 0.2, h * 0.5, r * 0.15)), accent_mat, Transform3D(Basis(), Vector3(r * 1.1, h * 0.85, 0))))
	root.add_child(_mesh_instance(PUNCH_NAME, _sphere(r * 0.7), punch_mat, Transform3D(Basis(), Vector3(0, h + r * 0.25, 0))))


static func _build_beast(root: Node3D, h: float, r: float, base_mat: Material, accent_mat: Material, punch_mat: Material) -> void:
	# Non-humanoid: heavy jaw mass + short torso + digitigrade lean.
	root.add_child(_mesh_instance(BODY_NAME, _capsule(h * 0.75, r * 1.1), base_mat, Transform3D(Basis().rotated(Vector3(1, 0, 0), deg_to_rad(18.0)), Vector3(0, h * 0.4, 0.15))))
	root.add_child(_mesh_instance(ACCENT_NAME, _box(Vector3(r * 1.8, r * 1.1, r * 2.2)), accent_mat, Transform3D(Basis(), Vector3(0, h * 0.85, r * 0.9))))
	root.add_child(_mesh_instance(PUNCH_NAME, _sphere(r * 0.35), punch_mat, Transform3D(Basis(), Vector3(r * 0.55, h * 0.95, r * 1.2))))


static func _build_ghost(root: Node3D, h: float, r: float, base_mat: Material, accent_mat: Material, punch_mat: Material) -> void:
	root.add_child(_mesh_instance(BODY_NAME, _capsule(h, r), base_mat, Transform3D(Basis(), Vector3(0, h * 0.5, 0))))
	# Afterimage offset outline.
	var ghost_mat := (base_mat as StandardMaterial3D).duplicate() as StandardMaterial3D
	ghost_mat.albedo_color = Color(ghost_mat.albedo_color, 0.45)
	ghost_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	root.add_child(_mesh_instance(ACCENT_NAME, _capsule(h * 0.95, r * 0.95), ghost_mat, Transform3D(Basis(), Vector3(0.22, h * 0.52, -0.12))))
	root.add_child(_mesh_instance(PUNCH_NAME, _box(Vector3(r * 0.2, h * 0.4, r * 0.15)), punch_mat, Transform3D(Basis(), Vector3(-r * 0.9, h * 0.6, 0))))


static func _build_carnival(root: Node3D, h: float, r: float, base_mat: Material, accent_mat: Material, punch_mat: Material) -> void:
	root.add_child(_mesh_instance(BODY_NAME, _capsule(h, r), base_mat, Transform3D(Basis(), Vector3(0, h * 0.5, 0))))
	root.add_child(_mesh_instance(ACCENT_NAME, _box(Vector3(r * 2.8, h * 0.35, r * 0.4)), accent_mat, Transform3D(Basis(), Vector3(0, h * 0.55, -r * 0.4))))
	# Oversized mask.
	root.add_child(_mesh_instance(PUNCH_NAME, _box(Vector3(r * 1.6, r * 1.4, r * 0.45)), punch_mat, Transform3D(Basis(), Vector3(0, h + r * 0.4, r * 0.55))))


static func _build_coil(root: Node3D, h: float, r: float, base_mat: Material, accent_mat: Material, punch_mat: Material) -> void:
	var basis := Basis().rotated(Vector3(1, 0, 0), deg_to_rad(28.0))
	root.add_child(_mesh_instance(BODY_NAME, _capsule(h, r), base_mat, Transform3D(basis, Vector3(0, h * 0.45, 0.2))))
	root.add_child(_mesh_instance(ACCENT_NAME, _sphere(r * 0.55), accent_mat, Transform3D(Basis(), Vector3(0, h * 0.25, r * 0.9))))
	root.add_child(_mesh_instance(PROP_NAME, _sphere(r * 0.45), accent_mat, Transform3D(Basis(), Vector3(0, h * 0.12, r * 1.35))))
	root.add_child(_mesh_instance(PUNCH_NAME, _sphere(r * 0.5), punch_mat, Transform3D(Basis(), Vector3(0, h * 0.85, r * 0.35))))


static func _build_executive(root: Node3D, h: float, r: float, base_mat: Material, accent_mat: Material, punch_mat: Material) -> void:
	var height := h * 1.15
	root.add_child(_mesh_instance(BODY_NAME, _capsule(height, r), base_mat, Transform3D(Basis(), Vector3(0, height * 0.5, 0))))
	root.add_child(_mesh_instance(ACCENT_NAME, _box(Vector3(r * 2.6, height * 0.55, r * 0.35)), accent_mat, Transform3D(Basis(), Vector3(0, height * 0.55, -r * 0.7))))
	root.add_child(_mesh_instance(PUNCH_NAME, _box(Vector3(r * 1.2, r * 0.25, r * 0.8)), punch_mat, Transform3D(Basis(), Vector3(0, height + r * 0.1, r * 0.2))))


static func _build_hook(root: Node3D, h: float, r: float, base_mat: Material, accent_mat: Material, punch_mat: Material) -> void:
	root.add_child(_mesh_instance(BODY_NAME, _capsule(h, r), base_mat, Transform3D(Basis(), Vector3(0, h * 0.5, 0))))
	root.add_child(_mesh_instance(ACCENT_NAME, _box(Vector3(r * 0.45, h * 0.15, r * 0.45)), accent_mat, Transform3D(Basis(), Vector3(r * 1.35, h * 0.55, 0))))
	# Chrome hook cue.
	root.add_child(_mesh_instance(PROP_NAME, _box(Vector3(r * 0.25, h * 0.35, r * 0.25)), punch_mat, Transform3D(Basis(), Vector3(r * 1.7, h * 0.4, 0))))
	root.add_child(_mesh_instance(PUNCH_NAME, _sphere(r * 0.65), punch_mat, Transform3D(Basis(), Vector3(0, h + r * 0.2, 0))))


static func _build_pads(root: Node3D, h: float, r: float, base_mat: Material, accent_mat: Material, punch_mat: Material) -> void:
	root.add_child(_mesh_instance(BODY_NAME, _capsule(h * 0.95, r), base_mat, Transform3D(Basis(), Vector3(0, h * 0.48, 0))))
	root.add_child(_mesh_instance(ACCENT_NAME, _box(Vector3(r * 2.2, h * 0.35, r * 1.0)), accent_mat, Transform3D(Basis(), Vector3(0, h * 0.65, 0))))
	root.add_child(_mesh_instance(PROP_NAME, _box(Vector3(r * 0.7, r * 0.55, r * 0.45)), punch_mat, Transform3D(Basis(), Vector3(r * 1.35, h * 0.55, 0))))
	root.add_child(_mesh_instance(PUNCH_NAME, _box(Vector3(r * 0.7, r * 0.55, r * 0.45)), punch_mat, Transform3D(Basis(), Vector3(-r * 1.35, h * 0.55, 0))))


static func _build_guard(root: Node3D, h: float, r: float, base_mat: Material, accent_mat: Material, punch_mat: Material) -> void:
	root.add_child(_mesh_instance(BODY_NAME, _capsule(h * 0.95, r), base_mat, Transform3D(Basis(), Vector3(0, h * 0.48, 0))))
	# Diamond chest plate.
	root.add_child(_mesh_instance(ACCENT_NAME, _box(Vector3(r * 1.4, r * 1.4, r * 0.25)), accent_mat, Transform3D(Basis().rotated(Vector3(0, 0, 1), deg_to_rad(45.0)), Vector3(0, h * 0.7, r * 0.75))))
	root.add_child(_mesh_instance(PUNCH_NAME, _sphere(r * 0.55), punch_mat, Transform3D(Basis(), Vector3(0, h + r * 0.15, 0))))


static func _build_cloak(root: Node3D, h: float, r: float, base_mat: Material, accent_mat: Material, punch_mat: Material) -> void:
	root.add_child(_mesh_instance(BODY_NAME, _capsule(h, r * 1.1), base_mat, Transform3D(Basis(), Vector3(0, h * 0.5, 0))))
	root.add_child(_mesh_instance(ACCENT_NAME, _box(Vector3(r * 2.6, h * 0.2, r * 1.4)), accent_mat, Transform3D(Basis(), Vector3(0, h * 0.85, 0))))
	root.add_child(_mesh_instance(PUNCH_NAME, _sphere(r * 0.6), punch_mat, Transform3D(Basis(), Vector3(0, h + r * 0.2, 0))))


static func _build_angular(root: Node3D, h: float, r: float, base_mat: Material, accent_mat: Material, punch_mat: Material) -> void:
	root.add_child(_mesh_instance(BODY_NAME, _capsule(h, r), base_mat, Transform3D(Basis(), Vector3(0, h * 0.5, 0))))
	root.add_child(_mesh_instance(ACCENT_NAME, _box(Vector3(r * 2.0, h * 0.5, r * 0.35)), accent_mat, Transform3D(Basis(), Vector3(0, h * 0.6, r * 0.55))))
	root.add_child(_mesh_instance(PROP_NAME, _box(Vector3(r * 0.2, h * 0.35, r * 0.2)), punch_mat, Transform3D(Basis(), Vector3(r * 1.2, h * 0.55, 0))))
	root.add_child(_mesh_instance(PUNCH_NAME, _sphere(r * 0.55), punch_mat, Transform3D(Basis(), Vector3(0, h + r * 0.15, 0))))
