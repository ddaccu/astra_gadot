extends SceneTree
## Portrait sheet of the prop library, each item with its label, size and
## triangles. Run through tools/prop_sheet.ps1 [-Ids mug_red,stool].
## Neutral light on purpose: this judges shape. Output: captures/props_<n>.png
const Library = preload("res://scripts/world/prop_library.gd")
const CELL := Vector2i(400,440)
const COLUMNS := 6
const ROWS := 3

func _initialize() -> void:
	_run.call_deferred()

func _bounds(item: Node3D) -> AABB:
	var box := AABB()
	for shape: MeshInstance3D in item.find_children("*","MeshInstance3D",true,false):
		var part := shape.global_transform*shape.get_aabb()
		box = part if not box.has_volume() else box.merge(part)
	return box

func _stage() -> Node3D:
	var stage := Node3D.new()
	root.add_child(stage)
	var air := WorldEnvironment.new()
	air.environment = Environment.new()
	air.environment.background_mode = Environment.BG_COLOR
	air.environment.background_color = Color("d8c9ab")
	air.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	air.environment.ambient_light_color = Color("cfdcf0")
	air.environment.ambient_light_energy = .55
	air.environment.ssao_enabled = true
	stage.add_child(air)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-48,-148,0)
	sun.light_color = Color("fff0d8")
	sun.shadow_enabled = true
	stage.add_child(sun)
	var floor_mesh := MeshInstance3D.new()
	floor_mesh.mesh = PlaneMesh.new()
	floor_mesh.mesh.size = Vector2(60,60)
	floor_mesh.mesh.material = StandardMaterial3D.new()
	floor_mesh.mesh.material.albedo_color = Color("cdb994")
	stage.add_child(floor_mesh)
	return stage

func _run() -> void:
	var ids: Array = Array(OS.get_cmdline_user_args())
	if ids.is_empty():
		ids = Library.passports.keys()
	var stage := _stage()
	var layer := CanvasLayer.new()
	var caption := Label.new()
	caption.add_theme_font_size_override("font_size",30)
	caption.add_theme_color_override("font_color",Color("2c2522"))
	caption.position = Vector2(16,10)
	layer.add_child(caption)
	stage.add_child(layer)
	var cam := Camera3D.new()
	cam.fov = 30.
	cam.near = .01
	stage.add_child(cam)
	cam.make_current()
	var sheet: Image
	for i in ids.size():
		var slot := i%(COLUMNS*ROWS)
		if slot == 0:
			var left := mini(ids.size()-i,COLUMNS*ROWS)
			sheet = Image.create(CELL.x*mini(left,COLUMNS),CELL.y*ceili(left/float(COLUMNS)),false,Image.FORMAT_RGB8)
		var id: String = ids[i]
		if not Library.has(id):
			push_error("Not in the prop library: "+id)
			quit(1)
			return
		var passport: Dictionary = Library.passports[id]
		var item := Library.place(stage,[id,0.,0.,0.,0.])
		var box := _bounds(item)
		caption.text = "%s\n%s\n%d x %d x %d cm, %d tri" % [id,passport.label,
			roundi(passport.size[0]*100),roundi(passport.size[1]*100),roundi(passport.size[2]*100),passport.triangles]
		var middle := box.get_center()
		var reach := box.size.length()*.5/tan(deg_to_rad(cam.fov*.5))*1.12
		cam.look_at_from_position(middle+Vector3(-.46,.42,-1.).normalized()*reach,middle+Vector3.UP*box.size.y*.06)
		for j in 12:
			await process_frame
		await RenderingServer.frame_post_draw
		var shot := root.get_texture().get_image()
		shot.convert(Image.FORMAT_RGB8)
		shot.resize(CELL.x,CELL.y,Image.INTERPOLATE_LANCZOS)
		sheet.blit_rect(shot,Rect2i(Vector2i.ZERO,CELL),Vector2i(slot%COLUMNS,slot/COLUMNS)*CELL)
		item.free()
		if slot == COLUMNS*ROWS-1 or i == ids.size()-1:
			var path := "res://captures/props_%d.png" % (i/(COLUMNS*ROWS)+1)
			if sheet.save_png(path) != OK:
				push_error("Could not write "+path)
				quit(1)
				return
			print("SHEET ",path)
	quit(0)
