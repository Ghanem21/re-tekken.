## Headless smoke: load StageDefs and apply StageVisual twice.
## Run: godot --headless --path godot -s res://tools/validate_stages.gd
extends SceneTree


func _init() -> void:
	call_deferred("_run")


func _run() -> void:
	var failures := 0
	var stages := StageCatalog.load_all()
	if stages.size() != StageCatalog.expected_count():
		push_error("Stage count %d != %d" % [stages.size(), StageCatalog.expected_count()])
		failures += 1
	var kinds: Dictionary = {}
	var names: Dictionary = {}
	for stage in stages:
		if stage == null:
			failures += 1
			continue
		if names.has(stage.public_name):
			push_error("Duplicate stage name %s" % stage.public_name)
			failures += 1
		names[stage.public_name] = true
		kinds[stage.backdrop_kind] = true
		var root := Node3D.new()
		root.name = "StageProbe"
		# Minimal shell nodes StageVisual expects.
		var floor := StaticBody3D.new()
		floor.name = "Floor"
		var floor_mesh := MeshInstance3D.new()
		floor_mesh.name = "MeshInstance3D"
		floor.add_child(floor_mesh)
		root.add_child(floor)
		var wall := StaticBody3D.new()
		wall.name = "WallL"
		var wall_mesh := MeshInstance3D.new()
		wall_mesh.name = "MeshInstance3D"
		wall.add_child(wall_mesh)
		root.add_child(wall)
		var wall_r := StaticBody3D.new()
		wall_r.name = "WallR"
		var wall_r_mesh := MeshInstance3D.new()
		wall_r_mesh.name = "MeshInstance3D"
		wall_r.add_child(wall_r_mesh)
		root.add_child(wall_r)
		var sun := DirectionalLight3D.new()
		sun.name = "Sun"
		root.add_child(sun)
		var fill := DirectionalLight3D.new()
		fill.name = "Fill"
		root.add_child(fill)
		var rim := DirectionalLight3D.new()
		rim.name = "Rim"
		root.add_child(rim)
		self.root.add_child(root)
		StageVisual.apply(root, stage)
		var decor := root.get_node_or_null("Decor")
		if decor == null or decor.get_child_count() < 2:
			push_error("%s decor too thin" % stage.stage_id)
			failures += 1
		root.queue_free()
		await process_frame
	if kinds.size() < StageCatalog.expected_count():
		push_error("Expected %d distinct backdrop kinds, got %d" % [StageCatalog.expected_count(), kinds.size()])
		failures += 1
	if failures == 0:
		print("validate_stages: OK (%d stages)" % stages.size())
		quit(0)
	else:
		print("validate_stages: FAIL (%d)" % failures)
		quit(1)
