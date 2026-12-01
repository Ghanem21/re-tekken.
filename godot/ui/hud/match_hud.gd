## Match HUD — health, timer, round wins, results overlay, stage label, CPU toggle.
##
## Phone-readable: outlined labels, high-contrast bars, floating damage pops,
## match-end ResultsOverlay with plates + clear Rematch / Quit CTAs.
extends Control

@export var menu_scene: PackedScene

@onready var p1_bar: ProgressBar = $HealthRow/P1Health
@onready var p2_bar: ProgressBar = $HealthRow/P2Health
@onready var p1_name_plate: PanelContainer = $HealthRow/P1NamePlate
@onready var p2_name_plate: PanelContainer = $HealthRow/P2NamePlate
@onready var p1_name: Label = $HealthRow/P1NamePlate/P1Name
@onready var p2_name: Label = $HealthRow/P2NamePlate/P2Name
@onready var timer_label: Label = $TimerLabel
@onready var round_plate: ColorRect = $RoundPlate
@onready var round_label: Label = $RoundLabel
@onready var banner: Label = $Banner
@onready var banner_plate: ColorRect = $BannerPlate
@onready var load_tip_plate: PanelContainer = $LoadTipPlate
@onready var load_tip: Label = $LoadTipPlate/LoadTip
@onready var results_overlay: Control = $ResultsOverlay
@onready var results_scrim: ColorRect = $ResultsOverlay/ResultsScrim
@onready var results_plate: ColorRect = $ResultsOverlay/ResultsPlate
@onready var results_title: Label = $ResultsOverlay/ResultsTitle
@onready var results_name_plate: PanelContainer = $ResultsOverlay/ResultsNamePlate
@onready var results_name: Label = $ResultsOverlay/ResultsNamePlate/ResultsNameVBox/ResultsName
@onready var results_quote: Label = $ResultsOverlay/ResultsNamePlate/ResultsNameVBox/ResultsQuote
@onready var results_score: Label = $ResultsOverlay/ResultsScore
@onready var results_cta_plate: ColorRect = $ResultsOverlay/ResultsCtaPlate
@onready var results_hint: Label = $ResultsOverlay/ResultsHint
@onready var rematch_button: Button = $ResultsOverlay/RematchButton
@onready var quit_menu_button: Button = $ResultsOverlay/QuitMenuButton
@onready var stage_label: Label = $StageLabel
@onready var cpu_toggle: Button = $CpuToggle
@onready var dummy_button: Button = $DummyButton
@onready var dummy_plate: ColorRect = $DummyPlate
@onready var dummy_state_plate: PanelContainer = $DummyStatePlate
@onready var dummy_state_label: Label = $DummyStatePlate/DummyStateVBox/DummyStateLabel
@onready var dummy_state_sub: Label = $DummyStatePlate/DummyStateVBox/DummyStateSub
@onready var pause_button: Button = $PauseButton
@onready var health_plate: ColorRect = $HealthPlate
@onready var timer_plate: ColorRect = $TimerPlate
@onready var combo_hint_plate: ColorRect = $ComboHintPlate
@onready var combo_hint_label: Label = $ComboHintLabel
@onready var combo_hint_sub: Label = $ComboHintSub
@onready var input_buffer_plate: ColorRect = $InputBufferPlate
@onready var input_buffer_label: Label = $InputBufferPlate/InputBufferLabel
@onready var frame_data_plate: ColorRect = $FrameDataPlate
@onready var frame_data_label: Label = $FrameDataPlate/FrameDataLabel
@onready var frame_data_sub: Label = $FrameDataPlate/FrameDataSub
@onready var stun_plate: ColorRect = $StunPlate
@onready var stun_label: Label = $StunPlate/StunLabel
@onready var throw_plate: ColorRect = $ThrowPlate
@onready var throw_label: Label = $ThrowPlate/ThrowLabel
@onready var break_plate: ColorRect = $BreakPlate
@onready var break_label: Label = $BreakPlate/BreakLabel
@onready var wall_plate: ColorRect = $WallPlate
@onready var wall_label: Label = $WallPlate/WallLabel
@onready var air_plate: ColorRect = $AirPlate
@onready var air_label: Label = $AirPlate/AirLabel
@onready var danger_plate: ColorRect = $DangerPlate
@onready var danger_label: Label = $DangerPlate/DangerLabel
@onready var wake_plate: ColorRect = $WakePlate
@onready var wake_label: Label = $WakePlate/WakeLabel
@onready var side_plate: ColorRect = $SidePlate
@onready var side_label: Label = $SidePlate/SideLabel
@onready var crouch_plate: ColorRect = $CrouchPlate
@onready var crouch_label: Label = $CrouchPlate/CrouchLabel
@onready var jump_plate: ColorRect = $JumpPlate
@onready var jump_label: Label = $JumpPlate/JumpLabel
@onready var kd_plate: ColorRect = $KdPlate
@onready var kd_label: Label = $KdPlate/KdLabel
@onready var combo_plate: ColorRect = $ComboPlate
@onready var combo_label: Label = $ComboPlate/ComboLabel
@onready var sfx: CombatSfx = $CombatSfx

var _banner_ticks: int = 0
var _banner_kind: StringName = &"round"
var _result_kind: StringName = &"win"
var _p2_base_name: String = "P2"
var _cpu_on: bool = false
var _cpu_callback: Callable = Callable()
var _dummy_callback: Callable = Callable()
var _pause_callback: Callable = Callable()
var _training_ui: bool = false
var _combo_fighter: FighterController = null
var _combo_hint_key: String = ""
var _p1_fighter: FighterController = null
var _p2_fighter: FighterController = null
var _stun_cue_ticks: int = 0
var _stun_cue_blocked: bool = false
var _stun_cue_counter: bool = false
var _stun_cue_launcher: bool = false
var _stun_cue_perfect: bool = false
var _throw_cue_visible: bool = false
var _break_cue_visible: bool = false
var _wall_cue_visible: bool = false
var _air_cue_visible: bool = false
var _danger_cue_visible: bool = false
var _wake_cue_visible: bool = false
var _side_cue_visible: bool = false
var _crouch_cue_visible: bool = false
var _jump_cue_visible: bool = false
var _kd_cue_visible: bool = false
var _combo_hits: int = 0
var _combo_attacker_slot: int = -1
var _combo_hold_ticks: int = 0
var _combo_flash_hold: float = 0.0
var _combo_flash_alpha: float = 0.0
var _input_cmd_hist: PackedStringArray = PackedStringArray()
var _input_prev_frame: Dictionary = {}
var _frame_data_key: String = ""
var _frame_live_ticks: int = 0
var _frame_live_line: String = ""
var _load_tip_index: int = 0

const _MATCH_START_TIPS := [
	"LOADING · hold BLOCK to stop punches",
	"LOADING · LP RP LK RK — pad on the right",
	"LOADING · tap DASH to close in fast",
	"LOADING · Down+LP special · Down+RK launcher",
]

