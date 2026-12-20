extends SceneTree
## Example of a headless test. Copy it for every mechanic: play the story, check
## the result, then unload and check that nothing is left behind.
var failures := 0

func _initialize() -> void:
	_run.call_deferred()

func check(ok: bool, what: String) -> void:
	print("PASS: " if ok else "FAIL: ",what)
	failures += int(not ok)

func _run() -> void:
	await process_frame
	var before := Performance.get_monitor(Performance.OBJECT_NODE_COUNT)
	var yard: Node = load("res://scenes/example_yard.tscn").instantiate()
	root.add_child(yard)
	await physics_frame
	var props := get_nodes_in_group("library_props")
	check(props.size() == 5,"every library row is placed")
	check(props.all(func(p): return p.get_meta("prop") != ""),"every prop knows its id")
	check(yard.find_children("*","StaticBody3D",true,false).size() >= 3,"walls, table and stools are solid")
	check(yard.find_children("*","OmniLight3D",true,false).size() == 1,"the table lamp brings its light")
	yard.free()
	await process_frame
	check(Performance.get_monitor(Performance.OBJECT_NODE_COUNT) == before,"unloading leaves no nodes behind")
	quit(failures)
