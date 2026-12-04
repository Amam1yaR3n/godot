extends HBoxContainer

const Wallet := preload("res://characters/polo_man/wallet.gd")
const GAIN_COLOR := Color("#abe392")
const LOSS_COLOR := Color("#fa9185")
const LOSS_OUTLINE := Color("#46242a")

@onready var _balance: Label = $Balance
@onready var _change: Label = $Icon/Change
@onready var _cash_received: AudioStreamPlayer = $CashReceived
@onready var _cash_spent: AudioStreamPlayer = $CashSpent
var _last_balance: int
var _displayed_change := 0
var _motion: Tween


func bind(wallet: Wallet) -> void:
	_last_balance = wallet.balance
	_balance.text = "$%d" % _last_balance
	wallet.balance_changed.connect(_on_balance_changed)


func _on_balance_changed(balance: int) -> void:
	var difference := balance - _last_balance
	_last_balance = balance
	_balance.text = "$%d" % balance
	if difference == 0:
		return
	var sound := _cash_received if difference > 0 else _cash_spent
	if not sound.playing:
		sound.play()

	var continuing := _change.visible and signi(difference) == signi(_displayed_change)
	_displayed_change = _displayed_change + difference if continuing else difference
	_change.text = ("+$%d" if difference > 0 else "−$%d") % absi(_displayed_change)
	_change.add_theme_color_override("font_color", GAIN_COLOR if difference > 0 else LOSS_COLOR)
	_change.add_theme_color_override("font_outline_color", _balance.get_theme_color("font_outline_color") if difference > 0 else LOSS_OUTLINE)
	if _motion:
		_motion.kill()
	_change.show()
	_change.self_modulate.a = 1.0
	# Shop interiors disable street processing, but their wallet stays live.
	_motion = create_tween().set_pause_mode(Tween.TWEEN_PAUSE_PROCESS).set_ignore_time_scale(true)
	if DisplayServer.accessibility_should_reduce_animation():
		_change.offset_transform_position.y = 0.0
	else:
		if not continuing:
			_change.offset_transform_position.y = 5.0 * signi(difference)
		_motion.tween_property(_change, "offset_transform_position:y", 0.0, 0.16).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	_motion.tween_interval(0.85)
	_motion.tween_property(_change, "self_modulate:a", 0.0, 0.20)
	_motion.tween_callback(_change.hide)
