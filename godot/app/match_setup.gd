## MatchSetup — carries selected CharacterDefs + StageDef into versus.
##
## Autoload. Combat core stays unaware of menus; versus reads these fields once.
extends Node

var p1_character: CharacterDef
var p2_character: CharacterDef
var stage: StageDef
## When true, P2 is driven by SimpleCpuController via InputAdapter.
var p2_is_cpu: bool = true


func _ready() -> void:
	if stage == null:
		stage = StageCatalog.default_stage()


func clear() -> void:
	p1_character = null
	p2_character = null
	p2_is_cpu = true
	# Keep last stage pick across rematch clears from select cancel;
	# reset to default if unset.
	if stage == null:
		stage = StageCatalog.default_stage()


func has_both() -> bool:
	return p1_character != null and p2_character != null


func ensure_stage() -> StageDef:
	if stage == null:
		stage = StageCatalog.default_stage()
	return stage
