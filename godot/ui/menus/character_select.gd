## Character select — roster + stage pick, then versus or training practice.
extends Control

@export var versus_scene: PackedScene
@export var menu_scene: PackedScene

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
@onready var stage_row: HBoxContainer = %StageRow
@onready var stage_hint: Label = %StageHint
@onready var cpu_toggle: CheckButton = %CpuToggle
@onready var subtitle: Label = %Subtitle
@onready var dummy_row: HBoxContainer = %DummyRow

var _roster: Array[CharacterDef] = []
var _stages: Array[StageDef] = []
var _cells: Array[Button] = []
var _stage_buttons: Array[Button] = []
var _dummy_buttons: Array[Button] = []
var _picking_slot: int = 0  # 0 = P1, 1 = P2


func _ready() -> void:
	if versus_scene == null:
		versus_scene = load("res://stages/local_versus.tscn") as PackedScene
	if menu_scene == null:
		menu_scene = load("res://ui/menus/main_menu.tscn") as PackedScene
	_roster = RosterCatalog.load_all()
	_stages = StageCatalog.load_all()
	MatchSetup.ensure_stage()
	_build_grid()
	_build_stage_row()
	_build_dummy_row()
	fight_button.pressed.connect(_on_fight_pressed)
	fight_button.disabled = true
	if cpu_toggle != null:
		cpu_toggle.button_pressed = MatchSetup.p2_is_cpu
		cpu_toggle.toggled.connect(_on_cpu_toggled)
	_apply_mode_chrome()
	_refresh_panels()
	status_label.text = "%d fighters · %d stages" % [_roster.size(), _stages.size()]
	if _roster.size() != RosterCatalog.expected_count():
		push_warning(
			"Character select expected %d fighters, got %d"
			% [RosterCatalog.expected_count(), _roster.size()]
		)
	if _stages.size() != StageCatalog.expected_count():
		push_warning(
			"Character select expected %d stages, got %d"
			% [StageCatalog.expected_count(), _stages.size()]
		)


func _apply_mode_chrome() -> void:
	var training := MatchSetup.is_training()
	if subtitle != null:
		subtitle.text = (
			"Aegis Circuit — Training Setup"
			if training
			else "Aegis Circuit — Character Select"
		)
	fight_button.text = "PRACTICE" if training else "FIGHT"
	if cpu_toggle != null:
		cpu_toggle.visible = not training
	if dummy_row != null:
		dummy_row.visible = training
		dummy_row.get_parent().visible = training
	_refresh_cpu_label()
	_refresh_dummy_buttons()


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


func _build_stage_row() -> void:
	for child in stage_row.get_children():
		child.queue_free()
	_stage_buttons.clear()
	for stage in _stages:
		var btn := Button.new()
		btn.custom_minimum_size = Vector2(220, 64)
		btn.toggle_mode = true
		btn.text = "%s\n%s" % [stage.public_name, stage.tagline]
		btn.clip_text = true
		btn.focus_mode = Control.FOCUS_ALL
		_style_stage_button(btn, stage, false)
		btn.pressed.connect(_on_stage_pressed.bind(stage))
		stage_row.add_child(btn)
		_stage_buttons.append(btn)
	_refresh_stage_buttons()


func _build_dummy_row() -> void:
	if dummy_row == null:
		return
	for child in dummy_row.get_children():
		child.queue_free()
	_dummy_buttons.clear()
	for mode in TrainingDummy.MODE_ORDER:
		var btn := Button.new()
		btn.custom_minimum_size = Vector2(150, 44)
		btn.toggle_mode = true
		btn.text = TrainingDummy.label_for(mode).replace("Dummy: ", "")
		btn.focus_mode = Control.FOCUS_ALL
		btn.pressed.connect(_on_dummy_mode_pressed.bind(mode))
		dummy_row.add_child(btn)
		_dummy_buttons.append(btn)


