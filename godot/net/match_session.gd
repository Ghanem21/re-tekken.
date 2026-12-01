## IMatchSession boundary stub — local session now; rollback/lockstep later.
##
## Keep combat/RNG serializable and deterministic from day one. Online is not
## a day-one feature; only scaffold this boundary so move data need not change.
class_name MatchSession
extends RefCounted

signal input_received(slot: int, actions: Dictionary)

var is_remote: bool = false
var input_delay_frames: int = 0


func start_local() -> void:
	is_remote = false
	input_delay_frames = 0


func poll_remote_inputs() -> void:
	# Stub for future netcode session layer.
	pass
