extends SceneTree
## Eye-level inspection shots for anything new. Run through tools/closeups.ps1.
## Shot: {"name":"gate_corner","eye":[x,y,z],"at":[x,y,z],"fov":58,"hour":13.5}
## Only name, eye and at are required. World metres. Output: captures/closeup_<name>.png
##
## It opens the main scene. Two optional hooks for your game:
##   group "player"     is paused and moved below the camera, so streaming loads
##                      the right sectors and the hero stays out of the frame
##   group "day_clock"  set_hour(hour) is called on every member

func _initialize() -> void:
	_run.call_deferred()

func _point(value: Array) -> Vector3:
	return Vector3(value[0],value[1],value[2])

func _fail(why: String) -> void:
	push_error(why)
	quit(1)

func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var shots: Variant = JSON.parse_string(FileAccess.get_file_as_string(args[0])) if args.size()>0 else null
	if not shots is Array or shots.is_empty():
		_fail("closeups.gd needs a JSON file with a list of shots")
		return
	root.add_child(load(ProjectSettings.get_setting("application/run/main_scene")).instantiate())
	for i in 45:
		await process_frame
	for layer: CanvasLayer in root.find_children("*","CanvasLayer",true,false):
		layer.hide()
	var cam := Camera3D.new()
	root.add_child(cam)
	for shot: Dictionary in shots:
		var eye := _point(shot.eye)
		for player in get_nodes_in_group("player"):
			player.process_mode = Node.PROCESS_MODE_DISABLED
			player.global_position = eye-Vector3.UP*40.
		if shot.has("hour"):
			call_group("day_clock","set_hour",float(shot.hour))
		cam.look_at_from_position(eye,_point(shot.at))
		cam.fov = shot.get("fov",58.)
		cam.make_current()
		for i in 25:
			await process_frame
		await RenderingServer.frame_post_draw
		var path := "res://captures/closeup_%s.png" % shot.name
		if root.get_texture().get_image().save_png(path) != OK:
			_fail("Could not write "+path)
			return
		print("CLOSEUP ",path)
	quit(0)