const _PRACTICE_START_TIPS := [
	"PRACTICE · try LP then RP on the dummy",
	"PRACTICE · hold BLOCK, then counter with LP",
	"PRACTICE · Down+RK launches — follow with air hits",
]


func _ready() -> void:
	if menu_scene == null:
		menu_scene = load("res://ui/menus/main_menu.tscn") as PackedScene
	_apply_readability()
	_hide_results()
	rematch_button.pressed.connect(_on_rematch_pressed)
	if quit_menu_button != null:
		quit_menu_button.pressed.connect(_on_quit_menu_pressed)
	if pause_button != null:
		pause_button.pressed.connect(_on_pause_pressed)
	if cpu_toggle != null:
		cpu_toggle.pressed.connect(_on_cpu_toggle_pressed)
	if dummy_button != null:
		dummy_button.visible = false
		dummy_button.pressed.connect(_on_dummy_pressed)
	if dummy_plate != null:
		dummy_plate.visible = false
	_show_dummy_state(false)
	_set_combo_hint_visible(false)
	MatchDirector.timer_changed.connect(_on_timer_changed)
	MatchDirector.round_started.connect(_on_round_started)
	MatchDirector.round_ended.connect(_on_round_ended)
	MatchDirector.match_ended.connect(_on_match_ended)
	MatchDirector.rematch_ready.connect(_on_rematch_ready)
	MatchDirector.hit_connected.connect(_on_hit_connected)
	banner.text = ""
	_refresh_wins()
	_refresh_cpu_toggle()


func _apply_readability() -> void:
	HudStyle.apply_match_name_plate(p1_name_plate)
	HudStyle.apply_match_name_plate(p2_name_plate)
	HudStyle.apply_name_label(p1_name)
	HudStyle.apply_name_label(p2_name)
	HudStyle.apply_timer_label(timer_label, false)
	HudStyle.apply_round_plate(round_plate)
	HudStyle.apply_round_label(round_label)
	HudStyle.apply_outlined_label(stage_label, HudStyle.STAGE_SIZE, HudStyle.STAGE_FG, HudStyle.STAGE_OUTLINE)
	HudStyle.apply_banner(banner, &"round")
	HudStyle.apply_health_bar(p1_bar, HudStyle.P1_FILL)
	HudStyle.apply_health_bar(p2_bar, HudStyle.P2_FILL)
	HudStyle.apply_button(cpu_toggle)
	HudStyle.apply_dummy_cta(dummy_button)
	HudStyle.apply_dummy_plate(dummy_plate)
	HudStyle.apply_dummy_state_plate(dummy_state_plate)
	HudStyle.apply_dummy_state(dummy_state_label)
	HudStyle.apply_dummy_state_sub(dummy_state_sub)
	HudStyle.apply_button(pause_button)
	HudStyle.apply_results_scrim(results_scrim)
	HudStyle.apply_results_plate(results_plate)
	HudStyle.apply_results_title(results_title, &"win")
	HudStyle.apply_results_name_plate(results_name_plate)
	HudStyle.apply_results_name(results_name)
	HudStyle.apply_results_quote(results_quote)
	HudStyle.apply_results_score(results_score)
	HudStyle.apply_results_cta_plate(results_cta_plate)
	if results_cta_plate != null:
		results_cta_plate.visible = false
	HudStyle.apply_rematch_cta(rematch_button, MatchDirector.training_mode)
	HudStyle.apply_quit_cta(quit_menu_button)
	HudStyle.apply_results_hint(results_hint, MatchDirector.training_mode)
	_hide_results_nameplate()
	if pause_button != null:
		pause_button.text = "PAUSE"
		pause_button.custom_minimum_size = Vector2(120, 48)
		pause_button.tooltip_text = "Pause match"
	HudStyle.apply_health_plate(health_plate)
	HudStyle.apply_timer_plate(timer_plate)
	HudStyle.apply_combo_hint_plate(combo_hint_plate)
	HudStyle.apply_combo_hint(combo_hint_label)
	HudStyle.apply_combo_hint_sub(combo_hint_sub)
	HudStyle.apply_input_buffer_plate(input_buffer_plate)
	HudStyle.apply_input_buffer_label(input_buffer_label)
	_set_input_buffer_visible(false)
	HudStyle.apply_frame_data_plate(frame_data_plate)
	HudStyle.apply_frame_data_label(frame_data_label)
	HudStyle.apply_frame_data_sub(frame_data_sub)
	_set_frame_data_visible(false)
	HudStyle.apply_combo_count_plate(combo_plate)
	HudStyle.apply_combo_count_label(combo_label)
	_hide_combo_counter()
	HudStyle.apply_load_tip_plate(load_tip_plate)
	HudStyle.apply_load_tip(load_tip)
	_hide_banner_plate()
	_hide_load_tip()
	_hide_stun_cue()
	_hide_throw_cue()
	_hide_break_cue()
	_hide_wall_cue()
	_hide_air_cue()
	_hide_danger_cue()
	_hide_wake_cue()
	_hide_side_cue()
	_hide_crouch_cue()
	_hide_jump_cue()
	_hide_kd_cue()


func bind_pause(callback: Callable) -> void:
	_pause_callback = callback
	if pause_button != null:
		pause_button.visible = true


func bind_fighters(p1: FighterController, p2: FighterController) -> void:
	_p1_fighter = p1
	_p2_fighter = p2
	if p1 != null:
		p1_bar.max_value = p1.get_max_health()
		p1_bar.value = p1.health
		if p1.character_def != null:
			p1_name.text = p1.character_def.public_name
		p1.health_changed.connect(_on_p1_health)
	if p2 != null:
		p2_bar.max_value = p2.get_max_health()
		p2_bar.value = p2.health
		if p2.character_def != null:
			_p2_base_name = p2.character_def.public_name
		else:
			_p2_base_name = "P2"
		p2.health_changed.connect(_on_p2_health)
	_refresh_p2_label()
	_on_timer_changed(MatchDirector.get_seconds_left())
	_refresh_wins()
	_hide_stun_cue()


func set_stage_name(stage_name: String) -> void:
	if stage_label != null:
		stage_label.text = stage_name


func bind_cpu_toggle(is_cpu: bool, callback: Callable) -> void:
	_training_ui = false
	_combo_fighter = null
	_cpu_on = is_cpu
	_cpu_callback = callback
	if cpu_toggle != null:
		cpu_toggle.visible = true
	if dummy_button != null:
		dummy_button.visible = false
	if dummy_plate != null:
		dummy_plate.visible = false
	_show_dummy_state(false)
	_set_combo_hint_visible(false)
	_set_input_buffer_visible(false)
	_set_frame_data_visible(false)
	_refresh_cpu_toggle()
	_refresh_p2_label()


