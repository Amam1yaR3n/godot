extends RefCounted

enum Stage { FIRST_MEETING, BANK_UNREAD, BANK, DONE_UNREAD, DONE, TAIL_UNREAD, TAIL, INTEL_UNREAD, INTEL }

const BANK_PIN := preload("res://vehicles/cash_truck/delivery_routes.gd").BLUFF
const BANK_NAME := "海湾储蓄银行"
const BRIEFING := [
	"想打听运钞车？我得先知道你能不能把活儿做完。海崖巷那家小银行，拿到保险箱里的钱，再来找我。",
	"记住这关的顺序：墙上的红色警灯是第一个目标，摄像头是第二个。顺序错了，警星马上就亮。",
	"看一眼装备栏，手雷和黏弹都带上。保险箱吃爆炸伤害，金库这单开不了。钱一到手就走。",
]


const SECOND_BRIEFING := [
	"海崖巷那笔账清了。看聊么，我给你盯上了一辆去城市银行的运钞车。",
	"跟上那辆车。金库得等押运员来开，你拿到里面的钱，这单就算成了。",
	"车厢里还有一份。想多拿，就把车也弄走。手雷、黏弹都能对后厢门造成爆炸伤害。",
]


static func tailing(stage: Stage) -> bool:
	return stage in [Stage.TAIL_UNREAD, Stage.TAIL]


static func active(stage: Stage) -> bool:
	return stage in [Stage.BANK_UNREAD, Stage.BANK]


static func unread(stage: Stage) -> bool:
	return stage in [Stage.BANK_UNREAD, Stage.DONE_UNREAD, Stage.TAIL_UNREAD, Stage.INTEL_UNREAD]
