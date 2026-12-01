## RosterCatalog — stable load order for all 25 selectable CharacterDefs.
class_name RosterCatalog
extends RefCounted

## Folder slug under res://characters/ for each engineering ID.
const FOLDERS: PackedStringArray = [
	"c01_anchor_ash",
	"c02_rush_fox",
	"c03_spear_long",
	"c04_iron_hug",
	"c05_twin_stance",
	"c06_mirror_guard",
	"c07_arc_shot",
	"c08_boulder",
	"c09_sky_reed",
	"c10_trick_coin",
	"c11_wire_tech",
	"c12_glass_fang",
	"c13_bulwark",
	"c14_beast_jaw",
	"c15_hook_chain",
	"c16_tide_palm",
	"c17_ember_crown",
	"c18_frost_needle",
	"c19_drum_pulse",
	"c20_clay_forge",
	"c21_sovereign_veil",
	"c22_depth_coil",
	"c23_root_judge",
	"c24_ghost_frame",
	"c25_mask_lottery",
]


static func character_def_path(folder: String) -> String:
	return "res://characters/%s/character_def.tres" % folder


static func load_all() -> Array[CharacterDef]:
	var out: Array[CharacterDef] = []
	for folder in FOLDERS:
		var path := character_def_path(folder)
		var res := load(path)
		if res is CharacterDef:
			out.append(res)
		else:
			push_error("RosterCatalog: missing or invalid CharacterDef at %s" % path)
	return out


static func expected_count() -> int:
	return FOLDERS.size()