func bind_training_dummy(label: String, callback: Callable) -> void:
	_training_ui = true
	_dummy_callback = callback
	_cpu_on = true
	if cpu_toggle != null:
		cpu_toggle.visible = false
	_show_dummy_chrome(true)
	_refresh_dummy_state(label)
	_set_combo_hint_visible(true)
	_refresh_combo_hint(true)
	_reset_input_buffer_strip()
	_set_input_buffer_visible(true)
	_refresh_input_buffer_strip(true)
	_set_frame_data_visible(true)
	_refresh_frame_data(true)
	_refresh_p2_label()
	_refresh_wins()


func bind_combo_fighter(fighter: FighterController) -> void:
	## Training-only: watch P1 current_move for phone-readable input cues.
	_combo_fighter = fighter
	if _training_ui:
		_set_combo_hint_visible(true)
		_refresh_combo_hint(true)
		_refresh_frame_data(true)


func set_dummy_label(label: String) -> void:
	_refresh_dummy_state(label)


func _show_dummy_chrome(is_visible: bool) -> void:
	if dummy_plate != null:
		dummy_plate.visible = is_visible
	if dummy_button != null:
		dummy_button.visible = is_visible
	_show_dummy_state(is_visible)


func _show_dummy_state(is_visible: bool) -> void:
	if dummy_state_plate != null:
		dummy_state_plate.visible = is_visible


func _apply_dummy_button_chrome() -> void:
	## Quiet plate + teal cycle CTA under the STATE plate.
	HudStyle.apply_dummy_plate(dummy_plate)
	HudStyle.apply_dummy_cta(dummy_button)
	if dummy_button != null:
		dummy_button.text = TrainingDummy.hud_button_text(MatchSetup.dummy_mode)
		dummy_button.tooltip_text = "Tap to cycle practice dummy mode"


func _refresh_dummy_state(_label: String = "") -> void:
	## Large STATE name + short kid status; CTA stays TAP TO CYCLE.
	_apply_dummy_button_chrome()
	HudStyle.apply_dummy_state_plate(dummy_state_plate)
	HudStyle.apply_dummy_state(dummy_state_label)
	HudStyle.apply_dummy_state_sub(dummy_state_sub)
	var mode: StringName = MatchSetup.dummy_mode
	if dummy_state_label != null:
		dummy_state_label.text = TrainingDummy.hud_label_for(mode)
	if dummy_state_sub != null:
		dummy_state_sub.text = TrainingDummy.hud_state_detail(mode)
	_show_dummy_state(_training_ui)


func _unhandled_input(event: InputEvent) -> void:
	if MatchDirector.phase != MatchDirector.MatchPhase.MATCH_END:
		return
	if event.is_action_pressed("ui_accept"):
		_on_rematch_pressed()
		get_viewport().set_input_as_handled()
	elif event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_R:
		_on_rematch_pressed()
		get_viewport().set_input_as_handled()


func _on_p1_health(current: float, maximum: float) -> void:
	p1_bar.max_value = maximum
	p1_bar.value = current
	_refresh_health_bar_danger(p1_bar, current, maximum, HudStyle.P1_FILL)


func _on_p2_health(current: float, maximum: float) -> void:
	p2_bar.max_value = maximum
	p2_bar.value = current
	_refresh_health_bar_danger(p2_bar, current, maximum, HudStyle.P2_FILL)


func _refresh_health_bar_danger(
	bar: ProgressBar,
	current: float,
	maximum: float,
	safe_fill: Color
) -> void:
	## Soft coral fill on the low-HP edge — presentation only, no combat change.
	if bar == null:
		return
	var fill := HudStyle.DANGER_FILL if HudStyle.is_danger_hp(current, maximum) else safe_fill
	HudStyle.apply_health_bar(bar, fill)


func _on_timer_changed(seconds_left: int) -> void:
	if MatchDirector.training_mode:
		timer_label.text = "∞"
	else:
		timer_label.text = "%02d" % seconds_left
	# Urgency tint under 10s for phone glanceability (digits + quiet plate).
	var urgent := not MatchDirector.training_mode and seconds_left <= 10
	HudStyle.apply_timer_label(timer_label, urgent)
	HudStyle.apply_timer_plate(timer_plate, urgent)


func _on_round_started(round_index: int) -> void:
	_hide_results()
	_hide_stun_cue()
	_reset_combo_counter()
	if MatchDirector.training_mode:
		_show_banner("PRACTICE", &"round", 50)
	else:
		# Full ROUND START words — kid glanceable on phones.
		_show_banner("ROUND %d START" % (round_index + 1), &"round", 50)
	_show_load_tip()
	_refresh_wins()
	if sfx != null:
		sfx.play_banner(&"round_start")


func _physics_process(delta: float) -> void:
	# Ease shout scale/plate back to rest for phone glanceability.
	if banner != null and banner.scale != Vector2.ONE:
		banner.scale = banner.scale.lerp(Vector2.ONE, 0.22)
	if banner_plate != null and banner_plate.scale != Vector2.ONE:
		banner_plate.scale = banner_plate.scale.lerp(Vector2.ONE, 0.22)
	if banner != null and banner.modulate != Color.WHITE:
		banner.modulate = banner.modulate.lerp(Color.WHITE, 0.28)
	if _training_ui:
		_refresh_combo_hint(false)
		_refresh_input_buffer_strip(false)
		_refresh_frame_data(false)
		_tick_frame_live_line()
	_tick_break_cue()
	_tick_throw_cue()
	_tick_wall_cue()
	_tick_air_cue()
	_tick_danger_cue()
	_tick_wake_cue()
	_tick_side_cue()
	_tick_crouch_cue()
	_tick_jump_cue()
	_tick_kd_cue()
	_tick_combo_counter()
	_tick_combo_count_flash(delta)
	_tick_stun_cue()
	if _banner_ticks <= 0:
		return
	_banner_ticks -= 1
	if _banner_ticks == 25 and MatchDirector.phase != MatchDirector.MatchPhase.MATCH_END:
		# Hide tip so FIGHT! shout stays the only center glance.
		_hide_load_tip()
		_show_banner("FIGHT!", &"fight", 25)
		if sfx != null:
			sfx.play_banner(&"fight")
	elif _banner_ticks == 0 and MatchDirector.phase == MatchDirector.MatchPhase.FIGHTING:
		_clear_banner()


func _set_combo_hint_visible(show_hint: bool) -> void:
	if combo_hint_plate != null:
		combo_hint_plate.visible = show_hint
	if combo_hint_label != null:
		combo_hint_label.visible = show_hint
	if combo_hint_sub != null:
		combo_hint_sub.visible = show_hint


func _set_input_buffer_visible(show_strip: bool) -> void:
	if input_buffer_plate != null:
		input_buffer_plate.visible = show_strip
	if input_buffer_label != null and not show_strip:
		input_buffer_label.text = ""


func _set_frame_data_visible(show_strip: bool) -> void:
	if frame_data_plate != null:
		frame_data_plate.visible = show_strip
	if not show_strip:
		_frame_data_key = ""
		_frame_live_ticks = 0
		_frame_live_line = ""
		if frame_data_label != null:
			frame_data_label.text = ""
		if frame_data_sub != null:
			frame_data_sub.text = ""


