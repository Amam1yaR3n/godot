extends "res://ui/dialogue/dialogue_panel.gd"

signal sale_requested
signal intel_requested

var leave: Button
var status: Label
var sale: Button
var intel: Button


func configure(speaker: String, portrait_texture: Texture2D, intel_name: String, price: int, buys_jewelry: bool) -> void:
	build(speaker, portrait_texture, Rect2(22, 4, 54, 64))
	status = line
	leave = back_button
	status.text = "想打听点什么？"
	if buys_jewelry:
		sale = reply(replies, "出售珠宝", sale_requested.emit)
	intel = reply(replies, "购买%s情报　$%d" % [intel_name, price], intel_requested.emit)
	price_color(intel, true)
	fit()
