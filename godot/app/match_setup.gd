## MatchSetup — carries selected CharacterDefs + StageDef + mode into versus.
##
## Autoload. Combat core stays unaware of menus; versus/training read these once.
extends Node

const MODE_VERSUS := &"versus"
const MODE_TRAINING := &"training"

var p1_character: CharacterDef
var p2_character: CharacterDef
var stage: StageDef
## When true, P2 is driven by SimpleCpuController via InputAdapter (versus).
var p2_is_cpu: bool = true
## versus | training
var mode: StringName = MODE_VERSUS
## Training dummy recipe (stand / block / crouch_block / jump / cpu_simple).
var dummy_mode: StringName = TrainingDummy.MODE_STAND


func _ready() -> void:
	if stage == null:
		stage = StageCatalog.default_stage()


func clear() -> void:
	p1_character = null
	p2_character = null
	if is_training():
		p2_is_cpu = TrainingDummy.is_cpu_mode(dummy_mode)
	else:
		p2_is_cpu = true
	if stage == null:
		stage = StageCatalog.default_stage()


func has_both() -> bool:
	return p1_character != null and p2_character != null


func ensure_stage() -> StageDef:
	if stage == null:
		stage = StageCatalog.default_stage()
	return stage


func is_training() -> bool:
	return mode == MODE_TRAINING


func set_versus() -> void:
	mode = MODE_VERSUS
	p2_is_cpu = true


func set_training() -> void:
	mode = MODE_TRAINING
	dummy_mode = TrainingDummy.MODE_STAND
	p2_is_cpu = false


func cycle_dummy_mode() -> StringName:
	dummy_mode = TrainingDummy.next_mode(dummy_mode)
	p2_is_cpu = TrainingDummy.is_cpu_mode(dummy_mode)
	return dummy_mode
