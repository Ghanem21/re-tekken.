## MatchSetup — carries selected CharacterDefs from select screen into versus.
##
## Autoload. Combat core stays unaware of menus; versus reads these fields once.
extends Node

var p1_character: CharacterDef
var p2_character: CharacterDef


func clear() -> void:
	p1_character = null
	p2_character = null


func has_both() -> bool:
	return p1_character != null and p2_character != null
