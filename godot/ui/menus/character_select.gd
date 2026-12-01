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
@onready var mode_badge: Label = %ModeBadge
@onready var stage_title: Label = %StageTitle
@onready var dummy_title: Label = %DummyTitle
@onready var dummy_row: HBoxContainer = %DummyRow
@onready var dummy_hint: Label = %DummyHint
@onready var atmosphere_top: ColorRect = $AtmosphereTop
@onready var atmosphere_accent: ColorRect = $AtmosphereAccent

var _roster: Array[CharacterDef] = []
var _stages: Array[StageDef] = []
var _cells: Array[Button] = []
var _stage_buttons: Array[Button] = []
var _dummy_buttons: Array[Button] = []
var _picking_slot: int = 0  # 0 = P1, 1 = P2

const _VERSUS_GOLD := Color(0.95, 0.78, 0.28, 1.0)
const _TRAIN_TEAL := Color(0.35, 0.82, 0.86, 1.0)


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
	_apply_select_readability()
	fight_button.pressed.connect(_on_fight_pressed)
	fight_button.disabled = true
	if cpu_toggle != null:
		cpu_toggle.button_pressed = MatchSetup.p2_is_cpu
		cpu_toggle.toggled.connect(_on_cpu_toggled)
	_apply_mode_chrome()
	_refresh_panels()
	status_label.text = "%d fighters · %d venues · Back = menu" % [
		_roster.size(), _stages.size()
	]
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


func _apply_select_readability() -> void:
	## HudStyle floors: larger side names/portraits + grid spacing, no extra widgets.
	if grid != null:
		grid.add_theme_constant_override("h_separation", HudStyle.SELECT_GRID_SEP)
		grid.add_theme_constant_override("v_separation", HudStyle.SELECT_GRID_SEP)
	HudStyle.apply_select_side_name(p1_name)
	HudStyle.apply_select_side_name(p2_name)
	if p1_portrait != null:
		p1_portrait.custom_minimum_size = HudStyle.SELECT_SIDE_MIN
	if p2_portrait != null:
		p2_portrait.custom_minimum_size = HudStyle.SELECT_SIDE_MIN


func _apply_mode_chrome() -> void:
	var training := MatchSetup.is_training()
	var accent := _TRAIN_TEAL if training else _VERSUS_GOLD
	if mode_badge != null:
		mode_badge.text = "  TRAINING SETUP  " if training else "  VERSUS SETUP  "
		mode_badge.add_theme_color_override("font_color", Color(0.06, 0.08, 0.1, 1))
		_style_badge_label(mode_badge, accent)
	if subtitle != null:
		subtitle.text = (
			"Aegis Circuit — Training Setup"
			if training
			else "Aegis Circuit — Versus Setup"
		)
		subtitle.add_theme_color_override("font_color", accent.lightened(0.35))
	if stage_title != null:
		stage_title.text = "2 · Pick venue"
		_style_stage_heading(stage_title, accent)
	_style_stage_hint_label()
	if dummy_title != null:
		dummy_title.visible = training
		dummy_title.text = "3 · Practice dummy"
	fight_button.text = "PRACTICE" if training else "FIGHT"
	_style_cta_button(fight_button, accent, training)
	if cpu_toggle != null:
		cpu_toggle.visible = not training
	if dummy_row != null:
		dummy_row.visible = training
		dummy_row.get_parent().visible = training
	if atmosphere_top != null:
		atmosphere_top.color = (
			Color(0.12, 0.28, 0.32, 0.92) if training else Color(0.22, 0.24, 0.3, 0.92)
		)
	if atmosphere_accent != null:
		atmosphere_accent.color = (
			Color(0.12, 0.36, 0.38, 0.65) if training else Color(0.28, 0.22, 0.12, 0.55)
		)
	_refresh_cpu_label()
	_refresh_dummy_buttons()


func _style_badge_label(label: Label, fill: Color) -> void:
	# Approximate a pill with outline + solid fill via theme colors only.
	label.add_theme_color_override("font_outline_color", fill)
	label.add_theme_constant_override("outline_size", 10)
	label.add_theme_color_override("font_color", Color(0.06, 0.08, 0.1, 1))
	label.add_theme_font_size_override("font_size", 15)


