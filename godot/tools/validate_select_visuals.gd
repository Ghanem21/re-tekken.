## Headless smoke: load all CharacterDefs + build silhouettes + select scene.
## Run: godot --headless --path godot -s res://tools/validate_select_visuals.gd
extends SceneTree


func _init() -> void:
	call_deferred("_run")


func _run() -> void:
	var failures := 0
	var roster := RosterCatalog.load_all()
	if roster.size() != RosterCatalog.expected_count():
		push_error("Roster size %d != %d" % [roster.size(), RosterCatalog.expected_count()])
		failures += 1
	var names: Dictionary = {}
	for def in roster:
		if def == null:
			failures += 1
			continue
		if names.has(def.public_name):
			push_error("Duplicate public name: %s" % def.public_name)
			failures += 1
		names[def.public_name] = true
		var probe := Node3D.new()
		probe.name = "Probe_%s" % def.character_id
		SilhouetteVisual.build(probe, def)
		# Outline + body + accent/punch — at least 3 parts for phone edge read.
		if probe.get_child_count() < 3:
			push_error("%s silhouette too thin (%d parts)" % [def.character_id, probe.get_child_count()])
			failures += 1
		var has_punch := false
		var has_outline := false
		for child in probe.get_children():
			if child.name == SilhouetteVisual.PUNCH_NAME or child.name == SilhouetteVisual.PROP_NAME:
				has_punch = true
			if child.name == SilhouetteVisual.OUTLINE_NAME:
				has_outline = true
		if not has_punch:
			push_error("%s missing punch/prop block for select readability" % def.character_id)
			failures += 1
		if not has_outline:
			push_error("%s missing Outline shell for fight-cam silhouette" % def.character_id)
			failures += 1
		probe.free()
	var select_packed := load("res://ui/menus/character_select.tscn")
	if select_packed == null:
		push_error("character_select.tscn failed to load")
		failures += 1
	else:
		var select_scene: Node = (select_packed as PackedScene).instantiate()
		root.add_child(select_scene)
		await process_frame
		await process_frame
		select_scene.queue_free()
		await process_frame
	if failures == 0:
		print("validate_select_visuals: OK (%d fighters)" % roster.size())
		quit(0)
	else:
		print("validate_select_visuals: FAIL (%d)" % failures)
		quit(1)
