## SimpleCpuBrain — pure decision helper for a basic versus CPU.
##
## Emits the same action keys as InputAdapter (horizontal, buttons, block).
## Approach, block, poke, occasional special — no combat-rule changes.
class_name SimpleCpuBrain
extends RefCounted

enum Intent { APPROACH, BACK_OFF, BLOCK, POKE, SPECIAL, WAIT }

const CLOSE_RANGE := 1.55
const POKE_RANGE := 2.55
const FAR_RANGE := 4.25

var intent: int = Intent.APPROACH
var intent_ttl: int = 0
var attack_cooldown: int = 0
var _press_ttl: int = 0
var _press_lp: bool = false
var _press_rp: bool = false
var _press_rk: bool = false
var _press_down: bool = false
var _block_hold: int = 0


func reset() -> void:
	intent = Intent.APPROACH
	intent_ttl = 0
	attack_cooldown = 0
	_press_ttl = 0
	_press_lp = false
	_press_rp = false
	_press_rk = false
	_press_down = false
	_block_hold = 0


## ctx keys: distance (float), toward (float ∈ {-1,1}), foe_attacking (bool),
## can_act (bool), tick (int).
func decide(ctx: Dictionary) -> Dictionary:
	var actions := _neutral()
	if not bool(ctx.get("can_act", true)):
		return actions

	var distance := float(ctx.get("distance", 999.0))
	var toward := float(ctx.get("toward", 1.0))
	var foe_attacking := bool(ctx.get("foe_attacking", false))
	var tick := int(ctx.get("tick", 0))

	if attack_cooldown > 0:
		attack_cooldown -= 1
	if intent_ttl > 0:
		intent_ttl -= 1
	if _press_ttl > 0:
		_press_ttl -= 1
		if _press_ttl <= 0:
			_clear_presses()
	if _block_hold > 0:
		_block_hold -= 1

	# Reactive block when the foe is swinging nearby.
	if foe_attacking and distance <= POKE_RANGE + 0.35:
		_block_hold = maxi(_block_hold, 14)
		intent = Intent.BLOCK
		intent_ttl = maxi(intent_ttl, 10)

	if intent_ttl <= 0 and _press_ttl <= 0:
		_pick_intent(distance, tick)

	match intent:
		Intent.APPROACH:
			actions["horizontal"] = toward
			if distance > FAR_RANGE and tick % 47 == 0:
				actions["dash"] = true
		Intent.BACK_OFF:
			actions["horizontal"] = -toward
		Intent.BLOCK:
			actions["block"] = true
			# Slight retreat while blocking so we are not glued.
			if distance < CLOSE_RANGE:
				actions["horizontal"] = -toward * 0.35
		Intent.POKE:
			actions["horizontal"] = toward if distance > CLOSE_RANGE else 0.0
			_maybe_start_poke(tick)
		Intent.SPECIAL:
			actions["horizontal"] = toward if distance > CLOSE_RANGE else 0.0
			_maybe_start_special()
		Intent.WAIT:
			pass
		_:
			pass

	if _block_hold > 0:
		actions["block"] = true

	if _press_ttl > 0:
		actions["lp"] = _press_lp
		actions["rp"] = _press_rp
		actions["rk"] = _press_rk
		actions["down"] = _press_down

	return actions


func _pick_intent(distance: float, tick: int) -> void:
	var roll := _roll(tick)
	if distance > FAR_RANGE:
		intent = Intent.APPROACH
		intent_ttl = 18 + (roll % 12)
	elif distance > POKE_RANGE:
		if roll % 5 == 0:
			intent = Intent.SPECIAL
			intent_ttl = 10
		elif roll % 3 == 0:
			intent = Intent.WAIT
			intent_ttl = 6 + (roll % 5)
		else:
			intent = Intent.APPROACH
			intent_ttl = 10 + (roll % 8)
	elif distance > CLOSE_RANGE:
		if roll % 4 == 0:
			intent = Intent.BLOCK
			intent_ttl = 12
		elif roll % 7 == 0:
			intent = Intent.SPECIAL
			intent_ttl = 12
		else:
			intent = Intent.POKE
			intent_ttl = 8 + (roll % 6)
	else:
		# Very close — mix block / poke / small back-off.
		if roll % 3 == 0:
			intent = Intent.BLOCK
			intent_ttl = 14
		elif roll % 5 == 0:
			intent = Intent.BACK_OFF
			intent_ttl = 8
		elif roll % 11 == 0:
			intent = Intent.SPECIAL
			intent_ttl = 10
		else:
			intent = Intent.POKE
			intent_ttl = 7


func _maybe_start_poke(tick: int) -> void:
	if attack_cooldown > 0 or _press_ttl > 0:
		return
	_clear_presses()
	var roll := _roll(tick + 17)
	if roll % 3 == 0:
		_press_rp = true
	else:
		_press_lp = true
	_press_ttl = 2
	attack_cooldown = 16 + (roll % 10)
	intent_ttl = mini(intent_ttl, 4)


func _maybe_start_special() -> void:
	if attack_cooldown > 0 or _press_ttl > 0:
		return
	_clear_presses()
	# down+LP maps to special via existing fighter contract / simplified path.
	_press_down = true
	_press_lp = true
	_press_ttl = 3
	attack_cooldown = 36
	intent_ttl = 4


func _clear_presses() -> void:
	_press_lp = false
	_press_rp = false
	_press_rk = false
	_press_down = false


func _roll(tick: int) -> int:
	## Deterministic cheap LCG nibble — keeps headless tests stable.
	var x := (tick * 1103515245 + 12345) & 0x7fffffff
	return int(x % 100)


func _neutral() -> Dictionary:
	return {
		"horizontal": 0.0,
		"up": false,
		"down": false,
		"lp": false,
		"rp": false,
		"lk": false,
		"rk": false,
		"block": false,
		"dash": false,
	}
