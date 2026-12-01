## StageCatalog — launch venues selectable from versus setup.
class_name StageCatalog
extends RefCounted

const PATHS: PackedStringArray = [
	"res://stages/s01_saltglass_pier/stage_def.tres",
	"res://stages/s02_quarry_lamp_bowl/stage_def.tres",
	"res://stages/s03_iris_rail_cut/stage_def.tres",
]


static func load_all() -> Array[StageDef]:
	var out: Array[StageDef] = []
	for path in PATHS:
		var res := load(path)
		if res is StageDef:
			out.append(res)
		else:
			push_error("StageCatalog: missing or invalid StageDef at %s" % path)
	return out


static func expected_count() -> int:
	return PATHS.size()


static func default_stage() -> StageDef:
	var all := load_all()
	if all.is_empty():
		return null
	return all[0]
