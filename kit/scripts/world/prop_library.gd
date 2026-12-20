extends RefCounted
## Places library props from data. A row is [id, x, y, z, yaw], the passport in
## world/library/props.json knows the rest. Every placed prop joins the group
## "library_props" and carries its id in the metadata "prop".
const GROUP := "library_props"

static var passports := _read()

static func _read() -> Dictionary:
	var data = JSON.parse_string(FileAccess.get_file_as_string("res://world/library/props.json"))
	assert(data is Dictionary,"Bad prop library")
	return data

static func has(id: String) -> bool:
	return passports.has(id)

static func label_of(item: Node) -> String:
	return passports.get(item.get_meta("prop",""),{}).get("label","")

static func place(parent: Node3D, row: Array) -> Node3D:
	var id: String = row[0]
	assert(has(id),"Not in the prop library: "+id)
	var item := spawn(parent,"props/"+id,row)
	item.set_meta("prop",id)
	item.add_to_group(GROUP)
	if passports[id].has("light"):
		var lamp: Dictionary = passports[id].light
		var bulb := OmniLight3D.new()
		# A child of the prop, so it turns, moves and unloads together with it.
		bulb.position = Vector3(lamp.pos[0],lamp.pos[1],lamp.pos[2])
		bulb.light_color = Color(lamp.color)
		bulb.omni_range = lamp.range
		bulb.light_energy = lamp.energy
		item.add_child(bulb)
	return item

## Any model from assets/models, posed by the same kind of row.
static func spawn(parent: Node3D, model: String, row: Array) -> Node3D:
	var item: Node3D = load("res://assets/models/%s.glb" % model).instantiate()
	item.position = Vector3(row[1],row[2],row[3])
	item.rotation_degrees.y = row[4]
	parent.add_child(item)
	return item
