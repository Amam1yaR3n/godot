extends RefCounted

enum Stage { PENDING, INVITED_UNREAD, INVITED, JOB_UNREAD, JOB, DONE_UNREAD, DONE, JEWELRY_UNREAD, JEWELRY, INTEL_UNREAD, INTEL, FREE_TIP_CLAIMED }

const CONTACT := "伊内丝·维加"
const PLACE := "反面唱片行"
const ELIAS_PLACE := "回线渔具铺"
const SHOP := "阳光便利店"
const SHOP_PIN := Vector2(-244, 4738)
const JEWELER := "喜鹊二手银饰店"
const JEWELER_PIN := Vector2(-7580, 10715)
const SECOND_BRIEFING := [
	"上次那笔账清了。这回换点有分量的。盐草甸路的喜鹊二手银饰店，带件首饰回来，我照价收。",
	"店里有保安。听我一句，先去枪店升级装备。首饰在展柜里，得先打碎玻璃才能拿。",
	"货带回这张桌子，卖给我才算交单。往后我手里有好东西的消息，也给你留一份。",
]
const BRIEFING := [
	"把门带上。第一单，海角商业步行街那家阳光便利店。我要它收银台里的钱。",
	"先清掉摄像头目标。准星停在店员身上，就会触发交钱。柜台出现「拿取钞捆」，你就能收钱。",
	"要是店员死了，你得自己开收银机。两星的「抢劫」会变成三星的「杀人抢劫」。这笔账你自己算。",
]


static func unread(stage: Stage) -> bool:
	return stage in [Stage.INVITED_UNREAD, Stage.JOB_UNREAD, Stage.DONE_UNREAD, Stage.JEWELRY_UNREAD, Stage.INTEL_UNREAD]


static func active(stage: Stage) -> bool:
	return stage in [Stage.JOB_UNREAD, Stage.JOB]


static func jewelry_job(stage: Stage) -> bool:
	return stage in [Stage.JEWELRY_UNREAD, Stage.JEWELRY]
