extends "res://ui/phone/phone_page.gd"

const MEMBER_CARDS := preload("res://ui/phone/buckme_cards.png")
const ACCOUNT_PORTRAIT := preload("res://characters/polo_man/front.png")
const Wallet := preload("res://characters/polo_man/wallet.gd")
const Estate := preload("res://ui/phone/estate_app.gd")
const ICONS := preload("res://ui/phone/app_icons.png")
var wallet: Wallet
var _card_style := StyleBoxFlat.new()


func bind_wallet(account: Wallet) -> void:
	wallet = account
	wallet.bank_changed.connect(_account_changed)
	wallet.membership_changed.connect(_account_changed)


func _account_changed(_balance: int) -> void:
	if is_visible_in_tree():
		queue_redraw()


func _draw() -> void:
	var font := get_theme_default_font()
	var purple := Color("#653787")
	var cell := ICONS.get_height()
	draw_texture_rect_region(ICONS, Rect2(19, 29, 20, 20), Rect2(4 * cell, 0, cell, cell))
	draw_string(font, Vector2(43, 44), "buckme", HORIZONTAL_ALIGNMENT_LEFT, -1, 14, purple)
	draw_circle(Vector2(124, 39), 8, Color("#c9bbd4"))
	draw_texture_rect_region(ACCOUNT_PORTRAIT, Rect2(118, 33, 12, 12), Rect2(24, 3, 32, 32))
	var tier := wallet.membership_tier if wallet else 0
	if tier == 0:
		_draw_standard_card(font)
	else:
		draw_texture_rect_region(MEMBER_CARDS, Rect2(15, 59, 120, 81), Rect2((tier - 1) * 120, 0, 120, 81))
		draw_string(font, Vector2(24, 121), "活期账户", HORIZONTAL_ALIGNMENT_LEFT, -1, 8, Color("#e0d9c8"))
		_draw_balance(font, 133, 14, 98)
	if wallet:
		_draw_membership(font, purple)


func _draw_standard_card(font: Font) -> void:
	_card_style.bg_color = Color("#51306e")
	_card_style.set_corner_radius_all(8)
	draw_style_box(_card_style, Rect2(15, 59, 120, 81))
	_card_style.bg_color = Color("#76449a")
	_card_style.set_corner_radius_all(7)
	draw_style_box(_card_style, Rect2(17, 61, 116, 77))
	draw_colored_polygon(PackedVector2Array([Vector2(18, 70), Vector2(27, 62), Vector2(107, 62),
			Vector2(52, 137), Vector2(24, 137), Vector2(18, 131)]), Color("#804ca1"))
	draw_string(font, Vector2(23, 120), "b", HORIZONTAL_ALIGNMENT_LEFT, -1, 62, Color("#9964b1"))
	draw_line(Vector2(25, 103), Vector2(48, 98), Color("#9964b1"), 3)
	draw_string(font, Vector2(24, 77), "buckme", HORIZONTAL_ALIGNMENT_LEFT, -1, 10, Color.WHITE)
	_draw_balance(font, 106, 16, 103)
	_card_style.bg_color = Color("#ba90ca")
	draw_style_box(_card_style, Rect2(23, 114, 104, 18))
	_card_style.bg_color = Color("#754590")
	draw_style_box(_card_style, Rect2(24, 115, 102, 16))
	draw_rect(Rect2(30, 120, 9, 6), Color("#d7bbe0"), false, 1)
	draw_line(Vector2(30, 122), Vector2(38, 122), Color("#d7bbe0"))
	draw_string(font, Vector2(43, 127), "活期账户", HORIZONTAL_ALIGNMENT_LEFT, 76, 9, Color.WHITE)


func _draw_balance(font: Font, baseline: int, amount_size: int, available_width: int) -> void:
	var balance := Estate.money(wallet.bank_balance if wallet else 0)
	while amount_size > 6 and font.get_string_size(balance, HORIZONTAL_ALIGNMENT_LEFT, -1, amount_size).x > available_width:
		amount_size -= 1
	draw_string(font, Vector2(23, baseline), balance, HORIZONTAL_ALIGNMENT_RIGHT, available_width, amount_size, Color("#ceefd6"))


func _draw_membership(font: Font, ink: Color) -> void:
	var tier := wallet.membership_tier
	var names := ["普通账户", "银湾会员", "金岸贵宾会员", "黑潮至尊会员"]
	draw_string(font, Vector2(19, 159), names[tier], HORIZONTAL_ALIGNMENT_LEFT, 111, 12, ink)
	draw_string(font, Vector2(19, 178), "累计实付", HORIZONTAL_ALIGNMENT_LEFT, 111, 9, ink)
	var spent := Estate.money(wallet.total_spent)
	var px := 12
	while px > 6 and font.get_string_size(spent, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x > 112:
		px -= 1
	draw_string(font, Vector2(19, 193), spent, HORIZONTAL_ALIGNMENT_LEFT, 112, px, Color("#246348"))
	if tier < Wallet.THRESHOLDS.size() - 1:
		var goal: int = Wallet.THRESHOLDS[tier + 1]
		draw_string(font, Vector2(19, 210), "下档门槛", HORIZONTAL_ALIGNMENT_LEFT, 40, 9, ink)
		draw_string(font, Vector2(59, 210), Estate.money(goal), HORIZONTAL_ALIGNMENT_RIGHT, 72, 9, Color("#246348"))
	if tier > 0:
		var discount: int = Wallet.PRICE_PERCENT[tier]
		draw_string(font, Vector2(19, 232), "会员价  %s 折" % String.num(discount / 10.0, 1).trim_suffix(".0"), HORIZONTAL_ALIGNMENT_LEFT, 112, 10, ink)
		draw_string(font, Vector2(19, 249), "日利率  %.2f%%" % (Wallet.DAILY_BASIS_POINTS[tier] / 100.0), HORIZONTAL_ALIGNMENT_LEFT, 112, 10, ink)
