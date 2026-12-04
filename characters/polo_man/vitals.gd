extends RefCounted

signal changed
signal countdown_changed

const Buff := preload("res://characters/polo_man/consumable_buff.gd")

const TREATMENT_PER_SECOND := 7.0
const BASE_CAP := 100.0
const SPRINT_DRAIN := 10.0
const STAMINA_RECOVERY := 16.0
const EXHAUSTED_RECOVERY := 13.0
const RECOVERY_DELAY := 0.8
const FOCUS_DRAIN := 12.5
const FOCUS_RECOVERY := 4.0

var armor := preload("res://characters/armor/body_armor.gd").new()
var health := BASE_CAP
var stamina := BASE_CAP
var focus := BASE_CAP
var extra_health := 0.0
var extra_stamina := 0.0
var extra_focus := 0.0
var focus_cap: float:
	get: return BASE_CAP + extra_focus
var stamina_cap: float:
	get: return BASE_CAP + extra_stamina
var breath_phase := 0.0
var fatigue: float:
	get: return 1.0 - stamina / stamina_cap
var exhausted := false:
	set(value):
		if exhausted == value:
			return
		exhausted = value
		breath_phase = 0.0
var _treatment_remaining := 0.0
var _rest_delay := 0.0
var _capacity_bonus := Vector2.ZERO
var _effects: Array[Buff] = [null, null, null]
var _remaining := PackedFloat64Array([0, 0, 0])
var _next_expiry := INF
var _recovery := Vector2.ONE


func set_extra_capacity(health_bonus: float, stamina_bonus: float) -> void:
	_capacity_bonus = Vector2(maxf(0.0, health_bonus), maxf(0.0, stamina_bonus))
	_recalculate()


func consume(effect: Buff) -> void:
	_effects[effect.slot] = effect
	_remaining[effect.slot] = effect.duration
	_recalculate()


func seconds_left(slot: Buff.Slot) -> int:
	return ceili(_remaining[slot])


func _recalculate() -> void:
	var capacity := Vector3i.ZERO
	var recovery_percent := Vector2i.ZERO
	_next_expiry = INF
	for slot in _effects.size():
		var effect := _effects[slot]
		if effect:
			capacity += effect.capacity
			recovery_percent += effect.recovery_percent
			_next_expiry = minf(_next_expiry, _remaining[slot])
	extra_health = capacity.x + _capacity_bonus.x
	extra_stamina = capacity.y + _capacity_bonus.y
	extra_focus = capacity.z
	_recovery = Vector2.ONE + Vector2(recovery_percent) / 100.0
	health = minf(health, BASE_CAP + extra_health)
	stamina = minf(stamina, stamina_cap)
	focus = minf(focus, focus_cap)
	if stamina == stamina_cap:
		exhausted = false
	changed.emit()


func restore(health_amount: float, stamina_amount: float) -> void:
	var next_health := minf(health + maxf(0.0, health_amount), BASE_CAP + extra_health)
	var next_stamina := minf(stamina + maxf(0.0, stamina_amount), stamina_cap)
	if health == next_health and stamina == next_stamina:
		return
	health = next_health
	stamina = next_stamina
	if stamina == stamina_cap:
		exhausted = false
	changed.emit()


func start_treatment(amount: float) -> void:
	if health > 0:
		_treatment_remaining = clampf(_treatment_remaining + amount, 0.0, BASE_CAP + extra_health - health)


func take_damage(amount: float, gun: Texture2D = null) -> void:
	amount = armor.damage_after_hit(amount, gun)
	var next := maxf(health - maxf(0.0, amount), 0.0)
	if next != health:
		health = next
		if health == 0:
			_treatment_remaining = 0.0
		changed.emit()


func advance(delta: float, ran: bool, focus_seconds := 0.0, real_seconds := -1.0) -> void:
	var elapsed := delta if real_seconds < 0.0 else real_seconds
	# Split at expiration so recovery uses the rate effective on each side.
	while _next_expiry <= elapsed:
		var step := _next_expiry
		var fraction := step / elapsed if elapsed > 0.0 else 0.0
		_advance_meters(delta * fraction, ran, focus_seconds * fraction)
		_tick_effects(step)
		_recalculate()
		delta *= 1.0 - fraction
		focus_seconds *= 1.0 - fraction
		elapsed -= step
	if _next_expiry < INF:
		_tick_effects(elapsed)
		_next_expiry -= elapsed
	_advance_meters(delta, ran, focus_seconds)


func _tick_effects(seconds: float) -> void:
	var countdown_advanced := false
	for slot in _effects.size():
		if _effects[slot]:
			var before := ceili(_remaining[slot])
			_remaining[slot] -= seconds
			countdown_advanced = countdown_advanced or before != ceili(_remaining[slot])
			if _remaining[slot] <= 0.0:
				_effects[slot] = null
	if countdown_advanced:
		countdown_changed.emit()


func _advance_meters(delta: float, ran: bool, focus_seconds: float) -> void:
	if _treatment_remaining > 0.0:
		var portion := minf(TREATMENT_PER_SECOND * delta, _treatment_remaining)
		_treatment_remaining -= portion
		restore(portion, 0.0)
		if health >= BASE_CAP + extra_health:
			_treatment_remaining = 0.0
	if focus_seconds > 0.0:
		focus = maxf(0.0, focus - FOCUS_DRAIN * focus_seconds)
		changed.emit()
	elif focus < focus_cap:
		focus = minf(focus_cap, focus + FOCUS_RECOVERY * _recovery.y * delta)
		changed.emit()
	if ran and not exhausted:
		stamina = maxf(0.0, stamina - armor.sprint_drain(SPRINT_DRAIN) * delta)
		exhausted = stamina <= 0.0
		_rest_delay = RECOVERY_DELAY
		changed.emit()
	else:
		var rest := minf(delta, _rest_delay)
		_rest_delay -= rest
		if stamina < stamina_cap and delta > rest:
			var rate := EXHAUSTED_RECOVERY if exhausted else STAMINA_RECOVERY
			restore(0.0, rate * _recovery.x * (delta - rest))
		if exhausted:
			breath_phase += delta * lerpf(1.0, 1.65, fatigue)
			if breath_phase >= 1.0:
				breath_phase = fmod(breath_phase, 1.0)
