class_name AtlasData
extends Node
## Loads the static bundle the 2D atlas uses (web/public/data/*.json). Nothing is copied
## into the Godot project: on the web it is fetched from ../data/ next to the React app,
## on desktop it is read from disk (see candidate_dirs()).

const FILES := {
	"grid": "hex_national.json",
	"regions": "regions.json",
	"scores": "scores.json",
	"features": "map_features.json",
	"layers": "layers.json",
	"findings": "findings.json",
	"provenance": "provenance.json",
	"science": "science_context.json",
}

var base_url: String = ""
var data_dir: String = ""
var last_error: String = ""
var _inset_cache: Dictionary = {}

const LOAD_TIMEOUT_S := 120.0


func _init() -> void:
	if OS.has_feature("web"):
		var href: Variant = JavaScriptBridge.eval("new URL('../data/', window.location.href).href", true)
		base_url = str(href) if href != null else "../data/"
	else:
		data_dir = _find_data_dir()


static func candidate_dirs() -> PackedStringArray:
	var out := PackedStringArray()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--data-dir="):
			out.append(a.substr("--data-dir=".length()))
	out.append(OS.get_executable_path().get_base_dir().path_join("data"))
	out.append(ProjectSettings.globalize_path("res://").path_join("../web/public/data").simplify_path())
	return out


func _find_data_dir() -> String:
	for d in candidate_dirs():
		if FileAccess.file_exists(d.path_join("hex_national.json")):
			return d
	return ""


func fetch_json(name: String) -> Variant:
	if OS.has_feature("web"):
		var http := HTTPRequest.new()
		# The browser already decompresses; a gzip request makes Godot decompress twice (result 8).
		http.accept_gzip = false
		add_child(http)
		var err := http.request(base_url + name)
		if err != OK:
			http.queue_free()
			last_error = "%s: request error %d" % [name, err]
			return null
		var res: Array = await http.request_completed
		http.queue_free()
		if int(res[0]) != HTTPRequest.RESULT_SUCCESS or int(res[1]) != 200:
			last_error = "%s: HTTP %d (result %d)" % [name, int(res[1]), int(res[0])]
			return null
		var body: PackedByteArray = res[3]
		return _parse(name, body.get_string_from_utf8())
	if data_dir == "":
		last_error = "bundle not found; looked in: " + ", ".join(candidate_dirs())
		return null
	var path := data_dir.path_join(name)
	if not FileAccess.file_exists(path):
		last_error = "%s: not found in %s" % [name, data_dir]
		return null
	return _parse(name, FileAccess.get_file_as_string(path))


func _parse(name: String, text: String) -> Variant:
	var j := JSON.new()
	if j.parse(text) != OK:
		last_error = "%s: JSON error at line %d: %s" % [name, j.get_error_line(), j.get_error_message()]
		return null
	return j.data


## Starts one request; the caller awaits its request_completed signal.
func _start(name: String) -> HTTPRequest:
	var http := HTTPRequest.new()
	http.accept_gzip = false  # see fetch_json
	add_child(http)
	if http.request(base_url + name) != OK:
		http.queue_free()
		return null
	return http


## Loads all eight files; returns {} and sets last_error on any failure. On the web every request starts at
## once, so the downloads overlap each other and the parsing (they were sequential: about 2 s on a cold load).
func load_bundle() -> Dictionary:
	var out := {}
	if OS.has_feature("web"):
		# Each result is stored the moment it arrives; the loader checks once a frame until all are in
		# (a custom "arrived" signal stalled on the web export when several requests finished together).
		var results := {}
		for k in FILES:
			var http := _start(FILES[k])
			if http == null:
				last_error = "%s: request error" % FILES[k]
				return {}
			http.request_completed.connect(func(r: int, code: int, _h: PackedStringArray, body: PackedByteArray) -> void:
				results[k] = [r, code, _h, body]
				http.queue_free())
		var waited := 0.0
		while results.size() < FILES.size():
			await get_tree().process_frame
			waited += get_process_delta_time()
			if waited > LOAD_TIMEOUT_S:
				last_error = "timed out after %d s waiting for %s" % [int(LOAD_TIMEOUT_S),
					", ".join(FILES.keys().filter(func(x: String) -> bool: return not results.has(x)))]
				return {}
		for k in FILES:
			var res: Array = results[k]
			if int(res[0]) != HTTPRequest.RESULT_SUCCESS or int(res[1]) != 200:
				last_error = "%s: HTTP %d (result %d)" % [FILES[k], int(res[1]), int(res[0])]
				return {}
			var v: Variant = _parse(FILES[k], (res[3] as PackedByteArray).get_string_from_utf8())
			if v == null:
				return {}
			out[k] = v
	else:
		for k in FILES:
			var v: Variant = await fetch_json(FILES[k])
			if v == null:
				return {}
			out[k] = v
	out["grid"] = HexGrid.from_json(out["grid"])
	return out


## 10 km corridor insets load on demand, cached (as loadInset in data.ts).
func load_inset(id: String) -> HexGrid:
	if _inset_cache.has(id):
		return _inset_cache[id]
	var v: Variant = await fetch_json("hex_inset_%s.json" % id)
	if v == null:
		return null
	var g := HexGrid.from_json(v)
	_inset_cache[id] = g
	return g
