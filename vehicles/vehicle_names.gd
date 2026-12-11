extends RefCounted

enum Tier { ORDINARY, ADVANCED, LUXURY }

# Scene filename -> [brand, model, vehicle type, tier]. Special vehicles omit the tier.
const MODELS := {
	"BeachCruiser": ["潮生车行", "海盐", "巡游自行车", Tier.ORDINARY],
	"CargoBicycle": ["潮生车行", "晨炉", "货运自行车", Tier.ORDINARY],
	"MarketCargoBicycle": ["潮生车行", "果篮", "货运自行车", Tier.ORDINARY],
	"Pedicab": ["潮生车行", "兜风", "观光三轮车", Tier.ORDINARY],
	"CompactSedan": ["棕榈汽车", "晴湾 C16", "紧凑轿车", Tier.ORDINARY],
	"YardCompactSedan": ["棕榈汽车", "晴湾 C16", "紧凑轿车", Tier.ORDINARY],
	"YardCoralSedan": ["棕榈汽车", "晴湾 C16 珊瑚版", "紧凑轿车", Tier.ORDINARY],
	"FamilyMinivan": ["棕榈汽车", "星期天", "七座商务车", Tier.ORDINARY],
	"FullsizeSedan": ["金鹭汽车", "大使", "全尺寸轿车", Tier.ORDINARY],
	"StationWagon": ["金鹭汽车", "红杉", "旅行车", Tier.ORDINARY],
	"RetroMicrocar": ["贝壳汽车", "小杏仁", "微型车", Tier.ORDINARY],
	"ExecutiveSedan": ["金鹭汽车", "领事 320L", "行政轿车", Tier.LUXURY],
	"StretchLimo": ["金鹭汽车", "大使礼宾版", "加长轿车", Tier.LUXURY],
	"MuscleCoupe": ["铜头蛇", "响尾 GT", "肌肉车", Tier.ADVANCED],
	"Roadster": ["银梭汽车", "信风 RS", "敞篷跑车", Tier.ADVANCED],
	"MidengineSupercar": ["银梭汽车", "日冕 R", "超级跑车", Tier.LUXURY],
	"Lowrider": ["金鹭汽车", "红丝绒", "低底盘巡游车", Tier.ADVANCED],
	"LamborghiniCountach": ["兰博基尼", "Countach LP 5000 QV", "超级跑车", Tier.LUXURY],
	"FerrariF40": ["法拉利", "F40", "超级跑车", Tier.LUXURY],
	"PaganiZondaCinque": ["帕加尼", "Zonda Cinque", "超级跑车", Tier.LUXURY],
	"Porsche911Dakar": ["保时捷", "911 Dakar（Rallye Design）", "拉力越野跑车", Tier.LUXURY],
	"Bmw30Csl1973": ["宝马", "3.0 CSL（1973）", "经典双门轿跑", Tier.LUXURY],
	"BentleyBacalar": ["宾利", "Mulliner Bacalar", "双座敞篷豪华跑车", Tier.LUXURY],
	"MitsuokaOrochi": ["光冈", "Orochi 大蛇", "双门跑车", Tier.LUXURY],
	"YangwangU9": ["仰望", "U9", "纯电超级跑车", Tier.LUXURY],
	"Porsche918Spyder": ["保时捷", "918 Spyder", "混合动力敞篷超跑", Tier.LUXURY],
	"LamborghiniSianFKP37": ["兰博基尼", "Sián FKP 37", "混合动力超级跑车", Tier.LUXURY],
	"MaseratiMC12": ["玛莎拉蒂", "MC12 公路版", "超级跑车", Tier.LUXURY],
	"FordGTGen2": ["福特", "GT 第二代", "超级跑车", Tier.LUXURY],
	"AstonMartinValkyrie": ["阿斯顿·马丁", "Valkyrie", "超级跑车", Tier.LUXURY],
	"BugattiChiron": ["布加迪", "Chiron", "超级跑车", Tier.LUXURY],
	"LamborghiniHuracanSterrato": ["兰博基尼", "Huracán Sterrato", "越野超级跑车", Tier.LUXURY],
	"CadillacEldoradoBiarritz": ["凯迪拉克", "Eldorado Biarritz（1959）", "经典敞篷车", Tier.LUXURY],
	"McLarenSpeedtail": ["迈凯伦", "Speedtail", "超级跑车", Tier.LUXURY],
	"MercedesG636x6": ["梅赛德斯-奔驰", "G 63 AMG 6×6", "六轮皮卡", Tier.LUXURY],
	"Pickup": ["湾岸汽车", "礁石 P150", "皮卡", Tier.ORDINARY],
	"BoatTow": ["湾岸汽车", "礁石 P150 船运版", "拖船皮卡", Tier.ADVANCED],
	"LifeguardPickup": ["湾岸汽车", "礁石 P150 救生版", "救援皮卡", Tier.ADVANCED],
	"ShortJeep": ["岬角汽车", "岩羊", "短轴越野车", Tier.ORDINARY],
	"DuneBuggy": ["岬角汽车", "沙蟹", "沙滩越野车", Tier.ORDINARY],
	"BeachATV": ["岬角汽车", "沙丘四号", "全地形车", Tier.ORDINARY],
	"SurfVan": ["大众", "T1 冲浪版", "厢式旅行车", Tier.ORDINARY],
	"CaboverCamper": ["棕榈汽车", "慢游者", "房车", Tier.ADVANCED],
	"DeliveryScooter": ["潮生车行", "蜂鸟 E3", "电动踏板车", Tier.ORDINARY],
	"DucatiSuperleggeraV4": ["杜卡迪", "Superleggera V4", "超级运动摩托", Tier.LUXURY],
	"KawasakiNinjaH2Carbon": ["川崎", "Ninja H2 Carbon", "机械增压运动摩托", Tier.LUXURY],
	"MVAgustaSuperveloce1000": ["MV Agusta", "Superveloce 1000 Serie Oro", "复古超级运动摩托", Tier.LUXURY],
	"BMWR18Transcontinental": ["宝马", "R 18 Transcontinental", "豪华旅行巡航摩托", Tier.LUXURY],
	"SportMotorcycle": ["银梭机车", "雨燕 R", "运动摩托", Tier.ADVANCED],
	"CruiserMotorcycle": ["铁湾机车", "长滩 900", "巡航摩托", Tier.ADVANCED],
	"DirtBike": ["铁湾机车", "跳石 250", "越野摩托", Tier.ORDINARY],
	"SidecarMotorcycle": ["铁湾机车", "老搭档", "边三轮摩托", Tier.ORDINARY],
	"MarinaCart": ["湾岸电机", "栈桥", "电动接驳车", Tier.ORDINARY],
	"GolfCart": ["湾岸电机", "球童", "高尔夫球车", Tier.ORDINARY],
	"IslandTaxi": ["棕榈汽车", "晴湾 C16 巡游版", "出租车", Tier.ORDINARY],
	"SheriffCruiser": ["棕榈汽车", "晴湾 C16 警用版", "巡逻车", Tier.ADVANCED],
	"ArmoredCruiser": ["岬角汽车", "铁盾", "装甲警车", Tier.ADVANCED],
	"IslandBus": ["棕榈客车", "环岛七号", "城市公交", Tier.ADVANCED],
	"WoodenTrolley": ["棕榈客车", "老街", "观光巴士", Tier.ADVANCED],
	"BoxAmbulance": ["湾岸汽车", "生命线", "救护车", Tier.ADVANCED],
	"IslandFireEngine": ["铆钉重工", "火线 P3", "泵浦消防车", Tier.ADVANCED],
	"DeliveryVan": ["湾岸汽车", "穿巷", "货运面包车", Tier.ORDINARY],
	"PostalStepVan": ["湾岸汽车", "绿信封", "邮递车", Tier.ADVANCED],
	"IceCreamVan": ["贝壳汽车", "旋顶", "冰淇淋车", Tier.ORDINARY],
	"BroadcastVan": ["湾岸汽车", "现场一号", "电视转播车", Tier.ADVANCED],
	"FlatbedTow": ["铆钉重工", "托举者", "平板救援车", Tier.ADVANCED],
	"ReeferTruck": ["铆钉重工", "冷锋 R8", "冷藏货车", Tier.ADVANCED],
	"CashTruck": ["铆钉重工", "金库", "运钞车", Tier.ADVANCED],
	"RefuseTruck": ["铆钉重工", "铁胃", "压缩垃圾车", Tier.ADVANCED],
	"StreetSweeper": ["湾岸电机", "双旋", "扫街车", Tier.ADVANCED],
	"BucketTruck": ["铆钉重工", "长臂", "高空作业车", Tier.ADVANCED],
	"ElectricForklift": ["铆钉重工", "蚁力 E2", "电动叉车", Tier.ORDINARY],
	"HarborTractor": ["铆钉重工", "引航", "港区牵引车", Tier.ADVANCED],
	"HarborTug": ["铆钉重工", "引航冷链版", "牵引车组", Tier.ADVANCED],
	"TipperTruck": ["铆钉重工", "石斗", "自卸货车", Tier.ADVANCED],
	"NurseryTractor": ["禾田农机", "青苗 504", "拖拉机", Tier.ORDINARY],
	"Bumblebee": ["大众", "甲壳虫「大黄蜂」", "轿车"],
	"OptimusPrime": ["福莱纳", "擎天柱 G1", "牵引车"],
	"OptimusConvoy": ["福莱纳", "擎天柱 G1 银厢版", "半挂车组"],
	"Batmobile1989": ["韦恩企业", "蝙蝠车 1989", "特种跑车"],
	"HellCycle": ["复仇之灵", "地狱火", "烈焰摩托"],
	"FlyingNimbus": ["花果山", "筋斗云", "飞行坐骑"],
	"MagicCarpet": ["阿格拉巴", "魔毯", "飞行坐骑"],
	"WitchBroom": ["月桂工坊", "夜航", "飞天扫帚"],
	"RedHare": ["西凉马场", "赤兔", "战马"],
	"Chocobo": ["陆行鸟牧场", "陆行鸟", "鸟类坐骑"],
}


static func tier(vehicle: VehicleChassis) -> int:
	if vehicle.condition.invulnerable:
		return -1
	return scene_tier(vehicle.scene_file_path)


static func scene_tier(scene_path: String) -> int:
	var identity: Array = MODELS.get(scene_path.get_file().get_basename(), [])
	return identity[3] if identity.size() > 3 else Tier.ORDINARY


static func model_name(vehicle: VehicleChassis) -> String:
	var key := vehicle.scene_file_path.get_file().get_basename()
	return MODELS.get(key, ["", key])[1]
