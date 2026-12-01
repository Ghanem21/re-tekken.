## Headless smoke: leniency presets, buffer, simplified special recognition.
##
## Run:
##   godot --headless --path godot -s res://input/tests/input_mobile_smoke.gd
extends SceneTree


func _initialize() -> void:
	var failed := 0
	failed += _test_presets()
	failed += _test_buffer()
	failed += _test_qcf_mobile()
	failed += _test_down_sticky()
	failed += _test_classic_skips_motion_assist()

	if failed == 0:
		print("input_mobile_smoke: OK")
		quit(0)
	else:
		push_error("input_mobile_smoke: %d failure(s)" % failed)
		quit(1)


func _test_presets() -> int:
	var failed := 0
	failed += _expect(LeniencyPresets.buffer_frames(LeniencyPresets.PRESET_MOBILE) >= 8, "mobile buffer too small")
	failed += _expect(LeniencyPresets.down_hold_frames(LeniencyPresets.PRESET_MOBILE) > LeniencyPresets.down_hold_frames(LeniencyPresets.PRESET_STRICT), "mobile down hold should be looser")
	failed += _expect(LeniencyPresets.stick_gate(LeniencyPresets.PRESET_MOBILE) < LeniencyPresets.stick_gate(LeniencyPresets.PRESET_STRICT), "mobile stick gate should be looser")
	return failed


func _test_buffer() -> int:
	var buf := InputBuffer.new()
	buf.configure(4)
	buf.push({"lp": false})
	buf.push({"lp": true})
	buf.push({"lp": false})
	var failed := 0
	failed += _expect(buf.history().size() == 3, "buffer size mismatch")
	failed += _expect(buf.was_pressed_within("lp", 2), "expected recent lp")
	buf.push({"lp": false})
	buf.push({"lp": false})
	buf.push({"lp": false})
	failed += _expect(buf.history().size() == 4, "capacity should clamp")
	return failed


func _test_qcf_mobile() -> int:
	var rec := CommandRecognizer.new()
	rec.leniency_preset = LeniencyPresets.PRESET_MOBILE
	rec.simplified_specials = true
	var history: Array = []
	history.append({"horizontal": 0.0, "down": true, "up": false})
	history.append({"horizontal": 0.0, "down": true, "up": false})
	history.append({"horizontal": 0.6, "down": true, "up": false})
	history.append({"horizontal": 1.0, "down": false, "up": false})
	var verdict := rec.recognize(history, 1.0)
	var failed := 0
	failed += _expect(bool(verdict.get("special_motion", false)), "expected QCF special_motion")
	failed += _expect(bool(verdict.get("down_sticky", false)), "expected down_sticky after down frames")
	return failed


func _test_down_sticky() -> int:
	var rec := CommandRecognizer.new()
	rec.leniency_preset = LeniencyPresets.PRESET_MOBILE
	rec.simplified_specials = false
	var history: Array = []
	for i in 3:
		history.append({"horizontal": 0.0, "down": false, "up": false})
	history.append({"horizontal": 0.0, "down": true, "up": false})
	history.append({"horizontal": 0.0, "down": false, "up": false})
	var verdict := rec.recognize(history, 1.0)
	return _expect(bool(verdict.get("down_sticky", false)), "down sticky should survive brief release")


func _test_classic_skips_motion_assist() -> int:
	var rec := CommandRecognizer.new()
	rec.leniency_preset = LeniencyPresets.PRESET_STRICT
	rec.simplified_specials = false
	var history: Array = []
	history.append({"horizontal": 0.0, "down": true, "up": false})
	history.append({"horizontal": 1.0, "down": false, "up": false})
	var verdict := rec.recognize(history, 1.0)
	return _expect(not bool(verdict.get("special_motion", false)), "classic should not mark special_motion")


func _expect(cond: bool, message: String) -> int:
	if cond:
		return 0
	push_error(message)
	return 1