func _refresh_frame_data(force: bool = false) -> void:
	## Training-only S·A·R + HIT/BLK advantage for the current P1 move.
	if not _training_ui or frame_data_label == null:
		return
	var move: MoveDef = null
	if _combo_fighter != null:
		move = _combo_fighter.current_move
	var key := ""
	if move != null:
		key = "%s|%d|%d|%d" % [String(move.move_id), move.startup, move.active, move.recovery]
	if not force and key == _frame_data_key and _frame_live_ticks <= 0:
		return
	_frame_data_key = key
	frame_data_label.text = HudStyle.format_frame_data_primary(move)
	HudStyle.apply_frame_data_label(frame_data_label)
	if frame_data_sub != null:
		if _frame_live_ticks > 0 and not _frame_live_line.is_empty():
			frame_data_sub.text = _frame_live_line
		else:
			frame_data_sub.text = HudStyle.format_frame_data_advantage(move)
		HudStyle.apply_frame_data_sub(frame_data_sub)
	HudStyle.apply_frame_data_plate(frame_data_plate)
	_set_frame_data_visible(true)


func _note_frame_data_connect(attacker_slot: int, blocked: bool) -> void:
	## Live LAST +/− after a training connect — stun vs frames left on the move.
	if not _training_ui:
		return
	var attacker: FighterController = _p1_fighter if attacker_slot == 0 else _p2_fighter
	if attacker == null or attacker.current_move == null:
		return
	var move: MoveDef = attacker.current_move
	var stun := move.blockstun if blocked else move.hitstun
	var frames_left := maxi(0, move.total_frames() - attacker.move_frame)
	var adv := stun - frames_left
	_frame_live_line = HudStyle.format_live_frame_advantage(adv, blocked)
	_frame_live_ticks = 90
	_refresh_frame_data(true)


func _tick_frame_live_line() -> void:
	if _frame_live_ticks <= 0:
		return
	_frame_live_ticks -= 1
	if _frame_live_ticks <= 0:
		_frame_live_line = ""
		_refresh_frame_data(true)


func _reset_input_buffer_strip() -> void:
	_input_cmd_hist = PackedStringArray()
	_input_prev_frame = {}


func _refresh_input_buffer_strip(force: bool = false) -> void:
	## Training-only command history — rising edges from P1 InputBuffer trail.
	if not _training_ui or input_buffer_label == null:
		return
	var buf: InputBuffer = InputAdapter.get_buffer(0)
	var hist: Array = buf.history() if buf != null else []
	if not hist.is_empty():
		var curr: Dictionary = hist[hist.size() - 1]
		if force or _input_prev_frame.is_empty():
			## Seed baseline without treating held buttons as new presses.
			_input_prev_frame = curr.duplicate(true)
		else:
			var edges := HudStyle.input_edge_labels(_input_prev_frame, curr)
			for edge in edges:
				_input_cmd_hist.append(edge)
			while _input_cmd_hist.size() > HudStyle.INPUT_BUFFER_MAX_EVENTS:
				_input_cmd_hist.remove_at(0)
			_input_prev_frame = curr.duplicate(true)
	var line := HudStyle.format_input_buffer_line(_input_cmd_hist)
	input_buffer_label.text = line
	HudStyle.apply_input_buffer_label(input_buffer_label)
	HudStyle.apply_input_buffer_plate(input_buffer_plate)
	_set_input_buffer_visible(true)


func _refresh_combo_hint(force: bool = false) -> void:
	if not _training_ui or combo_hint_label == null:
		return
	var move: MoveDef = null
	if _combo_fighter != null:
		move = _combo_fighter.current_move
	var primary := ComboHint.primary_line(move)
	var secondary := ComboHint.secondary_line(move)
	var key := "%s|%s" % [primary, secondary]
	if not force and key == _combo_hint_key:
		return
	_combo_hint_key = key
	combo_hint_label.text = primary
	HudStyle.apply_combo_hint(combo_hint_label)
	if combo_hint_sub != null:
		combo_hint_sub.text = secondary
		combo_hint_sub.visible = secondary != ""
		if secondary != "":
			HudStyle.apply_combo_hint_sub(combo_hint_sub)
	if combo_hint_plate != null:
		HudStyle.apply_combo_hint_plate(combo_hint_plate)
		combo_hint_plate.visible = true
	combo_hint_label.visible = true


func _on_round_ended(winner_slot: int) -> void:
	_hide_load_tip()
	var reason: StringName = MatchDirector.last_round_end_reason
	if reason == &"time":
		if winner_slot == 0:
			_show_banner("TIME · P1", &"time", 0)
		elif winner_slot == 1:
			_show_banner("TIME · P2", &"time", 0)
		else:
			_show_banner("TIME!", &"time", 0)
		if sfx != null:
			sfx.play_banner(&"time")
	elif winner_slot == 0:
		_show_banner("KO · P1", &"ko", 0)
		if sfx != null:
			sfx.play_banner(&"ko")
	elif winner_slot == 1:
		_show_banner("KO · P2", &"ko", 0)
		if sfx != null:
			sfx.play_banner(&"ko")
	else:
		_show_banner("DRAW", &"draw", 0)
	_refresh_wins()


func _on_match_ended(winner_slot: int) -> void:
	_refresh_wins()
	_show_results(winner_slot)


func _on_rematch_ready() -> void:
	## CTAs appear once rematch is armed — title/score already up from match_ended.
	var training := MatchDirector.training_mode
	if results_cta_plate != null:
		HudStyle.apply_results_cta_plate(results_cta_plate)
	if rematch_button != null:
		HudStyle.apply_rematch_cta(rematch_button, training)
		rematch_button.visible = true
		rematch_button.grab_focus()
	if quit_menu_button != null:
		HudStyle.apply_quit_cta(quit_menu_button)
		quit_menu_button.visible = true
	if results_hint != null:
		results_hint.visible = true
		HudStyle.apply_results_hint(results_hint, training)


func _on_hit_connected(
	attacker_slot: int,
	defender_slot: int,
	damage: float,
	blocked: bool,
	_impact: Vector3 = Vector3.ZERO,
	is_launcher: bool = false,
	is_counter: bool = false,
	is_perfect: bool = false
) -> void:
	# Soft edge flash only when no shout is up — don't steal ROUND/FIGHT/KO.
	if banner != null and banner.text == "":
		if blocked and is_perfect:
			banner.modulate = Color(0.88, 0.98, 1.0)
		elif blocked:
			banner.modulate = Color(0.7, 0.85, 1.0)
		elif is_counter:
			banner.modulate = Color(0.7, 1.0, 0.65)
		elif is_launcher:
			banner.modulate = Color(0.86, 0.7, 1.0)
		else:
			banner.modulate = Color(1.0, 0.75, 0.55)
	_spawn_damage_pop(defender_slot, damage, blocked)
	_show_stun_cue(blocked, defender_slot, is_counter, is_launcher, is_perfect)
	_note_combo_hit(attacker_slot, blocked)
	_note_frame_data_connect(attacker_slot, blocked)
	if sfx != null:
		sfx.play_hit(blocked, clampf(damage / 120.0, 0.35, 1.25))


