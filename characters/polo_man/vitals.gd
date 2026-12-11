extends RefCounted

signal changed
signal countdown_changed

const Buff := preload("res://characters/polo_man/consumable_buff.gd")

const Medicine := preload("res://characters/polo_man/medicine_catalog.gd")
const HEALTH_DELAY := 8.0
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
var health_cap: float:
	get: return BASE_CAP + extra_health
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
var _health_wait := 0.0
var _medicine_time: Dictionary[String, float] = {}
var _strongest: Dictionary[String, float] = {}
var _medicine_expiry := INF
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


func use_medicine(id: String) -> void:
	if health <= 0.0 or not Medicine.stock.has(id):
		return
	var dose: Medicine.Dose = Medicine.stock[id]
	health = minf(health_cap, health + health_cap * dose.recovery.x / 100.0)
	stamina = minf(stamina_cap, stamina + stamina_cap * dose.recovery.y / 100.0)
	focus = minf(focus_cap, focus + focus_cap * dose.recovery.z / 100.0)
	if dose.clears_exhaustion or stamina >= stamina_cap:
		exhausted = false
	if dose.seconds > 0.0:
		_medicine_time[id] = dose.seconds
		_refresh_medicine()
	changed.emit()


func _refresh_medicine() -> void:
	_medicine_expiry = INF
	_strongest.clear()
	for id: String in _medicine_time:
		_medicine_expiry = minf(_medicine_expiry, _medicine_time[id])
		var dose: Medicine.Dose = Medicine.stock[id]
		for key: String in dose.effects:
			_strongest[key] = maxf(_strongest.get(key, 0.0), dose.effects[key])


func take_damage(amount: float, gun: Texture2D = null) -> void:
	if health <= 0.0:
		return
	amount = armor.damage_after_hit(amount, gun)
	if amount <= 0.0:
		return
	var guard: float = _strongest.get("guard", 0.0)
	var shield: float = _strongest.get("shield", 0.0)
	if shield > guard:
		_medicine_time.erase("shield")
		_refresh_medicine()
	var next := maxf(0.0, health - amount * (1.0 - maxf(guard, shield)))
	_health_wait = HEALTH_DELAY
	if next <= 0.0 and _strongest.has("fatal"):
		next = health_cap * _strongest["fatal"]
		_medicine_time.erase("critical")
		_refresh_medicine()
	health = next
	if health <= 0.0:
		_medicine_time.clear()
		_refresh_medicine()
	changed.emit()


func advance(delta: float, ran: bool, focus_seconds := 0.0, real_seconds := -1.0) -> void:
	var elapsed := delta if real_seconds < 0.0 else real_seconds
	if elapsed <= 0.0:
		_advance_meters(delta, ran, focus_seconds, 0.0)
		return
	# Split at expiration so recovery uses the rate effective on each side.
	while elapsed > 0.0:
		var step := minf(elapsed, minf(_next_expiry, _medicine_expiry))
		var fraction := step / elapsed
		_advance_meters(delta * fraction, ran, focus_seconds * fraction, step)
		if _next_expiry < INF:
			_tick_effects(step)
			_next_expiry -= step
			if _next_expiry <= 0.0:
				_recalculate()
		if _medicine_expiry < INF:
			for id: String in _medicine_time:
				_medicine_time[id] -= step
			_medicine_expiry -= step
			if _medicine_expiry <= 0.0:
				for id: String in _medicine_time.keys():
					if _medicine_time[id] <= 0.0:
						_medicine_time.erase(id)
				_refresh_medicine()
		delta *= 1.0 - fraction
		focus_seconds *= 1.0 - fraction
		elapsed -= step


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


func _advance_meters(delta: float, ran: bool, focus_seconds: float, real_seconds: float) -> void:
	var eligible := maxf(0.0, real_seconds - _health_wait)
	_health_wait = maxf(0.0, _health_wait - real_seconds)
	if eligible > 0.0 and health > 0.0 and health < health_cap * 0.5:
		health = minf(health_cap * 0.5, health + eligible * health_cap * 0.01 * (1.0 + _strongest.get("health_rate", 0.0)))
		changed.emit()
	if focus_seconds > 0.0:
		focus = maxf(0.0, focus - FOCUS_DRAIN * focus_seconds * (1.0 - _strongest.get("focus_drain", 0.0)))
		changed.emit()
	elif focus < focus_cap:
		focus = minf(focus_cap, focus + FOCUS_RECOVERY * _recovery.y * (1.0 + _strongest.get("focus_rate", 0.0)) * delta)
		changed.emit()
	if ran and not exhausted:
		stamina = maxf(0.0, stamina - armor.sprint_drain(SPRINT_DRAIN) * (1.0 - _strongest.get("sprint", 0.0)) * delta)
		exhausted = stamina <= 0.0
		_rest_delay = RECOVERY_DELAY
		changed.emit()
	else:
		_rest_delay = minf(_rest_delay, RECOVERY_DELAY - _strongest.get("rest", 0.0))
		var rest := minf(delta, _rest_delay)
		_rest_delay -= rest
		if stamina < stamina_cap and delta > rest:
			var rate := EXHAUSTED_RECOVERY if exhausted else STAMINA_RECOVERY
			restore(0.0, rate * _recovery.x * (1.0 + _strongest.get("stamina_rate", 0.0)) * (delta - rest))
		if exhausted:
			breath_phase += delta * lerpf(1.0, 1.65, fatigue)
			if breath_phase >= 1.0:
				breath_phase = fmod(breath_phase, 1.0)
