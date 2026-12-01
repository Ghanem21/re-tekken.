## Input buffer — ring of recent action snapshots for special recognition / leniency.
##
## Size defaults from LeniencyPresets (6–10 frames). CommandRecognizer reads
## history() for charge / QCF variants with mobile leniency presets.
class_name InputBuffer
extends RefCounted

var capacity: int = FixedTick.INPUT_BUFFER_FRAMES
var _frames: Array = []


func configure(capacity_frames: int) -> void:
	capacity = maxi(1, capacity_frames)
	while _frames.size() > capacity:
		_frames.pop_front()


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


func was_pressed_within(action_key: String, frames: int) -> bool:
	if frames <= 0 or _frames.is_empty():
		return false
	var start: int = maxi(0, _frames.size() - frames)
	for i in range(start, _frames.size()):
		if bool(_frames[i].get(action_key, false)):
			return true
	return false


func clear() -> void:
	_frames.clear()