func _show_stun_cue(
	blocked: bool,
	_defender_slot: int = -1,
	is_counter: bool = false,
	is_launcher: bool = false,
	is_perfect: bool = false
) -> void:
	## Distinct ice BLOCK / PERFECT / warm STUN / lime COUNTER / violet LAUNCH — no glow spam.
	_stun_cue_blocked = blocked
	_stun_cue_perfect = blocked and is_perfect
	_stun_cue_counter = is_counter and not blocked
	_stun_cue_launcher = is_launcher and not blocked and not _stun_cue_counter
	_stun_cue_ticks = 40 if _stun_cue_perfect else (36 if blocked else (52 if (_stun_cue_counter or _stun_cue_launcher) else 48))
	if stun_label != null:
		if blocked and is_perfect:
			stun_label.text = "PERFECT"
			HudStyle.apply_perfect_label(stun_label)
			HudStyle.apply_perfect_plate(stun_plate)
		elif blocked:
			stun_label.text = "BLOCK"
			HudStyle.apply_stun_label(stun_label, true)
			HudStyle.apply_stun_plate(stun_plate, true)
		elif is_counter:
			stun_label.text = "COUNTER"
			HudStyle.apply_counter_label(stun_label)
			HudStyle.apply_counter_plate(stun_plate)
		elif is_launcher:
			stun_label.text = "LAUNCH"
			HudStyle.apply_launch_label(stun_label)
			HudStyle.apply_launch_plate(stun_plate)
		else:
			stun_label.text = "STUN"
			HudStyle.apply_stun_label(stun_label, false)
			HudStyle.apply_stun_plate(stun_plate, false)
	elif stun_plate != null:
		HudStyle.apply_stun_plate(stun_plate, blocked)


func _tick_stun_cue() -> void:
	if _stun_cue_ticks > 0:
		_stun_cue_ticks -= 1
		if _stun_cue_ticks <= 0 and not _fighter_in_stun():
			_hide_stun_cue()
		return
	# Hold plate while hitstun/blockstun remains after the shout window.
	if _fighter_in_stun():
		if stun_plate != null and not stun_plate.visible:
			_show_stun_cue(
				_stun_cue_blocked, -1, _stun_cue_counter, _stun_cue_launcher, _stun_cue_perfect
			)
		return
	_hide_stun_cue()


func _fighter_in_stun() -> bool:
	for f in [_p1_fighter, _p2_fighter]:
		if f == null:
			continue
		if f.stun_frames <= 0:
			continue
		if f.state == FighterController.FighterState.HITSTUN:
			_stun_cue_blocked = false
			_stun_cue_perfect = false
			return true
		if f.state == FighterController.FighterState.BLOCK:
			_stun_cue_blocked = true
			_stun_cue_counter = false
			_stun_cue_launcher = false
			return true
	return false


func _hide_stun_cue() -> void:
	_stun_cue_ticks = 0
	_stun_cue_counter = false
	_stun_cue_launcher = false
	_stun_cue_perfect = false
	if stun_plate != null:
		stun_plate.visible = false
	if stun_label != null:
		stun_label.text = ""


func _tick_break_cue() -> void:
	## Deepened BREAK plate when both fighters tech throw startup — mint, no wash.
	if _fighter_throw_break():
		_show_break_cue()
	else:
		_hide_break_cue()


func _tick_throw_cue() -> void:
	## Soft THROW plate only during grab startup — telegraph without wash.
	## Defer to BREAK when both LP+LK the mutual throw-tech window.
	if _fighter_throw_break():
		_hide_throw_cue()
		return
	if _fighter_throwing_startup():
		_show_throw_cue()
	else:
		_hide_throw_cue()


func _fighter_in_throw_startup(f: FighterController) -> bool:
	if f == null:
		return false
	if f.state != FighterController.FighterState.THROW:
		return false
	var move: MoveDef = f.current_move
	if move == null or not move.is_throw:
		return false
	return f.move_frame < move.startup


func _fighter_throwing_startup() -> bool:
	for f in [_p1_fighter, _p2_fighter]:
		if _fighter_in_throw_startup(f):
			return true
	return false


func _fighter_throw_break() -> bool:
	## Presentation-only: both fighters in throw startup = throw-tech cue.
	return _fighter_in_throw_startup(_p1_fighter) and _fighter_in_throw_startup(_p2_fighter)


func _show_throw_cue() -> void:
	if _throw_cue_visible:
		return
	_throw_cue_visible = true
	if throw_label != null:
		throw_label.text = "THROW"
		HudStyle.apply_throw_label(throw_label)
	HudStyle.apply_throw_plate(throw_plate)


func _hide_throw_cue() -> void:
	_throw_cue_visible = false
	if throw_plate != null:
		throw_plate.visible = false
	if throw_label != null:
		throw_label.text = ""


func _show_break_cue() -> void:
	if _break_cue_visible:
		return
	_break_cue_visible = true
	_hide_throw_cue()
	if break_label != null:
		break_label.text = "BREAK"
		HudStyle.apply_throw_break_label(break_label)
	HudStyle.apply_throw_break_plate(break_plate)


func _hide_break_cue() -> void:
	_break_cue_visible = false
	if break_plate != null:
		break_plate.visible = false
	if break_label != null:
		break_label.text = ""


func _tick_wall_cue() -> void:
	## Soft WALL plate when a body splatters the graybox edge in hitstun/KD.
	if _fighter_wall_splat():
		_show_wall_cue()
	else:
		_hide_wall_cue()


func _fighter_wall_splat() -> bool:
	for f in [_p1_fighter, _p2_fighter]:
		if f == null:
			continue
		if f.state != FighterController.FighterState.HITSTUN \
				and f.state != FighterController.FighterState.KNOCKDOWN:
			continue
		if f.is_on_wall() or HudStyle.near_wall_edge(f.global_position.x):
			return true
	return false


func _show_wall_cue() -> void:
	if _wall_cue_visible:
		return
	_wall_cue_visible = true
	# Prefer WALL over throw / break / danger / wake / side / crouch / jump / kd telegraph if both somehow overlap.
	_hide_throw_cue()
	_hide_break_cue()
	_hide_danger_cue()
	_hide_wake_cue()
	_hide_side_cue()
	_hide_crouch_cue()
	_hide_jump_cue()
	_hide_kd_cue()
	if wall_label != null:
		wall_label.text = "WALL"
		HudStyle.apply_wall_label(wall_label)
	HudStyle.apply_wall_plate(wall_plate)


func _hide_wall_cue() -> void:
	_wall_cue_visible = false
	if wall_plate != null:
		wall_plate.visible = false
	if wall_label != null:
		wall_label.text = ""


func _tick_air_cue() -> void:
	## Soft AIR plate for juggle height — defer to WALL when both apply.
	if _fighter_wall_splat():
		_hide_air_cue()
		return
	if _fighter_juggle_airborne():
		_show_air_cue()
	else:
		_hide_air_cue()


