## Character select — all 25 bible public names, then launch local versus.
extends Control

@export var versus_scene: PackedScene

@onready var grid: GridContainer = %RosterGrid
@onready var p1_portrait: CharacterPortraitStub = %P1Portrait
@onready var p2_portrait: CharacterPortraitStub = %P2Portrait
@onready var p1_name: Label = %P1Name
@onready var p2_name: Label = %P2Name
@onready var p1_meta: Label = %P1Meta
@onready var p2_meta: Label = %P2Meta
@onready var prompt_label: Label = %PromptLabel
@onready var fight_button: Button = %FightButton
@onready var status_label: Label = %StatusLabel

var _roster: Array[CharacterDef] = []
var _cells: Array[Button] = []
var _picking_slot: int = 0  # 0 = P1, 1 = P2


func _ready() -> void:
	if versus_scene == null:
		versus_scene = load("res://stages/local_versus.tscn") as PackedScene
	_roster = RosterCatalog.load_all()
	_build_grid()
	fight_button.pressed.connect(_on_fight_pressed)
	fight_button.disabled = true
	_refresh_panels()
	status_label.text = "%d fighters ready" % _roster.size()
	if _roster.size() != RosterCatalog.expected_count():
		push_warning(
			"Character select expected %d fighters, got %d"
			% [RosterCatalog.expected_count(), _roster.size()]
		)


func _build_grid() -> void:
	for child in grid.get_children():
		child.queue_free()
	_cells.clear()
	var cell_script: Script = load("res://ui/menus/character_select_cell.gd")
	for def in _roster:
		var cell := Button.new()
		cell.set_script(cell_script)
		cell.setup(def)
		cell.fighter_pressed.connect(_on_fighter_pressed)
		grid.add_child(cell)
		_cells.append(cell)


func _on_fighter_pressed(def: CharacterDef) -> void:
	if def == null:
		return
	if _picking_slot == 0:
		MatchSetup.p1_character = def
		_picking_slot = 1
	else:
		MatchSetup.p2_character = def
		_picking_slot = 0
	_refresh_panels()


func _refresh_panels() -> void:
	_apply_side(p1_portrait, p1_name, p1_meta, MatchSetup.p1_character, "P1")
	_apply_side(p2_portrait, p2_name, p2_meta, MatchSetup.p2_character, "P2")
	_update_cell_tags()
	var both := MatchSetup.has_both()
	fight_button.disabled = not both
	if both:
		prompt_label.text = "Ready — tap FIGHT or re-pick either side"
	elif MatchSetup.p1_character == null:
		prompt_label.text = "Pick Player 1"
		_picking_slot = 0
	else:
		prompt_label.text = "Pick Player 2"
		_picking_slot = 1


func _apply_side(
	portrait: CharacterPortraitStub,
	name_label: Label,
	meta: Label,
	def: CharacterDef,
	tag: String
) -> void:
	portrait.player_tag = tag
	portrait.set_selected(def != null)
	portrait.set_character(def)
	if def == null:
		name_label.text = "— choose —"
		meta.text = tag
	else:
		name_label.text = def.public_name
		meta.text = "%s · %s" % [tag, def.archetype]


func _update_cell_tags() -> void:
	var p1_id := ""
	var p2_id := ""
	if MatchSetup.p1_character != null:
		p1_id = MatchSetup.p1_character.character_id
	if MatchSetup.p2_character != null:
		p2_id = MatchSetup.p2_character.character_id
	for cell in _cells:
		if cell == null or not cell.has_method("set_slot_highlight"):
			continue
		var def: CharacterDef = cell.get("character_def")
		var tag := ""
		if def != null:
			if def.character_id == p1_id:
				tag = "P1"
			elif def.character_id == p2_id:
				tag = "P2"
		cell.call("set_slot_highlight", tag)


func _on_fight_pressed() -> void:
	if not MatchSetup.has_both():
		return
	if versus_scene == null:
		push_error("Character select: missing local_versus.tscn")
		return
	get_tree().change_scene_to_packed(versus_scene)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_accept") and MatchSetup.has_both():
		_on_fight_pressed()
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("ui_cancel"):
		MatchSetup.clear()
		_picking_slot = 0
		_refresh_panels()
		get_viewport().set_input_as_handled()
