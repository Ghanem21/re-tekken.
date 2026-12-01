## Match Director — round flow, timers, win conditions, stage hazard hooks.
##
## Autoload. Owns match lifecycle; does not own move scripts or netcode.
## Future IMatchSession (local now; rollback/lockstep later) sits beside this
## node — never inside CharacterDef / MoveDef data.
extends Node

signal round_started(round_index: int)
signal round_ended(winner_slot: int)
signal match_ended(winner_slot: int)
signal tick_advanced(tick: int)
signal timer_changed(seconds_left: int)
## impact_point / is_launcher / is_counter / is_perfect optional for presentation listeners.
signal hit_connected(
	attacker_slot: int,
	defender_slot: int,
	damage: float,
	blocked: bool,
	impact_point: Vector3,
	is_launcher: bool,
	is_counter: bool,
	is_perfect: bool
)
signal rematch_ready()

enum MatchPhase { IDLE, INTRO, FIGHTING, ROUND_END, MATCH_END }

const ROUND_TIME_SECONDS: int = 99
const ROUND_END_DELAY_TICKS: int = 90
const INTRO_DELAY_TICKS: int = 45
## Fallback if HitFeel unavailable — prefer HitFeel.hitstop_ticks.
const HITSTOP_TICKS: int = 5
const P1_SPAWN := Vector3(-2.5, 0.0, 0.0)
const P2_SPAWN := Vector3(2.5, 0.0, 0.0)

## Logical tick counter for the active match (resets on match start).
var tick: int = 0

## Accumulator for fixed-rate sim (see FixedTick).
var _sim_accum: float = 0.0

var phase: MatchPhase = MatchPhase.IDLE
var round_index: int = 0
var rounds_to_win: int = 2
var p1_wins: int = 0
var p2_wins: int = 0
var round_ticks_left: int = ROUND_TIME_SECONDS * FixedTick.FIXED_TICK_HZ
var _phase_delay: int = 0
var _hitstop_left: int = 0
var _pending_round_winner: int = -1
## Last round end reason for HUD callouts: &"ko" | &"time".
var last_round_end_reason: StringName = &"ko"

## Bound fighters (slot 0 = P1, slot 1 = P2). Set by versus / training scenes.
var fighters: Array = []
## Training: infinite timer + KO resets positions/health instead of match end.
var training_mode: bool = false
## Soft pause from PauseMenu — freezes sim even with PROCESS_MODE_ALWAYS.
var match_paused: bool = false


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS


func _physics_process(delta: float) -> void:
	if match_paused or phase == MatchPhase.IDLE:
		return
	_sim_accum += delta
	while _sim_accum >= FixedTick.FIXED_DELTA:
		_sim_accum -= FixedTick.FIXED_DELTA
		_advance_tick()


func set_match_paused(is_paused: bool) -> void:
	match_paused = is_paused
	if is_paused:
		_set_fighters_input(false)
	elif phase == MatchPhase.FIGHTING:
		_set_fighters_input(true)


func abort_to_idle() -> void:
	## Leave match without rematch — used by pause Quit to Menu.
	match_paused = false
	phase = MatchPhase.IDLE
	_sim_accum = 0.0
	_hitstop_left = 0
	_phase_delay = 0
	_set_fighters_input(false)
	fighters = []


func start_match(fighter_nodes: Array) -> void:
	fighters = fighter_nodes
	training_mode = MatchSetup.is_training()
	match_paused = false
	round_index = 0
	p1_wins = 0
	p2_wins = 0
	tick = 0
	_sim_accum = 0.0
	_hitstop_left = 0
	_wire_opponents()
	_begin_intro_round()


func rematch() -> void:
	if fighters.is_empty():
		return
	start_match(fighters)


func get_seconds_left() -> int:
	return maxi(0, int(ceil(float(round_ticks_left) / float(FixedTick.FIXED_TICK_HZ))))


func _wire_opponents() -> void:
	if fighters.size() < 2:
		return
	var a: FighterController = fighters[0]
	var b: FighterController = fighters[1]
	if a != null and b != null:
		a.opponent = b
		b.opponent = a
		a.player_slot = 0
		b.player_slot = 1


