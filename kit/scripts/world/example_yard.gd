extends Node3D
## Smallest possible sector: reads its JSON, places surfaces and props.
## In a real game SectorManager does this for every sector near the player.
const Library = preload("res://scripts/world/prop_library.gd")

func _ready() -> void:
	var sector: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://world/sectors/example_yard.json"))
	for model: String in sector.surfaces:
		Library.spawn(self,model,[model,0.,0.,0.,0.])
	for row: Array in sector.props:
		if Library.has(row[0]):
			Library.place(self,row)
		else:
			Library.spawn(self,row[0],row)
