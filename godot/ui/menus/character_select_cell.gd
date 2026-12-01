## One roster cell on the select grid — large touch target, bible public name.
##
## Forwards hover/focus to the portrait so idle vs focus motion stays readable.
## Size / focus chrome floors live on HudStyle (phone glance, no clutter).
extends Button

signal fighter_pressed(def: CharacterDef)

var character_def: CharacterDef
var _portrait: CharacterPortraitStub


func setup(def: CharacterDef) -> void:
	character_def = def
	# Phone-thumb friendly grid tile — HudStyle.SELECT_CELL_MIN floor.
	HudStyle.apply_select_cell(self)
	flat = true
	tooltip_text = "%s — %s" % [def.public_name, def.codename]
	_ensure_portrait()
	_portrait.set_character(def)
	pressed.connect(_on_pressed)
	mouse_entered.connect(_on_hover.bind(true))
	mouse_exited.connect(_on_hover.bind(false))
	focus_entered.connect(_on_hover.bind(true))
	focus_exited.connect(_sync_focus_from_state)


func set_slot_highlight(tag: String) -> void:
	_ensure_portrait()
	_portrait.player_tag = tag
	_portrait.set_selected(tag != "")
	# Selected slots keep a soft focus read even without pointer hover.
	if tag != "":
		_portrait.set_focused(true)
	else:
		_sync_focus_from_state()


func _ensure_portrait() -> void:
	if _portrait != null:
		return
	_portrait = CharacterPortraitStub.new()
	_portrait.name = "Portrait"
	_portrait.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_portrait.compact = true
	_portrait.show_name = true
	_portrait.show_codename = false
	add_child(_portrait)
	# Keep button clickable above portrait (portrait ignores mouse).
	move_child(_portrait, 0)


func _on_hover(is_on: bool) -> void:
	_ensure_portrait()
	if _portrait.selected:
		_portrait.set_focused(true)
		return
	_portrait.set_focused(is_on or has_focus())


func _sync_focus_from_state() -> void:
	_ensure_portrait()
	if _portrait.selected:
		_portrait.set_focused(true)
	else:
		_portrait.set_focused(has_focus() or is_hovered())


func _on_pressed() -> void:
	if character_def != null:
		fighter_pressed.emit(character_def)
