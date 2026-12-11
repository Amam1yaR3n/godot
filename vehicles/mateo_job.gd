extends RefCounted

enum Stage { FIRST_MEETING, PICKUP_UNREAD, PICKUP, RETURN_UNREAD, RETURN_READ, CLEARED, TRACKER_UNREAD, TRACKER, SOLD_UNREAD, SOLD }

const PARKING := NodePath("Objects/MateoCurb")
const MODEL := preload("res://vehicles/retro_microcar/RetroMicrocar.tscn")
const PARKING_LABEL := "市政区路边车位"
const CALLBACK := "车收到了。回洗衣房一趟。"
const BRIEFING := [
	"进来，把门带上。城里的喷漆店都是我的。你开得进门，各种车我都收。车打哪儿来，我一句也不问。",
	"有些车身上挂着追踪器。手机里的「AI爽窥」对着车一扫，有没有、什么级别，都看得见。",
	"带追踪器的车麻烦。我的人有办法，可你刚进门，我得先看看你办事。",
	"市政区五金店对面，路边那辆珊瑚红的「小杏仁」。我要的就是那一辆。给你发个定位，开走它，随便挑一家喷漆店卖掉。",
]
const DEBRIEF := [
	"做得不错。车到了，账也清了。我的人现在认得你了。",
	"往后碰上普通追踪器，照样开进我的店。登记也好，卖车也好，他们会处理。高级的先别碰。",
	"下一辆你自己挑。用「AI爽窥」扫到一辆带普通追踪器的车，就把那辆开到我任意一家店卖掉。",
]


static func tracker_job(stage: Stage) -> bool:
	return stage in [Stage.TRACKER_UNREAD, Stage.TRACKER]


static func unread(stage: Stage) -> bool:
	return stage in [Stage.PICKUP_UNREAD, Stage.RETURN_UNREAD, Stage.TRACKER_UNREAD, Stage.SOLD_UNREAD]


static func awaiting_car(stage: Stage) -> bool:
	return stage == Stage.PICKUP_UNREAD or stage == Stage.PICKUP
