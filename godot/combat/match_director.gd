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

enum MatchPhase { IDLE, INTRO, FIGHTING, ROUND_END, MATCH_END }

## Logical tick counter for the active match (resets on match start).
var tick: int = 0

## Accumulator for fixed-rate sim (see FixedTick).
var _sim_accum: float = 0.0

var phase: MatchPhase = MatchPhase.IDLE
var round_index: int = 0
var rounds_to_win: int = 2
var p1_wins: int = 0
var p2_wins: int = 0

## Bound fighters (slot 0 = P1, slot 1 = P2). Set by versus / training scenes.
var fighters: Array = []

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS


func _physics_process(delta: float) -> void:
	if phase != MatchPhase.FIGHTING:
		return
	_sim_accum += delta
	while _sim_accum >= FixedTick.FIXED_DELTA:
		_sim_accum -= FixedTick.FIXED_DELTA
		_advance_tick()


func start_match(fighter_nodes: Array) -> void:
	fighters = fighter_nodes
	round_index = 0
	p1_wins = 0
	p2_wins = 0
	tick = 0
	_sim_accum = 0.0
	_start_round()


func _start_round() -> void:
	phase = MatchPhase.FIGHTING
	round_started.emit(round_index)


func _advance_tick() -> void:
	tick += 1
	# Stub: poll InputAdapter, feed FighterControllers, resolve hits later.
	for fighter in fighters:
		if fighter != null and fighter.has_method("sim_tick"):
			fighter.sim_tick(tick)
	tick_advanced.emit(tick)


## Placeholder win check — real damage / KO wiring lands in Phase 2.
func report_ko(winner_slot: int) -> void:
	if phase != MatchPhase.FIGHTING:
		return
	phase = MatchPhase.ROUND_END
	if winner_slot == 0:
		p1_wins += 1
	elif winner_slot == 1:
		p2_wins += 1
	round_ended.emit(winner_slot)
	if p1_wins >= rounds_to_win or p2_wins >= rounds_to_win:
		phase = MatchPhase.MATCH_END
		match_ended.emit(winner_slot)
	else:
		round_index += 1
		# Real flow would play round-end VO then call _start_round().
		_start_round()
