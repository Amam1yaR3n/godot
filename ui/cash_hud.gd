extends HBoxContainer

const Wallet := preload("res://characters/polo_man/wallet.gd")
const AmountChange := preload("res://ui/amount_change.gd")

@onready var _balance: Label = $Balance
@onready var _change: AmountChange = $Icon/Change
@onready var _cash_received: AudioStreamPlayer = $CashReceived
@onready var _cash_spent: AudioStreamPlayer = $CashSpent


# Keep the live HBox in charge of layout and the animated amount. On mobile
# the settled icon, outline and digits can be submitted as a single native-resolution texture.
var _cache: SubViewport
var _snapshot: Sprite2D
var _cached_icon: TextureRect
var _cached_balance: Label
var _cache_pending := false


func bind(wallet: Wallet) -> void:
	_change.bind(_balance, wallet.balance)
	if _cache:
		_request_cache()
	wallet.balance_changed.connect(_on_balance_changed)


func _on_balance_changed(balance: int) -> void:
	if balance == _change.total:
		return
	var sound := _cash_received if balance > _change.total else _cash_spent
	if not sound.playing:
		sound.play()
	_change.present(balance, true)


func _ready() -> void:
	if not (OS.has_feature("web") and "--mobile-web-budget" in OS.get_cmdline_user_args()):
		return
	_cache = SubViewport.new()
	_cache.disable_3d = true
	_cache.transparent_bg = true
	_cache.gui_disable_input = true
	_cache.world_2d = World2D.new()
	_cache.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(_cache)
	_cached_icon = TextureRect.new()
	_cached_icon.texture_filter = $Icon.texture_filter
	_cached_icon.stretch_mode = $Icon.stretch_mode
	_cache.add_child(_cached_icon)
	_cached_balance = _balance.duplicate(0) as Label
	_cache.add_child(_cached_balance)
	_snapshot = Sprite2D.new()
	_snapshot.centered = false
	_snapshot.texture = _cache.get_texture()
	_snapshot.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	var blend := CanvasItemMaterial.new()
	blend.blend_mode = CanvasItemMaterial.BLEND_MODE_PREMULT_ALPHA
	_snapshot.material = blend
	_snapshot.hide()
	add_child(_snapshot)
	for item: Control in [self, $Icon, _balance]:
		item.item_rect_changed.connect(_request_cache)
	_balance.theme_changed.connect(_request_cache)
	visibility_changed.connect(_request_cache)
	_change.visibility_changed.connect(_request_cache)
	get_viewport().size_changed.connect(_request_cache)
	_request_cache()


func _request_cache() -> void:
	if not _cache_pending:
		_cache_pending = true
		_refresh_cache.call_deferred()


func _refresh_cache() -> void:
	_cache_pending = false
	if not is_inside_tree():
		return
	var settled := is_visible_in_tree() and not _change.visible and not _balance.text.is_empty()
	_snapshot.visible = settled
	# Canvas visibility suppresses the original draw commands while preserving
	# the HBox minimum size and the local visibility of the animated label.
	var icon: TextureRect = $Icon
	RenderingServer.canvas_item_set_visible(icon.get_canvas_item(), icon.visible and not settled)
	RenderingServer.canvas_item_set_visible(_balance.get_canvas_item(), _balance.visible and not settled)
	if not settled:
		return
	var screen := get_viewport().get_stretch_transform() * get_global_transform_with_canvas()
	var outline := _balance.get_theme_constant("outline_size")
	var bounds := screen * icon.get_rect().merge(_balance.get_rect().grow(outline))
	var first := bounds.position.floor()
	_cache.size = Vector2i(bounds.end.ceil() - first).max(Vector2i.ONE)
	_cache.oversampling_override = get_viewport().get_oversampling()
	_cache.canvas_transform = Transform2D(screen.x, screen.y, screen.origin - first)
	_cached_icon.texture = icon.texture
	_cached_icon.position = icon.position
	_cached_icon.size = icon.size
	_cached_balance.text = _balance.text
	_cached_balance.position = _balance.position
	_cached_balance.size = _balance.size
	_snapshot.transform = screen.affine_inverse() * Transform2D(0.0, first)
	_cache.render_target_update_mode = SubViewport.UPDATE_ONCE