func _begin_intro_round() -> void:
	phase = MatchPhase.INTRO
	_phase_delay = INTRO_DELAY_TICKS
	_reset_fighters_for_round()
	_set_fighters_input(false)
	round_ticks_left = ROUND_TIME_SECONDS * FixedTick.FIXED_TICK_HZ
	timer_changed.emit(get_seconds_left())
	round_started.emit(round_index)


func _start_fighting() -> void:
	phase = MatchPhase.FIGHTING
	_set_fighters_input(true)


func _reset_fighters_for_round() -> void:
	if fighters.size() < 2:
		return
	var p1: FighterController = fighters[0]
	var p2: FighterController = fighters[1]
	if p1 != null:
		p1.reset_for_round(P1_SPAWN, 1.0)
	if p2 != null:
		p2.reset_for_round(P2_SPAWN, -1.0)


func _set_fighters_input(enabled: bool) -> void:
	for fighter in fighters:
		if fighter != null:
			fighter.input_enabled = enabled


func _advance_tick() -> void:
	tick += 1

	match phase:
		MatchPhase.INTRO:
			_phase_delay -= 1
			if _phase_delay <= 0:
				_start_fighting()
		MatchPhase.FIGHTING:
			_tick_fight()
		MatchPhase.ROUND_END:
			_phase_delay -= 1
			_set_fighters_input(false)
			if _phase_delay <= 0:
				_after_round_end()
		MatchPhase.MATCH_END:
			_set_fighters_input(false)
		_:
			pass

	tick_advanced.emit(tick)


func _tick_fight() -> void:
	if _hitstop_left > 0:
		_hitstop_left -= 1
		return

	for fighter in fighters:
		if fighter != null and fighter.has_method("sim_tick"):
			fighter.sim_tick(tick)

	_resolve_pushboxes()
	_resolve_hits()

	for fighter in fighters:
		if fighter != null and fighter.has_method("finalize_sim_tick"):
			fighter.finalize_sim_tick()

	_tick_round_timer()
	_check_ko()


func _tick_round_timer() -> void:
	if training_mode:
		# Infinite practice clock — keep UI at full for readability.
		if round_ticks_left != ROUND_TIME_SECONDS * FixedTick.FIXED_TICK_HZ:
			round_ticks_left = ROUND_TIME_SECONDS * FixedTick.FIXED_TICK_HZ
			timer_changed.emit(get_seconds_left())
		return
	var prev_sec := get_seconds_left()
	round_ticks_left = maxi(0, round_ticks_left - 1)
	var sec := get_seconds_left()
	if sec != prev_sec:
		timer_changed.emit(sec)
	if round_ticks_left <= 0:
		_resolve_timeout()


func _resolve_timeout() -> void:
	if training_mode:
		return
	if fighters.size() < 2:
		return
	var p1: FighterController = fighters[0]
	var p2: FighterController = fighters[1]
	var winner := -1
	if p1.health > p2.health:
		winner = 0
	elif p2.health > p1.health:
		winner = 1
	# Draw timeout: no round win awarded; still advance for playability.
	_end_round(winner, &"time")


func _check_ko() -> void:
	if fighters.size() < 2:
		return
	var p1: FighterController = fighters[0]
	var p2: FighterController = fighters[1]
	var p1_dead := p1 != null and p1.health <= 0.0
	var p2_dead := p2 != null and p2.health <= 0.0
	if training_mode:
		if p1_dead or p2_dead:
			_training_reset()
		return
	if p1_dead and p2_dead:
		_end_round(-1, &"ko")
	elif p1_dead:
		_end_round(1, &"ko")
	elif p2_dead:
		_end_round(0, &"ko")


func _training_reset() -> void:
	## Soft reset after a practice KO — stay in FIGHTING, no round score.
	_reset_fighters_for_round()
	_set_fighters_input(true)
	_hitstop_left = 0
	round_ticks_left = ROUND_TIME_SECONDS * FixedTick.FIXED_TICK_HZ
	timer_changed.emit(get_seconds_left())



