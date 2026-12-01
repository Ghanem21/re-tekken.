## Settings stub — control scheme, virtual pad opacity/scale, touch leniency.
class_name SettingsStub
extends RefCounted

var virtual_pad_opacity: float = 0.78
var virtual_pad_scale: float = 1.08
var show_virtual_pad: bool = true
## Mobile default: simplified specials + mobile leniency. Desktop can switch to classic.
var control_scheme: StringName = &"simplified_specials"
var leniency_preset: StringName = &"mobile"
var touch_leniency: bool = true
var landscape_locked: bool = true