func _fighter_juggle_airborne() -> bool:
	for f in [_p1_fighter, _p2_fighter]:
		if f == null:
			continue
		if f.state != FighterController.FighterState.HITSTUN \
				and f.state != FighterController.FighterState.JUMP:
			continue
		if f.is_on_floor():
			continue
		if HudStyle.is_juggle_height(f.global_position.y):
			return true
	return false


func _show_air_cue() -> void:
	if _air_cue_visible:
		return
	_air_cue_visible = true
	_hide_throw_cue()
	_hide_break_cue()
	_hide_danger_cue()
	_hide_wake_cue()
	_hide_side_cue()
	_hide_crouch_cue()
	_hide_jump_cue()
	_hide_kd_cue()
	if air_label != null:
		air_label.text = "AIR"
		HudStyle.apply_juggle_label(air_label)
	HudStyle.apply_juggle_plate(air_plate)


func _hide_air_cue() -> void:
	_air_cue_visible = false
	if air_plate != null:
		air_plate.visible = false
	if air_label != null:
		air_label.text = ""


func _tick_danger_cue() -> void:
	## Soft DANGER plate on low-HP edge — defer to WALL / BREAK / THROW / AIR / WAKE / SIDE / DUCK / JUMP / DOWN moments.
	if _fighter_wall_splat() or _fighter_throw_break() or _fighter_throwing_startup() \
			or _fighter_juggle_airborne() or _fighter_wakeup() or _fighter_sidestep() \
			or _fighter_crouch() or _fighter_jumping() or _fighter_knockdown():
		_hide_danger_cue()
		return
	if _fighter_danger_hp():
		_show_danger_cue()
	else:
		_hide_danger_cue()


func _fighter_danger_hp() -> bool:
	for f in [_p1_fighter, _p2_fighter]:
		if f == null:
			continue
		if HudStyle.is_danger_hp(f.health, f.get_max_health()):
			return true
	return false


func _show_danger_cue() -> void:
	if _danger_cue_visible:
		return
	_danger_cue_visible = true
	if danger_label != null:
		danger_label.text = "DANGER"
		HudStyle.apply_danger_label(danger_label)
	HudStyle.apply_danger_plate(danger_plate)


func _tick_wake_cue() -> void:
	## Soft WAKE plate during getup — defer to WALL / BREAK / THROW / AIR moments.
	if _fighter_wall_splat() or _fighter_throw_break() or _fighter_throwing_startup() \
			or _fighter_juggle_airborne():
		_hide_wake_cue()
		return
	if _fighter_wakeup():
		_show_wake_cue()
	else:
		_hide_wake_cue()


func _fighter_wakeup() -> bool:
	for f in [_p1_fighter, _p2_fighter]:
		if f == null:
			continue
		if f.state == FighterController.FighterState.WAKEUP:
			return true
	return false


func _show_wake_cue() -> void:
	if _wake_cue_visible:
		return
	_wake_cue_visible = true
	_hide_danger_cue()
	_hide_side_cue()
	_hide_crouch_cue()
	_hide_jump_cue()
	_hide_kd_cue()
	if wake_label != null:
		wake_label.text = "WAKE"
		HudStyle.apply_wake_label(wake_label)
	HudStyle.apply_wake_plate(wake_plate)


func _hide_wake_cue() -> void:
	_wake_cue_visible = false
	if wake_plate != null:
		wake_plate.visible = false
	if wake_label != null:
		wake_label.text = ""


func _tick_side_cue() -> void:
	## Soft SIDE plate during dash / lateral dodge — defer to WALL / BREAK / THROW / AIR / WAKE / DOWN.
	if _fighter_wall_splat() or _fighter_throw_break() or _fighter_throwing_startup() \
			or _fighter_juggle_airborne() or _fighter_wakeup() or _fighter_knockdown():
		_hide_side_cue()
		return
	if _fighter_sidestep():
		_show_side_cue()
	else:
		_hide_side_cue()


func _fighter_sidestep() -> bool:
	for f in [_p1_fighter, _p2_fighter]:
		if f == null:
			continue
		if f.state == FighterController.FighterState.DASH:
			return true
	return false


func _show_side_cue() -> void:
	if _side_cue_visible:
		return
	_side_cue_visible = true
	_hide_danger_cue()
	_hide_crouch_cue()
	_hide_jump_cue()
	_hide_kd_cue()
	if side_label != null:
		side_label.text = "SIDE"
		HudStyle.apply_side_label(side_label)
	HudStyle.apply_side_plate(side_plate)


func _hide_side_cue() -> void:
	_side_cue_visible = false
	if side_plate != null:
		side_plate.visible = false
	if side_label != null:
		side_label.text = ""


func _tick_crouch_cue() -> void:
	## Soft DUCK plate while holding down on ground — defer to WALL / BREAK / THROW / AIR / WAKE / SIDE / JUMP / DOWN.
	if _fighter_wall_splat() or _fighter_throw_break() or _fighter_throwing_startup() \
			or _fighter_juggle_airborne() or _fighter_wakeup() or _fighter_sidestep() \
			or _fighter_jumping() or _fighter_knockdown():
		_hide_crouch_cue()
		return
	if _fighter_crouch():
		_show_crouch_cue()
	else:
		_hide_crouch_cue()


func _fighter_crouch() -> bool:
	for f in [_p1_fighter, _p2_fighter]:
		if f == null:
			continue
		if f.is_presentation_crouch():
			return true
	return false


func _tick_jump_cue() -> void:
	## Soft JUMP plate for voluntary hop — defer to WALL / BREAK / THROW / AIR / WAKE / SIDE / DUCK / DOWN.
	## AIR owns juggle-height airborne (incl. high JUMP); JUMP covers lower hop band.
	if _fighter_wall_splat() or _fighter_throw_break() or _fighter_throwing_startup() \
			or _fighter_juggle_airborne() or _fighter_wakeup() or _fighter_sidestep() \
			or _fighter_crouch() or _fighter_knockdown():
		_hide_jump_cue()
		return
	if _fighter_jumping():
		_show_jump_cue()
	else:
		_hide_jump_cue()


func _fighter_jumping() -> bool:
	for f in [_p1_fighter, _p2_fighter]:
		if f == null:
			continue
		if f.state == FighterController.FighterState.JUMP:
			return true
	return false


func _show_crouch_cue() -> void:
	if _crouch_cue_visible:
		return
	_crouch_cue_visible = true
	_hide_danger_cue()
	_hide_jump_cue()
	_hide_kd_cue()
	if crouch_label != null:
		crouch_label.text = "DUCK"
		HudStyle.apply_crouch_label(crouch_label)
	HudStyle.apply_crouch_plate(crouch_plate)


func _hide_crouch_cue() -> void:
	_crouch_cue_visible = false
	if crouch_plate != null:
		crouch_plate.visible = false
	if crouch_label != null:
		crouch_label.text = ""