func _style_cta_button(btn: Button, fill: Color, training: bool) -> void:
	if btn == null:
		return
	var normal := StyleBoxFlat.new()
	normal.bg_color = fill.darkened(0.08 if training else 0.05)
	normal.set_corner_radius_all(12)
	normal.set_border_width_all(2)
	normal.border_color = fill.lightened(0.2)
	normal.content_margin_left = 18
	normal.content_margin_right = 18
	normal.content_margin_top = 12
	normal.content_margin_bottom = 12
	var hover := normal.duplicate() as StyleBoxFlat
	hover.bg_color = fill.lightened(0.1)
	var disabled := normal.duplicate() as StyleBoxFlat
	disabled.bg_color = Color(0.18, 0.2, 0.24, 0.85)
	disabled.border_color = Color(0.4, 0.42, 0.46, 0.7)
	btn.add_theme_stylebox_override("normal", normal)
	btn.add_theme_stylebox_override("hover", hover)
	btn.add_theme_stylebox_override("pressed", hover)
	btn.add_theme_stylebox_override("disabled", disabled)
	btn.add_theme_color_override("font_color", Color(0.08, 0.1, 0.12, 1))
	btn.add_theme_color_override("font_hover_color", Color(0.08, 0.1, 0.12, 1))
	btn.add_theme_color_override("font_disabled_color", Color(0.65, 0.68, 0.72, 1))
	btn.add_theme_font_size_override("font_size", 26)
	btn.custom_minimum_size = Vector2(240, 64)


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
	var tile_script: Script = load("res://ui/menus/stage_select_tile.gd")
	for stage in _stages:
		var tile: StageSelectTile = tile_script.new() as StageSelectTile
		tile.setup(stage)
		tile.stage_pressed.connect(_on_stage_pressed)
		stage_row.add_child(tile)
		_stage_buttons.append(tile)
	_refresh_stage_buttons()


func _build_dummy_row() -> void:
	if dummy_row == null:
		return
	for child in dummy_row.get_children():
		child.queue_free()
	_dummy_buttons.clear()
	for mode in TrainingDummy.MODE_ORDER:
		var btn := Button.new()
		btn.custom_minimum_size = Vector2(132, 58)
		btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		btn.toggle_mode = true
		btn.text = TrainingDummy.select_label_for(mode)
		btn.tooltip_text = TrainingDummy.hint_for(mode)
		btn.focus_mode = Control.FOCUS_ALL
		btn.add_theme_font_size_override("font_size", 17)
		btn.pressed.connect(_on_dummy_mode_pressed.bind(mode))
		dummy_row.add_child(btn)
		_dummy_buttons.append(btn)
	_refresh_dummy_hint()
	_refresh_dummy_buttons()


func _on_stage_pressed(stage: StageDef) -> void:
	MatchSetup.stage = stage
	_refresh_stage_buttons()


func _on_dummy_mode_pressed(mode: StringName) -> void:
	MatchSetup.dummy_mode = mode
	MatchSetup.p2_is_cpu = TrainingDummy.is_cpu_mode(mode)
	_refresh_dummy_buttons()
	_refresh_panels()


func _refresh_dummy_hint() -> void:
	if dummy_hint == null:
		return
	# Single clear line — mode wording already lives on the chips.
	dummy_hint.text = TrainingDummy.hint_for(MatchSetup.dummy_mode)
	dummy_hint.add_theme_font_size_override("font_size", 17)
	dummy_hint.add_theme_color_override("font_color", Color(0.88, 0.94, 0.96, 1.0))
	dummy_hint.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.85))
	dummy_hint.add_theme_constant_override("outline_size", 4)


