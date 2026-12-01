## Headless smoke for training dummy recipes + MatchSetup mode flags.
## Run: godot --headless --path godot -s res://tools/validate_training.gd
extends SceneTree


func _init() -> void:
	call_deferred("_run")


func _run() -> void:
	var failures := 0
	var setup: Node = root.get_node_or_null("MatchSetup")
	if setup == null:
		push_error("MatchSetup autoload missing")
		print("validate_training: FAIL (1)")
		quit(1)
		return
	setup.call("set_training")
	if not bool(setup.call("is_training")):
		push_error("MatchSetup.set_training failed")
		failures += 1
	var seen: Dictionary = {}
	var mode: StringName = setup.get("dummy_mode")
	for _i in range(TrainingDummy.MODE_ORDER.size()):
		seen[mode] = true
		var actions := TrainingDummy.actions_for(mode, 12)
		if not actions.has("block"):
			push_error("actions missing block key")
			failures += 1
		mode = setup.call("cycle_dummy_mode")
	if seen.size() != TrainingDummy.MODE_ORDER.size():
		push_error("cycle_dummy_mode did not visit all modes")
		failures += 1
	setup.call("set_versus")
	if bool(setup.call("is_training")):
		push_error("set_versus left training mode on")
		failures += 1
	# Combo / input hint formatter smoke (phone captions, no glyph clutter).
	if ComboHint.input_label(&"special") != "Down+LP":
		push_error("ComboHint special caption wrong")
		failures += 1
	if ComboHint.input_label(&"throw") != "LP+LK":
		push_error("ComboHint throw caption wrong")
		failures += 1
	var probe := MoveDef.new()
	probe.move_id = &"lp"
	probe.display_name = "Probe Jab"
	probe.cancel_into = PackedStringArray(["rp", "string_a", "throw"])
	var primary := ComboHint.primary_line(probe)
	if not primary.contains("Probe Jab") or not primary.contains("LP"):
		push_error("ComboHint primary_line missing name/input")
		failures += 1
	var secondary := ComboHint.secondary_line(probe)
	if not secondary.begins_with("Next") or secondary.contains("→"):
		push_error("ComboHint secondary_line clutter / missing Next")
		failures += 1
	if failures == 0:
		print("validate_training: OK")
		quit(0)
	else:
		print("validate_training: FAIL (%d)" % failures)
		quit(1)
