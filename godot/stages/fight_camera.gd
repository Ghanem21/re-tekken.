## FightCamera — phone-readable dual-fighter framing helpers.
##
## Keeps both bodies on-screen with side padding and a soft wall clamp.
## Presentation only; does not change combat rules or stage collision.
class_name FightCamera
extends RefCounted

## Vertical FOV floors for mid-tier phone landscape readability.
const BASE_FOV := 56.0
const MAX_FOV := 66.0
## Pull-back range (world Z). Wider than graybox so far-apart bouts still fit.
const MIN_Z := 8.0
const MAX_Z := 14.0
const DIST_Z_FACTOR := 0.48
## Extra world meters beyond the outer fighter so pads/HUD don't crop limbs.
const SIDE_PADDING := 1.85
## Soft clamp so mid framing doesn't sit past graybox walls (±12).
const STAGE_HALF_X := 10.5
const CAM_Y := 2.55
const LOOK_Y := 1.35
const FOLLOW_LERP := 0.11
const FOV_LERP := 0.14
## Phone landscape aspects under this get a little more FOV / pull-back.
const NARROW_ASPECT := 1.7
## Hit punch / FOV kick floors — readable impact, soft enough to avoid nausea.
const PUNCH_OFFSET_MAX := 0.32
const PUNCH_AMOUNT_MIN := 0.12
const PUNCH_AMOUNT_MAX := 0.32
const PUNCH_FOV_MIN := 1.0
const PUNCH_FOV_MAX := 2.6
const PUNCH_TIME_MIN := 0.12
const PUNCH_TIME_MAX := 0.22
const BLOCK_PUNCH_AMOUNT := 0.12
const BLOCK_PUNCH_FOV := 1.0
const BLOCK_PUNCH_TIME := 0.12
const PUNCH_FOV_LERP := 0.22


static func aspect_ratio() -> float:
	var vp := Engine.get_main_loop() as SceneTree
	if vp == null or vp.root == null:
		return 16.0 / 9.0
	var size := vp.root.get_visible_rect().size
	if size.y <= 0.001:
		return 16.0 / 9.0
	return size.x / size.y


static func framing(p1_pos: Vector3, p2_pos: Vector3, aspect: float = -1.0) -> Dictionary:
	## Returns { position: Vector3, look_at: Vector3, fov: float }.
	if aspect <= 0.0:
		aspect = aspect_ratio()
	var mid_x := (p1_pos.x + p2_pos.x) * 0.5
	mid_x = clampf(mid_x, -STAGE_HALF_X, STAGE_HALF_X)
	var dist := absf(p1_pos.x - p2_pos.x)
	var half_span := dist * 0.5 + SIDE_PADDING

	var fov := BASE_FOV
	# Narrow / tall phone windows need more horizontal coverage.
	if aspect < NARROW_ASPECT:
		fov += lerpf(6.0, 0.0, clampf((aspect - 1.2) / (NARROW_ASPECT - 1.2), 0.0, 1.0))
	# Far separations open FOV a touch before we max pull-back.
	fov += clampf((dist - 4.0) * 0.55, 0.0, 6.0)
	fov = clampf(fov, BASE_FOV, MAX_FOV)

	var z_from_dist := clampf(MIN_Z + dist * DIST_Z_FACTOR, MIN_Z, MAX_Z)
	var z_fit := _z_to_fit_half_span(half_span, fov, aspect)
	var z := clampf(maxf(z_from_dist, z_fit), MIN_Z, MAX_Z)

	# If still short of fit at MAX_Z, widen FOV to reclaim side margin.
	var fit_at_max := _half_width_at(z, fov, aspect)
	if fit_at_max < half_span:
		var need := _fov_to_fit_half_span(half_span, z, aspect)
		fov = clampf(maxf(fov, need), BASE_FOV, MAX_FOV)

	var position := Vector3(mid_x, CAM_Y, z)
	var look := Vector3(mid_x, LOOK_Y, 0.0)
	return {"position": position, "look_at": look, "fov": fov}


static func clamp_punch_offset(punch_offset: Vector3) -> Vector3:
	## Soft translation cap so hit punches stay glanceable without nausea.
	if punch_offset.length() <= PUNCH_OFFSET_MAX:
		return punch_offset
	return punch_offset.limit_length(PUNCH_OFFSET_MAX)


static func apply(
	camera: Camera3D,
	p1_pos: Vector3,
	p2_pos: Vector3,
	punch_offset: Vector3 = Vector3.ZERO,
	aspect: float = -1.0
) -> float:
	## Lerps camera pose toward framing. Returns desired base FOV (host/juice owns FOV).
	if camera == null:
		return BASE_FOV
	var frame := framing(p1_pos, p2_pos, aspect)
	var punch := clamp_punch_offset(punch_offset)
	var target: Vector3 = frame["position"] + punch
	var look: Vector3 = frame["look_at"]
	var desired_fov: float = frame["fov"]
	camera.global_position = camera.global_position.lerp(target, FOLLOW_LERP)
	if camera.global_position.distance_squared_to(look) > 0.0001:
		camera.look_at(look, Vector3.UP)
	return desired_fov


static func _half_width_at(z: float, v_fov_deg: float, aspect: float) -> float:
	var v_fov := deg_to_rad(v_fov_deg)
	var h_fov := 2.0 * atan(tan(v_fov * 0.5) * maxf(aspect, 0.5))
	return absf(z) * tan(h_fov * 0.5)


static func _z_to_fit_half_span(half_span: float, v_fov_deg: float, aspect: float) -> float:
	var v_fov := deg_to_rad(v_fov_deg)
	var h_fov := 2.0 * atan(tan(v_fov * 0.5) * maxf(aspect, 0.5))
	var denom := tan(h_fov * 0.5)
	if denom <= 0.0001:
		return MAX_Z
	return half_span / denom


static func _fov_to_fit_half_span(half_span: float, z: float, aspect: float) -> float:
	## Solve vertical FOV so horizontal coverage at z covers half_span.
	if absf(z) <= 0.0001:
		return MAX_FOV
	var need_h := 2.0 * atan(half_span / absf(z))
	var v := 2.0 * atan(tan(need_h * 0.5) / maxf(aspect, 0.5))
	return rad_to_deg(v)
