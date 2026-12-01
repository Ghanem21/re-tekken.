## PauseMenu — phone-readable pause/resume chrome without clutter.
##
## One title, one hint, quiet YOUR MOVES plate, Resume + Quit.
## Presentation only; MatchDirector owns sim pause.
extends Control

signal pause_changed(is_paused: bool)

@export var menu_scene: PackedScene

@onready var scrim: ColorRect = %Scrim
@onready var panel: Panel = %Panel
@onready var title: Label = %Title
@onready var hint: Label = %Hint
@onready var move_list_plate: PanelContainer = %MoveListPlate
@onready var move_list_title: Label = %MoveListTitle
@onready var move_list_rows: Label = %MoveListRows
@onready var resume_button: Button = %ResumeButton
@onready var quit_button: Button = %QuitButton

var _open: bool = false
var _phase: float = 0.0
var _title_base: int = PauseStyle.TITLE_SIZE


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	visible = false
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	if menu_scene == null:
		menu_scene = load("res://ui/menus/main_menu.tscn") as PackedScene
	PauseStyle.apply_scrim(scrim)
	PauseStyle.apply_panel(panel)
	PauseStyle.apply_title(title)
	PauseStyle.apply_hint(hint)
	HudStyle.apply_move_list_plate(move_list_plate)
	HudStyle.apply_move_list_title(move_list_title)
	HudStyle.apply_move_list_rows(move_list_rows)
	if move_list_title != null:
		move_list_title.text = CommandList.TITLE
	_refresh_move_list()
	PauseStyle.apply_resume_button(resume_button)
	PauseStyle.apply_quit_button(quit_button)
	_title_base = PauseStyle.TITLE_SIZE
	resume_button.pressed.connect(close_pause)
	quit_button.pressed.connect(_on_quit_pressed)
	if scrim != null:
		scrim.gui_input.connect(_on_scrim_input)


func is_open() -> bool:
	return _open


func toggle_pause() -> void:
	if _open:
		close_pause()
	else:
		open_pause()


func open_pause() -> void:
	if _open:
		return
	if MatchDirector.phase == MatchDirector.MatchPhase.IDLE:
		return
	_open = true
	visible = true
	mouse_filter = Control.MOUSE_FILTER_STOP
	_refresh_move_list()
	MatchDirector.set_match_paused(true)
	get_tree().paused = true
	InputAdapter.clear_virtual(0)
	InputAdapter.clear_virtual(1)
	if resume_button != null:
		resume_button.grab_focus()
	pause_changed.emit(true)


func _refresh_move_list() -> void:
	## Quiet command plate from P1's kit — kid pad captions only.
	HudStyle.apply_move_list_plate(move_list_plate)
	HudStyle.apply_move_list_title(move_list_title)
	HudStyle.apply_move_list_rows(move_list_rows)
	if move_list_title != null:
		move_list_title.text = CommandList.TITLE
	if move_list_rows != null:
		move_list_rows.text = CommandList.body_for(MatchSetup.p1_character)
	if move_list_plate != null:
		move_list_plate.visible = true


func close_pause() -> void:
	if not _open:
		return
	_open = false
	visible = false
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	get_tree().paused = false
	MatchDirector.set_match_paused(false)
	pause_changed.emit(false)


func _process(delta: float) -> void:
	if not _open or title == null:
		return
	_phase += delta
	# Soft title breath — presence without noisy chrome.
	var pulse := 1.0 + 0.04 * sin(_phase * 2.4)
	title.add_theme_font_size_override("font_size", int(round(float(_title_base) * pulse)))
	var gold := PauseStyle.TITLE_FG.lerp(Color.WHITE, 0.1 + 0.1 * sin(_phase * 2.4))
	title.add_theme_color_override("font_color", gold)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("pause") or event.is_action_pressed("ui_cancel"):
		if MatchDirector.phase == MatchDirector.MatchPhase.MATCH_END and not _open:
			return
		toggle_pause()
		get_viewport().set_input_as_handled()
		return
	if _open and event.is_action_pressed("ui_accept"):
		close_pause()
		get_viewport().set_input_as_handled()


func _on_scrim_input(event: InputEvent) -> void:
	## Dim backdrop is not a dismiss target — avoid accidental resume mid-thumb.
	if event is InputEventMouseButton and event.pressed:
		get_viewport().set_input_as_handled()


func _on_quit_pressed() -> void:
	_open = false
	visible = false
	get_tree().paused = false
	MatchDirector.set_match_paused(false)
	MatchDirector.abort_to_idle()
	InputAdapter.clear_virtual(0)
	InputAdapter.clear_virtual(1)
	InputAdapter.set_device_muted(1, false)
	pause_changed.emit(false)
	if menu_scene == null:
		push_error("PauseMenu: missing main_menu.tscn")
		return
	get_tree().change_scene_to_packed(menu_scene)
