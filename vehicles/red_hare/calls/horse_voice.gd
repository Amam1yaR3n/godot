extends AudioStreamPlayer2D

const NICKER := preload("res://vehicles/red_hare/calls/nicker.wav")
const NEIGH := preload("res://vehicles/red_hare/calls/neigh.wav")
const SNORT := preload("res://vehicles/red_hare/calls/snort.wav")
const GALLOP_SECONDS := 2.0

var exertion := 0.0
var next_greeting := 0
var next_neigh := 0
var next_snort := 0
var neigh_pending := false


func _on_body_entered(body: Node2D) -> void:
	if not body.is_in_group(&"player") or not body.is_visible_in_tree():
		return
	var now := Time.get_ticks_msec()
	if not playing and now >= next_greeting:
		next_greeting = now + 15000
		_call(NICKER)


func mount() -> void:
	var now := Time.get_ticks_msec()
	if now >= next_neigh:
		next_neigh = now + 5000
		if playing:
			neigh_pending = true
		else:
			_call(NEIGH)


func dismount() -> void:
	neigh_pending = false
	exertion = 0.0
	next_greeting = Time.get_ticks_msec() + 15000


func track_gallop(galloping: bool, delta: float) -> void:
	# Keep enough reserve for the deceleration through walking speed.
	exertion = clampf(exertion + (delta if galloping else -delta), 0.0, GALLOP_SECONDS + 1.0)


func rest() -> void:
	var now := Time.get_ticks_msec()
	if exertion >= GALLOP_SECONDS and not playing and now >= next_snort:
		_call(SNORT)
		next_snort = now + 10000
	exertion = 0.0


func _on_call_finished() -> void:
	if neigh_pending:
		neigh_pending = false
		_call(NEIGH)


func _call(clip: AudioStream) -> void:
	stream = clip
	play()