func _refresh_stage_buttons() -> void:
	var current := MatchSetup.ensure_stage()
	var current_id := current.stage_id if current != null else ""
	for i in range(_stage_buttons.size()):
		var stage: StageDef = _stages[i]
		var selected := stage.stage_id == current_id
		var tile := _stage_buttons[i]
		if tile.has_method("set_venue_selected"):
			tile.call("set_venue_selected", selected)
		else:
			tile.button_pressed = selected
	if current != null:
		stage_hint.text = "Venue: %s — %s" % [current.public_name, current.tagline]
	else:
		stage_hint.text = "Venue: —"
	_style_stage_hint_label()


func _refresh_dummy_buttons() -> void:
	if not MatchSetup.is_training():
		return
	for i in range(_dummy_buttons.size()):
		var mode: StringName = TrainingDummy.MODE_ORDER[i]
		var selected := mode == MatchSetup.dummy_mode
		var btn: Button = _dummy_buttons[i]
		btn.button_pressed = selected
		btn.text = TrainingDummy.select_label_for(mode)
		_style_dummy_chip(btn, selected)
	_refresh_dummy_hint()


func _style_dummy_chip(btn: Button, selected: bool) -> void:
	if btn == null:
		return
	var fill := _TRAIN_TEAL if selected else Color(0.12, 0.16, 0.2, 0.92)
	var border := Color(1, 1, 1, 0.9) if selected else Color(0.7, 0.85, 0.9, 0.4)
	var fg := Color(0.04, 0.08, 0.1, 1.0) if selected else Color(0.94, 0.97, 0.98, 1.0)
	var normal := StyleBoxFlat.new()
	normal.bg_color = fill
	normal.border_color = border
	normal.set_border_width_all(2 if selected else 1)
	normal.set_corner_radius_all(10)
	normal.set_content_margin_all(8.0)
	btn.add_theme_stylebox_override("normal", normal)
	btn.add_theme_stylebox_override("hover", normal)
	btn.add_theme_stylebox_override("pressed", normal)
	btn.add_theme_stylebox_override("focus", normal)
	btn.add_theme_color_override("font_color", fg)
	btn.add_theme_color_override("font_pressed_color", fg)
	btn.add_theme_color_override("font_hover_color", fg)
	btn.add_theme_font_size_override("font_size", 17)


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
			prompt_label.text = "Ready · set dummy, then PRACTICE"
		else:
			prompt_label.text = "Ready · check venue, then FIGHT"
	elif MatchSetup.p1_character == null:
		prompt_label.text = "1 · Pick Player 1"
		_picking_slot = 0
	else:
		prompt_label.text = (
			"1 · Pick Dummy"
			if MatchSetup.is_training()
			else "1 · Pick Player 2"
		)
		_picking_slot = 1
	_style_prompt_label()


func _style_prompt_label() -> void:
	if prompt_label == null:
		return
	prompt_label.add_theme_font_size_override("font_size", 22)
	prompt_label.add_theme_color_override("font_outline_color", Color(0.0, 0.0, 0.0, 0.75))
	prompt_label.add_theme_constant_override("outline_size", 5)


func _style_stage_heading(label: Label, accent: Color) -> void:
	if label == null:
		return
	label.add_theme_font_size_override("font_size", 22)
	label.add_theme_color_override("font_color", accent)
	label.add_theme_color_override("font_outline_color", Color(0.0, 0.0, 0.0, 0.85))
	label.add_theme_constant_override("outline_size", 6)


func _style_stage_hint_label() -> void:
	if stage_hint == null:
		return
	stage_hint.add_theme_font_size_override("font_size", 18)
	stage_hint.add_theme_color_override("font_color", Color(0.9, 0.95, 0.97, 1.0))
	stage_hint.add_theme_color_override("font_outline_color", Color(0.0, 0.0, 0.0, 0.8))
	stage_hint.add_theme_constant_override("outline_size", 5)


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
	# Side panels use selected + focused so locked-in fighters keep light motion.
	portrait.set_focused(def != null)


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
	cpu_toggle.text = "P2: CPU" if MatchSetup.p2_is_cpu else "P2: Human"
	cpu_toggle.tooltip_text = (
		"P2 is a simple CPU opponent"
		if MatchSetup.p2_is_cpu
		else "P2 is a human on the second pad"
	)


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