func _style_stage_button(btn: Button, stage: StageDef, selected: bool) -> void:
	var sb := StyleBoxFlat.new()
	sb.bg_color = stage.floor_color.darkened(0.15 if selected else 0.35)
	sb.border_color = stage.accent_color if selected else stage.trim_color
	sb.set_border_width_all(3 if selected else 2)
	sb.set_corner_radius_all(6)
	sb.content_margin_left = 10
	sb.content_margin_right = 10
	sb.content_margin_top = 8
	sb.content_margin_bottom = 8
	btn.add_theme_stylebox_override("normal", sb)
	btn.add_theme_stylebox_override("hover", sb)
	btn.add_theme_stylebox_override("pressed", sb)
	btn.add_theme_stylebox_override("focus", sb)
	btn.add_theme_color_override("font_color", Color(0.98, 0.97, 0.94))
	btn.add_theme_font_size_override("font_size", 14)


func _on_stage_pressed(stage: StageDef) -> void:
	MatchSetup.stage = stage
	_refresh_stage_buttons()


func _on_dummy_mode_pressed(mode: StringName) -> void:
	MatchSetup.dummy_mode = mode
	MatchSetup.p2_is_cpu = TrainingDummy.is_cpu_mode(mode)
	_refresh_dummy_buttons()
	_refresh_panels()


func _refresh_stage_buttons() -> void:
	var current := MatchSetup.ensure_stage()
	var current_id := current.stage_id if current != null else ""
	for i in range(_stage_buttons.size()):
		var stage: StageDef = _stages[i]
		var selected := stage.stage_id == current_id
		_stage_buttons[i].button_pressed = selected
		_style_stage_button(_stage_buttons[i], stage, selected)
	if current != null:
		stage_hint.text = "Arena: %s" % current.public_name
	else:
		stage_hint.text = "Arena: —"


func _refresh_dummy_buttons() -> void:
	if not MatchSetup.is_training():
		return
	for i in range(_dummy_buttons.size()):
		var mode: StringName = TrainingDummy.MODE_ORDER[i]
		var selected := mode == MatchSetup.dummy_mode
		_dummy_buttons[i].button_pressed = selected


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
	_refresh_stage_buttons()
	_refresh_dummy_buttons()
	var both := MatchSetup.has_both()
	fight_button.disabled = not both
	if both:
		if MatchSetup.is_training():
			prompt_label.text = "Ready — set dummy options, then PRACTICE"
		else:
			prompt_label.text = "Ready — pick arena if needed, then FIGHT"
	elif MatchSetup.p1_character == null:
		prompt_label.text = "Pick Player 1"
		_picking_slot = 0
	else:
		prompt_label.text = "Pick Dummy / Player 2" if MatchSetup.is_training() else "Pick Player 2"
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
	var side_tag := tag
	if tag == "P2":
		if MatchSetup.is_training():
			side_tag = "DUMMY"
		elif MatchSetup.p2_is_cpu:
			side_tag = "P2 CPU"
	if def == null:
		name_label.text = "— choose —"
		meta.text = side_tag
	else:
		name_label.text = def.public_name
		# Codename is the kid-readable select ID; archetype stays in tooltip/meta trail.
		meta.text = "%s · %s" % [side_tag, def.codename]
	portrait.show_codename = def != null
	portrait.compact = false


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


func _on_cpu_toggled(pressed: bool) -> void:
	if MatchSetup.is_training():
		return
	MatchSetup.p2_is_cpu = pressed
	_refresh_cpu_label()
	_refresh_panels()


func _refresh_cpu_label() -> void:
	if cpu_toggle == null:
		return
	cpu_toggle.text = "P2: CPU Opponent" if MatchSetup.p2_is_cpu else "P2: Human"


func _on_fight_pressed() -> void:
	if not MatchSetup.has_both():
		return
	MatchSetup.ensure_stage()
	if versus_scene == null:
		push_error("Character select: missing local_versus.tscn")
		return
	if MatchSetup.is_training():
		MatchSetup.p2_is_cpu = TrainingDummy.is_cpu_mode(MatchSetup.dummy_mode)
	elif cpu_toggle != null:
		MatchSetup.p2_is_cpu = cpu_toggle.button_pressed
	get_tree().change_scene_to_packed(versus_scene)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_accept") and MatchSetup.has_both():
		_on_fight_pressed()
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("ui_cancel"):
		# Back to main menu so Versus/Training can be re-picked.
		if menu_scene != null:
			get_tree().change_scene_to_packed(menu_scene)
		else:
			MatchSetup.clear()
			_picking_slot = 0
			_refresh_panels()
		get_viewport().set_input_as_handled()