func _show_jump_cue() -> void:
	if _jump_cue_visible:
		return
	_jump_cue_visible = true
	_hide_danger_cue()
	_hide_crouch_cue()
	_hide_kd_cue()
	if jump_label != null:
		jump_label.text = "JUMP"
		HudStyle.apply_jump_label(jump_label)
	HudStyle.apply_jump_plate(jump_plate)


func _hide_jump_cue() -> void:
	_jump_cue_visible = false
	if jump_plate != null:
		jump_plate.visible = false
	if jump_label != null:
		jump_label.text = ""


func _tick_kd_cue() -> void:
	## Soft DOWN plate during knockdown — defer to WALL (splat owns the edge moment).
	if _fighter_wall_splat():
		_hide_kd_cue()
		return
	if _fighter_knockdown():
		_show_kd_cue()
	else:
		_hide_kd_cue()


func _fighter_knockdown() -> bool:
	for f in [_p1_fighter, _p2_fighter]:
		if f == null:
			continue
		if f.state == FighterController.FighterState.KNOCKDOWN:
			return true
	return false


func _show_kd_cue() -> void:
	if _kd_cue_visible:
		return
	_kd_cue_visible = true
	_hide_danger_cue()
	_hide_crouch_cue()
	_hide_side_cue()
	_hide_jump_cue()
	if kd_label != null:
		kd_label.text = "DOWN"
		HudStyle.apply_kd_label(kd_label)
	HudStyle.apply_kd_plate(kd_plate)


func _hide_kd_cue() -> void:
	_kd_cue_visible = false
	if kd_plate != null:
		kd_plate.visible = false
	if kd_label != null:
		kd_label.text = ""


func _note_combo_hit(attacker_slot: int, blocked: bool) -> void:
	## Kid-readable HIT counter — blocks break the string; same attacker stacks.
	if blocked:
		_reset_combo_counter()
		return
	if attacker_slot == _combo_attacker_slot and _combo_hits > 0:
		_combo_hits += 1
	else:
		_combo_attacker_slot = attacker_slot
		_combo_hits = 1
	_combo_hold_ticks = 90
	_refresh_combo_counter()


func _tick_combo_counter() -> void:
	if _combo_hits <= 0:
		return
	if _combo_defender_in_string():
		_combo_hold_ticks = maxi(_combo_hold_ticks, 24)
		return
	if _combo_hold_ticks > 0:
		_combo_hold_ticks -= 1
		if _combo_hold_ticks <= 0:
			_reset_combo_counter()


func _combo_defender_in_string() -> bool:
	## Keep the count while the last defender is still in hitstun / air juggle.
	var defender: FighterController = null
	if _combo_attacker_slot == 0:
		defender = _p2_fighter
	elif _combo_attacker_slot == 1:
		defender = _p1_fighter
	if defender == null:
		return false
	if defender.state == FighterController.FighterState.HITSTUN:
		return true
	if defender.state == FighterController.FighterState.JUMP and not defender.is_on_floor():
		return true
	return false


func _refresh_combo_counter() -> void:
	var text := HudStyle.format_combo_count(_combo_hits)
	if text == "":
		_hide_combo_counter()
		return
	if combo_label != null:
		combo_label.text = text
		HudStyle.apply_combo_count_label(combo_label)
	HudStyle.apply_combo_count_plate(combo_plate)
	_trigger_combo_count_flash()


func _trigger_combo_count_flash() -> void:
	## Soft amber HIT-count flash — phone glance on each tick, α ≤ ~0.34.
	_combo_flash_alpha = HudStyle.combo_count_flash_alpha()
	_combo_flash_hold = HudStyle.COMBO_COUNT_FLASH_HOLD
	_apply_combo_count_flash_visual()


func _tick_combo_count_flash(delta: float) -> void:
	if _combo_flash_alpha <= 0.001 and _combo_flash_hold <= 0.0:
		return
	if _combo_flash_hold > 0.0:
		_combo_flash_hold = maxf(0.0, _combo_flash_hold - delta)
	else:
		_combo_flash_alpha = lerpf(_combo_flash_alpha, 0.0, HudStyle.COMBO_COUNT_FLASH_DECAY)
		if _combo_flash_alpha < 0.01:
			_combo_flash_alpha = 0.0
	_apply_combo_count_flash_visual()


func _apply_combo_count_flash_visual() -> void:
	## Local soft amber wash on the HIT counter — no full-screen wash.
	var a := minf(_combo_flash_alpha, HudStyle.COMBO_COUNT_FLASH_ALPHA_MAX)
	a = minf(a, 0.34)
	var boost := Color(1.12, 1.06, 0.88, 1.0)
	var tint := Color.WHITE.lerp(boost, a / 0.34) if a > 0.0 else Color.WHITE
	if combo_plate != null and combo_plate.visible:
		combo_plate.modulate = tint
	if combo_label != null and combo_plate != null and combo_plate.visible:
		combo_label.modulate = tint


func _hide_combo_counter() -> void:
	_combo_flash_hold = 0.0
	_combo_flash_alpha = 0.0
	if combo_plate != null:
		combo_plate.modulate = Color.WHITE
		combo_plate.visible = false
	if combo_label != null:
		combo_label.modulate = Color.WHITE
		combo_label.text = ""


func _reset_combo_counter() -> void:
	_combo_hits = 0
	_combo_attacker_slot = -1
	_combo_hold_ticks = 0
	_hide_combo_counter()


func _hide_danger_cue() -> void:
	_danger_cue_visible = false
	if danger_plate != null:
		danger_plate.visible = false
	if danger_label != null:
		danger_label.text = ""


func _show_banner(text: String, kind: StringName, ticks: int) -> void:
	_banner_kind = kind
	_banner_ticks = ticks
	if banner == null:
		return
	banner.text = text
	HudStyle.apply_banner(banner, kind)
	banner.modulate = Color(1.18, 1.18, 1.12, 1.0)
	var punch := HudStyle.BANNER_SCALE_PUNCH
	banner.scale = Vector2(punch, punch)
	if banner_plate != null:
		HudStyle.apply_banner_plate(banner_plate, kind)
		banner_plate.scale = Vector2(1.22, 1.22)
		banner_plate.visible = text != ""


func _clear_banner() -> void:
	_banner_ticks = 0
	if banner != null:
		banner.text = ""
		banner.scale = Vector2.ONE
		banner.modulate = Color.WHITE
	_hide_banner_plate()
	_hide_load_tip()


func _show_load_tip() -> void:
	## Quiet tip under ROUND START / PRACTICE — kid phone glance, no clutter.
	if load_tip == null or load_tip_plate == null:
		return
	var tips := _PRACTICE_START_TIPS if _training_ui else _MATCH_START_TIPS
	if tips.is_empty():
		_hide_load_tip()
		return
	load_tip.text = tips[_load_tip_index % tips.size()]
	_load_tip_index = (_load_tip_index + 1) % tips.size()
	HudStyle.apply_load_tip_plate(load_tip_plate)
	HudStyle.apply_load_tip(load_tip)
	load_tip_plate.visible = true


