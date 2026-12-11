extends VBoxContainer

signal notice_changed(message: String)

const Registry := preload("res://vehicles/vehicle_registry.gd")
const AUTHOR := "137429365"
const VIDEO := "BV16U1TzQERZ"

@onready var profile: Button = %Profile
@onready var watch: Button = %Watch
@onready var bmw: Button = %Bmw
@onready var gatling: Button = %Gatling
@onready var sign_in: Button = %SignIn
var registry: Registry
var _pending := ""
var _request_id := 0
var _on_verified: JavaScriptObject
var _on_error: JavaScriptObject


func _ready() -> void:
	if OS.has_feature("web"):
		_on_error = JavaScriptBridge.create_callback(_show_notice)
		_on_verified = JavaScriptBridge.create_callback(_verified)
	profile.pressed.connect(_navigate.bind("space", AUTHOR, "https://space.bilibili.com/" + AUTHOR))
	watch.pressed.connect(_navigate.bind("video", VIDEO, "https://www.bilibili.com/video/" + VIDEO + "/"))
	bmw.pressed.connect(_request.bind("bmw"))
	gatling.pressed.connect(_request.bind("gatling"))
	sign_in.pressed.connect(_request.bind("daily"))
	visibility_changed.connect(_visibility_changed)
	$DayTimer.timeout.connect(_refresh)


func bind_registry(value: Registry) -> void:
	registry = value
	_refresh()


func _visibility_changed() -> void:
	_pending = ""
	_request_id += 1
	notice_changed.emit("")
	_refresh()


func _refresh() -> void:
	if not registry or not is_visible_in_tree():
		$DayTimer.stop()
		return
	var owns_car := registry.rewards.has("bmw")
	var owns_gun := registry.rewards.has("gatling_ammo")
	var skip := Registry.skip_interaction_verification()
	var unlocked := skip or registry.check_in_unlocked()
	var signed_today := int(registry.rewards.get("check_in_day", -1)) >= Registry.check_in_day(Time.get_unix_time_from_system())
	bmw.text = "已领取" if owns_car else ("领取" if skip else "点赞领取")
	gatling.text = "已领取" if owns_gun else ("领取" if skip else "投币并收藏领取")
	sign_in.text = "今日已签到" if signed_today else ("签到领取" if unlocked else "关注并签到")
	bmw.disabled = owns_car or not _pending.is_empty()
	gatling.disabled = owns_gun or not _pending.is_empty()
	sign_in.disabled = signed_today or not _pending.is_empty()
	if signed_today and $DayTimer.is_stopped():
		$DayTimer.start()
	elif not signed_today:
		$DayTimer.stop()


func _request(kind: String) -> void:
	if not registry or not _pending.is_empty():
		return
	if Registry.skip_interaction_verification() or (kind == "daily" and registry.check_in_unlocked()):
		_claim(kind, false)
		return
	if OS.has_feature("web"):
		var browser := JavaScriptBridge.get_interface("window")
		if browser.keyLentoCheckReward != null:
			_pending = kind
			_request_id += 1
			_refresh()
			_show_notice(["正在验证互动…"])
			browser.keyLentoCheckReward(kind, VIDEO, _request_id, _on_verified)
			return
	_show_notice(["请在哔哩哔哩内打开游戏并验证互动"])


func _verified(args: Array) -> void:
	if args.size() != 3 or int(args[0]) != _request_id or _pending.is_empty():
		return
	var kind := _pending
	_pending = ""
	if args[1] == true:
		_claim(kind, true)
	else:
		_show_notice([args[2]])
		_refresh()


func _claim(kind: String, verified: bool) -> void:
	match kind:
		"bmw": _show_notice([registry.claim_reward_bmw()])
		"gatling": _show_notice([registry.claim_reward_gatling()])
		"daily": _show_notice([registry.claim_check_in(verified)])
	_refresh()


func _navigate(kind: String, id: String, url: String) -> void:
	notice_changed.emit("")
	if OS.has_feature("web"):
		var browser := JavaScriptBridge.get_interface("window")
		if browser.keyLentoNavigate != null:
			browser.keyLentoNavigate(kind, id, url, _on_error)
			return
	if OS.shell_open(url) != OK:
		_show_notice(["打开失败，请重试"])


func _show_notice(args: Array) -> void:
	if is_visible_in_tree():
		notice_changed.emit(str(args[0]))
