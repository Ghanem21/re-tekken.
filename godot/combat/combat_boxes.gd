## CombatBoxes — AABB helpers for hit / hurt / push queries.
##
## Boxes are authored in fighter-local space (feet origin). World X is mirrored
## by facing so the same MoveDef works for both sides.
class_name CombatBoxes
extends Object


static func world_aabb(origin: Vector3, facing: float, center: Vector3, half_extents: Vector3) -> AABB:
	var face := 1.0 if facing >= 0.0 else -1.0
	var world_center := origin + Vector3(center.x * face, center.y, center.z)
	var pos := world_center - half_extents
	return AABB(pos, half_extents * 2.0)


static func overlaps(a: AABB, b: AABB) -> bool:
	return a.intersects(b)


static func overlap_depth_x(a: AABB, b: AABB) -> float:
	if not overlaps(a, b):
		return 0.0
	var a_min := a.position.x
	var a_max := a.position.x + a.size.x
	var b_min := b.position.x
	var b_max := b.position.x + b.size.x
	return minf(a_max, b_max) - maxf(a_min, b_min)