func _hide_load_tip() -> void:
	if load_tip_plate != null:
		load_tip_plate.visible = false


func _hide_banner_plate() -> void:
	if banner_plate == null:
		return
	var c := HudStyle.BANNER_PLATE
	banner_plate.color = Color(c.r, c.g, c.b, 0.0)
	banner_plate.scale = Vector2.ONE
	banner_plate.visible = false


func _spawn_damage_pop(defender_slot: int, damage: float, blocked: bool) -> void:
	var bar: ProgressBar = p1_bar if defender_slot == 0 else p2_bar
	if bar == null:
		return
	var center := bar.get_global_rect().get_center()
	var local := center - global_position + Vector2(-40, 8)
	DamagePop.spawn(self, local, damage, blocked)


func _on_pause_pressed() -> void:
	if _pause_callback.is_valid():
		_pause_callback.call()
	if sfx != null:
		sfx.play_ui(&"toggle")


func _show_results(winner_slot: int) -> void:
	## One plate: win title + quiet name/quote + score. CTAs unlock on rematch_ready.
	_clear_banner()
	_hide_stun_cue()
	_hide_throw_cue()
	_hide_break_cue()
	_hide_wall_cue()
	_hide_air_cue()
	_hide_danger_cue()
	_hide_wake_cue()
	_hide_side_cue()
	_hide_crouch_cue()
	_hide_jump_cue()
	_hide_kd_cue()
	_result_kind = &"win"
	var title := "MATCH OVER"
	if winner_slot == 0:
		title = "P1 WINS!"
		_result_kind = &"win"
	elif winner_slot == 1:
		title = "P2 WINS!"
		_result_kind = &"win"
	else:
		title = "DRAW"
		_result_kind = &"draw"
	if results_overlay != null:
		results_overlay.visible = true
		results_overlay.mouse_filter = Control.MOUSE_FILTER_STOP
	HudStyle.apply_results_scrim(results_scrim)
	HudStyle.apply_results_plate(results_plate)
	if results_title != null:
		results_title.text = title
		HudStyle.apply_results_title(results_title, _result_kind)
		results_title.modulate = Color(1.12, 1.12, 1.08, 1.0)
	_show_results_nameplate(winner_slot)
	if results_score != null:
		results_score.text = "%d  —  %d" % [MatchDirector.p1_wins, MatchDirector.p2_wins]
		HudStyle.apply_results_score(results_score)
	var training := MatchDirector.training_mode
	if results_cta_plate != null:
		results_cta_plate.visible = false
		HudStyle.apply_results_cta_plate(results_cta_plate)
		results_cta_plate.visible = false
	if results_hint != null:
		results_hint.visible = false
		HudStyle.apply_results_hint(results_hint, training)
	if rematch_button != null:
		rematch_button.visible = false
		HudStyle.apply_rematch_cta(rematch_button, training)
	if quit_menu_button != null:
		quit_menu_button.visible = false
		HudStyle.apply_quit_cta(quit_menu_button)
	if sfx != null:
		sfx.play_banner(&"win" if _result_kind == &"win" else &"draw")


func _show_results_nameplate(winner_slot: int) -> void:
	## Quiet winner name + Circuit win quote — kid phone glance, no clutter.
	HudStyle.apply_results_name_plate(results_name_plate)
	HudStyle.apply_results_name(results_name)
	HudStyle.apply_results_quote(results_quote)
	var name_text := WinQuote.FALLBACK_NAME
	var quote_text := WinQuote.FALLBACK_QUOTE
	if winner_slot == 0:
		name_text = WinQuote.nameplate_for(MatchSetup.p1_character)
		quote_text = WinQuote.quote_for(MatchSetup.p1_character)
	elif winner_slot == 1:
		name_text = WinQuote.nameplate_for(MatchSetup.p2_character)
		quote_text = WinQuote.quote_for(MatchSetup.p2_character)
	else:
		name_text = WinQuote.draw_nameplate()
		quote_text = WinQuote.draw_quote()
	if results_name != null:
		results_name.text = name_text
	if results_quote != null:
		results_quote.text = quote_text
	if results_name_plate != null:
		results_name_plate.visible = true


func _hide_results_nameplate() -> void:
	if results_name_plate != null:
		results_name_plate.visible = false


func _hide_results() -> void:
	if results_overlay != null:
		results_overlay.visible = false
		results_overlay.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if results_cta_plate != null:
		results_cta_plate.visible = false
	if rematch_button != null:
		rematch_button.visible = false
	if quit_menu_button != null:
		quit_menu_button.visible = false
	if results_hint != null:
		results_hint.visible = false
	_hide_results_nameplate()
	if results_title != null:
		results_title.modulate = Color.WHITE


func _on_rematch_pressed() -> void:
	_hide_results()
	_clear_banner()
	if sfx != null:
		sfx.play_ui(&"rematch")
	MatchDirector.rematch()


func _on_quit_menu_pressed() -> void:
	_hide_results()
	get_tree().paused = false
	MatchDirector.set_match_paused(false)
	MatchDirector.abort_to_idle()
	InputAdapter.clear_virtual(0)
	InputAdapter.clear_virtual(1)
	InputAdapter.set_device_muted(1, false)
	if sfx != null:
		sfx.play_ui(&"toggle")
	if menu_scene == null:
		push_error("MatchHUD: missing main_menu.tscn")
		return
	get_tree().change_scene_to_packed(menu_scene)


func _on_cpu_toggle_pressed() -> void:
	_cpu_on = not _cpu_on
	if _cpu_callback.is_valid():
		_cpu_callback.call(_cpu_on)
	_refresh_cpu_toggle()
	_refresh_p2_label()
	if sfx != null:
		sfx.play_ui(&"toggle")


func _refresh_cpu_toggle() -> void:
	if cpu_toggle == null:
		return
	cpu_toggle.text = "CPU: ON" if _cpu_on else "CPU: OFF"


func _refresh_p2_label() -> void:
	if _training_ui:
		p2_name.text = "%s · Dummy" % _p2_base_name
	elif _cpu_on:
		p2_name.text = "%s (CPU)" % _p2_base_name
	else:
		p2_name.text = _p2_base_name


func _on_dummy_pressed() -> void:
	if _dummy_callback.is_valid():
		_dummy_callback.call()
	if sfx != null:
		sfx.play_ui(&"dummy_cycle")


func _refresh_wins() -> void:
	HudStyle.apply_round_plate(round_plate)
	if MatchDirector.training_mode:
		round_label.text = "TRAINING"
		HudStyle.apply_training_round(round_label)
	else:
		# Kid-readable ●/○ pips under the clock — filled = round wins.
		var needed := MatchDirector.rounds_to_win
		var p1 := HudStyle.format_win_pips(MatchDirector.p1_wins, needed)
		var p2 := HudStyle.format_win_pips(MatchDirector.p2_wins, needed)
		round_label.text = "%s  —  %s" % [p1, p2]
		HudStyle.apply_round_label(round_label)
