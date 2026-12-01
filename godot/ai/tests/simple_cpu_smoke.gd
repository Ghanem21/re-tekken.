## Headless smoke: SimpleCpuBrain approach / block / poke / special intents.
##
## Run:
##   godot --headless --path godot -s res://ai/tests/simple_cpu_smoke.gd
extends SceneTree

const BrainScript = preload("res://ai/simple_cpu_brain.gd")


func _initialize() -> void:
	var failed := 0
	failed += _test_approach_when_far()
	failed += _test_block_when_foe_swings()
	failed += _test_poke_in_range()
	failed += _test_special_fires_down_lp()
	failed += _test_neutral_when_disabled()

	if failed == 0:
		print("simple_cpu_smoke: OK")
		quit(0)
	else:
		push_error("simple_cpu_smoke: %d failure(s)" % failed)
		quit(1)


func _test_approach_when_far() -> int:
	var brain = BrainScript.new()
	var actions: Dictionary = brain.decide({
		"distance": 5.0,
		"toward": 1.0,
		"foe_attacking": false,
		"can_act": true,
		"tick": 3,
	})
	return _expect(float(actions.get("horizontal", 0.0)) > 0.0, "expected approach toward foe")


func _test_block_when_foe_swings() -> int:
	var brain = BrainScript.new()
	var actions: Dictionary = brain.decide({
		"distance": 2.0,
		"toward": -1.0,
		"foe_attacking": true,
		"can_act": true,
		"tick": 10,
	})
	return _expect(bool(actions.get("block", false)), "expected block vs nearby attack")


func _test_poke_in_range() -> int:
	var brain = BrainScript.new()
	# Force poke intent window with several ticks in mid range without foe attack.
	var saw_button := false
	for t in range(0, 80):
		var actions: Dictionary = brain.decide({
			"distance": 2.0,
			"toward": 1.0,
			"foe_attacking": false,
			"can_act": true,
			"tick": t,
		})
		if bool(actions.get("lp", false)) or bool(actions.get("rp", false)):
			saw_button = true
			break
	return _expect(saw_button, "expected a poke button within mid-range window")


func _test_special_fires_down_lp() -> int:
	var brain = BrainScript.new()
	brain.intent = BrainScript.Intent.SPECIAL
	brain.intent_ttl = 5
	brain.attack_cooldown = 0
	var actions: Dictionary = brain.decide({
		"distance": 2.2,
		"toward": 1.0,
		"foe_attacking": false,
		"can_act": true,
		"tick": 21,
	})
	var ok := bool(actions.get("down", false)) and bool(actions.get("lp", false))
	return _expect(ok, "special intent should press down+LP")


func _test_neutral_when_disabled() -> int:
	var brain = BrainScript.new()
	var actions: Dictionary = brain.decide({
		"distance": 1.0,
		"toward": 1.0,
		"foe_attacking": true,
		"can_act": false,
		"tick": 4,
	})
	var idle := absf(float(actions.get("horizontal", 0.0))) < 0.01 \
		and not bool(actions.get("block", false)) \
		and not bool(actions.get("lp", false))
	return _expect(idle, "can_act false should yield neutral")


func _expect(cond: bool, message: String) -> int:
	if cond:
		return 0
	push_error(message)
	return 1
