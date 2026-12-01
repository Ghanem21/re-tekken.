## Input buffer — ring of recent action snapshots for special recognition / leniency.
##
## Size defaults to FixedTick.INPUT_BUFFER_FRAMES (6–10). Command parser stubs
## for charge / QCF variants land with mobile leniency presets later.
class_name InputBuffer
extends RefCounted

var capacity: int = FixedTick.INPUT_BUFFER_FRAMES
var _frames: Array = []


func push(actions: Dictionary) -> void:
	_frames.append(actions.duplicate(true))
	while _frames.size() > capacity:
		_frames.pop_front()


func latest() -> Dictionary:
	if _frames.is_empty():
		return {}
	return _frames[_frames.size() - 1]


func history() -> Array:
	return _frames.duplicate()


func clear() -> void:
	_frames.clear()