func _end_round(winner_slot: int, reason: StringName = &"ko") -> void:
	if phase != MatchPhase.FIGHTING:
		return
	phase = MatchPhase.ROUND_END
	_pending_round_winner = winner_slot
	last_round_end_reason = reason
	_phase_delay = ROUND_END_DELAY_TICKS
	_set_fighters_input(false)
	if winner_slot == 0:
		p1_wins += 1
	elif winner_slot == 1:
		p2_wins += 1
	round_ended.emit(winner_slot)


func _after_round_end() -> void:
	if _pending_round_winner == 0 and p1_wins >= rounds_to_win:
		phase = MatchPhase.MATCH_END
		match_ended.emit(0)
		rematch_ready.emit()
		return
	if _pending_round_winner == 1 and p2_wins >= rounds_to_win:
		phase = MatchPhase.MATCH_END
		match_ended.emit(1)
		rematch_ready.emit()
		return
	# Draw or unfinished match — continue.
	if p1_wins >= rounds_to_win:
		phase = MatchPhase.MATCH_END
		match_ended.emit(0)
		rematch_ready.emit()
		return
	if p2_wins >= rounds_to_win:
		phase = MatchPhase.MATCH_END
		match_ended.emit(1)
		rematch_ready.emit()
		return
	round_index += 1
	_begin_intro_round()


func _resolve_pushboxes() -> void:
	if fighters.size() < 2:
		return
	var a: FighterController = fighters[0]
	var b: FighterController = fighters[1]
	if a == null or b == null:
		return
	var box_a := a.get_pushbox_aabb()
	var box_b := b.get_pushbox_aabb()
	var depth := CombatBoxes.overlap_depth_x(box_a, box_b)
	if depth <= 0.0:
		return
	var split := depth * 0.5 + 0.01
	if a.global_position.x <= b.global_position.x:
		a.global_position.x -= split
		b.global_position.x += split
	else:
		a.global_position.x += split
		b.global_position.x -= split


func _resolve_hits() -> void:
	if fighters.size() < 2:
		return
	_try_hit(fighters[0], fighters[1], 0, 1)
	_try_hit(fighters[1], fighters[0], 1, 0)


func _try_hit(attacker: FighterController, defender: FighterController, atk_slot: int, def_slot: int) -> void:
	if attacker == null or defender == null:
		return
	if not defender.can_be_hit():
		return
	var hitbox := attacker.get_active_hitbox_aabb()
	if hitbox.size == Vector3.ZERO:
		return
	var hurt := defender.get_hurtbox_aabb()
	if not CombatBoxes.overlaps(hitbox, hurt):
		return
	var move: MoveDef = attacker.current_move
	if move == null:
		return
	# Presentation counter: hit someone mid-attack / special / throw. No damage rule change.
	var was_offensive := defender.state in [
		FighterController.FighterState.ATTACK,
		FighterController.FighterState.SPECIAL,
		FighterController.FighterState.THROW,
	]
	attacker.mark_move_hit()
	var result: Dictionary = defender.apply_hit(move, attacker.facing)
	var blocked := bool(result.get("blocked", false))
	var is_counter := was_offensive and not blocked
	# Presentation just-guard: early BLOCK window flagged by FighterController.
	var is_perfect := blocked and bool(result.get("perfect", false))
	_hitstop_left = HitFeel.hitstop_ticks(move, blocked)
	var impact := _impact_point(attacker, defender, hitbox, hurt)
	var launcher := move.is_launcher or move.launch_force > 0.0
	hit_connected.emit(
		atk_slot,
		def_slot,
		float(result.get("damage", 0.0)),
		blocked,
		impact,
		launcher,
		is_counter,
		is_perfect
	)


func _impact_point(
	attacker: FighterController,
	defender: FighterController,
	hitbox: AABB,
	hurt: AABB
) -> Vector3:
	## Approximate contact: midpoint between hitbox and hurtbox centers.
	var a := hitbox.position + hitbox.size * 0.5
	var b := hurt.position + hurt.size * 0.5
	var mid := (a + b) * 0.5
	# Bias slightly toward defender chest height for phone readability.
	if defender != null:
		mid.y = lerpf(mid.y, defender.global_position.y + 1.05, 0.35)
		if attacker != null:
			mid.z = lerpf(attacker.global_position.z, defender.global_position.z, 0.5)
	return mid
