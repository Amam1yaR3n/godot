extends VBoxContainer

const Goods := preload("res://buildings/jewelry/stolen_goods.gd")

const AmountChange := preload("res://ui/amount_change.gd")

@onready var amount: Label = $Common/Amount
@onready var gain: AmountChange = $Common/Icon/Gain
@onready var rare: HBoxContainer = $Rare

var _pending := -1
var _rare_motion: Tween


func bind(goods: Goods) -> void:
	goods.common_value_changed.connect(_on_common_value)
	goods.rare_collected.connect(_on_rare_collected)
	var initial: int = goods.bag.get(Goods.COMMON, {}).get("value", 0)
	gain.bind(amount, initial)
	gain.settled.connect(_settle_common)
	$Common.visible = initial > 0
	visible = initial > 0


func _on_common_value(total: int) -> void:
	if total == 0:
		if _rare_motion:
			_rare_motion.kill()
		_hide_rare()
	# One cabinet interaction may credit several pieces before it returns.
	if _pending < 0:
		_present_common.call_deferred()
	_pending = total


func _present_common() -> void:
	var value := _pending
	_pending = -1
	if value == gain.total:
		return
	show()
	$Common.show()
	gain.present(value)


func _settle_common() -> void:
	if gain.total == 0:
		$Common.hide()
		visible = rare.visible


func _on_rare_collected(item_name: String, icon: String) -> void:
	if _rare_motion:
		_rare_motion.kill()
	var texture := Goods.Treasures.texture(icon)
	$Rare/Icon.texture = texture
	$Rare/Icon.custom_minimum_size = texture.get_size() * 0.25
	$Rare/Name.text = item_name
	rare.modulate.a = 1.0
	rare.show()
	show()
	_rare_motion = create_tween().set_pause_mode(Tween.TWEEN_PAUSE_PROCESS).set_ignore_time_scale(true)
	_rare_motion.tween_interval(1.8)
	_rare_motion.tween_property(rare, "modulate:a", 0.0, 0.22)
	_rare_motion.tween_callback(_hide_rare)


func _hide_rare() -> void:
	rare.hide()
	visible = $Common.visible
