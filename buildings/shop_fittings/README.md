# 通用商店室内资产

在 Godot 文件系统面板将下表目录里的 `.tscn` 拖到室内场景。落地物件以底边中央为原点，带脚底碰撞，沿用 SUNMART 室内的第 29 层。将它们和人物放在同一启用 Y 排序的节点下。墙饰、柜上用品和商品可以直接挂到家具上。

| 目录 | 场景数 | 内容 | 实机预览 |
| --- | ---: | --- | --- |
| [furniture](furniture) | 15 | 单节和双节墙架、洞洞板、低展示桌、斜面架、网篮、玻璃柜、双门柜和抽屉柜。含装好杂志、新书、唱片、明信片、吊卡的款式 | [陈列家具](art/display_furniture_in_game.png) |
| [counter](counter) | 16 | 提篮、篮座、叠篮、收银机（钱箱关闭和弹出两款）、刷卡机、三款装袋用品、两款结账托盘、三格收纳柜、单椅、短凳及两款废纸篓 | [入口和柜台](art/counter_and_entry_in_game.png) |
| [goods](goods) | 47 | 29 件单品，另有瓶罐、纸盒、袋装货、早餐、书刊、吊卡、护理品、布品和礼品各两排 | [商品陈列](art/merchandise_in_game.png) |
| [walls](walls) | 17 | 员工门、监控摄像头、公告板、挂钟、空调、格栅、两款灯和两款植物。海浪、柑橘、唱片三幅版画均有画芯和装框版 | [墙饰与植物](art/walls_and_plants_in_game.png) |
| [service](service) | 13 | 封箱、开箱、叠箱，空筐、叠筐、装瓶筐，空载和载货搬运车、笼车，以及拖把、水桶、折叠警示牌 | [补货与保洁](art/stock_and_cleaning_in_game.png) |

**摆货。** 将商品实例挂在墙架的 `Upper1`、`Middle1`、`Lower1` 等 Marker2D 下。双节架的第二节使用后缀 `2`。展示桌提供 `Top` 和 `Lower`，玻璃柜提供三个 `Tray` 挂点，洞洞板提供两排挂钩。陈列排的 `Full` 和 `Picked` 使用相同外框，可以原位替换。画芯挂到空相框的 `Print` 即可。[SUNMART 的实际摆放](../corner_mart/interior/SunmartInterior.tscn)

**编辑。** 在对应类别的 Python 源稿修改像素，然后用安装了 Pillow 的 Python 运行 `build.py`，即可重建共用图集和场景。运行 Godot 时以 `--script res://buildings/shop_fittings/review.gd` 可按当前项目窗口设置重拍五张验收图。造型参考和渲染帧保存在 [art](art) 中。

早餐沿用[角色随身食品](../../characters/items/everyday)，斜面架参考[报刊架](../../street_props/press/art/periodical_rack_concept.png)，周转箱、搬运车及笼车沿用现有[后勤道具](../../street_props/service)和[商业道具](../../street_props/commercial)造型。
