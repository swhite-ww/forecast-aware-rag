# static_kb_v2 来源清单（按《KB构建手册_v2》修订）

对应 `data/static_kb_v2_draft.json`（139 条）。上一版 103 条已备份为 `data/static_kb_v2_draft.v1_103.bak.json`。

## 一、入库依据

| 来源 | 用途 | 链接 |
| --- | --- | --- |
| 广西壮族自治区文化和旅游厅《2025年4A级以上旅游景区名录表》（截至 2025-07，全区 344 条） | 手册第三节唯一入库依据；名录序号、等级、所在县区均取自此表 | https://m.sohu.com/a/923392687_121123831/ |
| 广西 2021 年 A 级旅游景区名录表（截至 2021 年底） | 北海市 3A 条目的入库依据（`list_version` = 2021-12） | http://wlt.gxzf.gov.cn/zfxxgk/fdzdgknr/tzgg/t11739994.shtml |
| 广西壮族自治区 3A 级旅游景区一览表 | 核对北海 3A 条目的地址与面积 | http://wlt.gxzf.gov.cn/ztzl/rdjj/gxajlyjq/t19045601.shtml |

> 2025 名录表原表含「（最佳）适宜游览的时间段」一列。该列内容**全部未采用**，只取序号、景区名称、所在地市、所在县区、等级五列——采用即违反手册第一铁律。

## 二、按手册剔除的 9 条

| 市 | 条目 | 原因 |
| --- | --- | --- |
| 桂林市 | 桂林穿山景区 | 2021表为4A，不在2025名单 |
| 桂林市 | 桂林罗山湖玛雅水上乐园景区 | 不在2025名单 |
| 桂林市 | 阳朔图腾古道-聚龙潭景区 | 不在2025名单 |
| 桂林市 | 桂林龙胜温泉旅游度假区 | 不在2025名单 |
| 桂林市 | 桂林全州县湘山·湘源历史文化旅游区 | 不在2025名单（2025有全州湘山酿酒生态园，非同一景区） |
| 北海市 | 合浦县东园家酒产业园 | 不在2025名单 |
| 南宁市 | 南宁市乡村大世界景区 | 不在2025名单 |
| 南宁市 | 上林县金莲湖景区 | 不在2025名单 |
| 南宁市 | 南宁市江南区扬美古镇景区 | 3A，超出手册第三节范围 |

## 三、逐条对照表

### 桂林市（50 条）

| id | name | facet | grade | list_version | 名录序号 | 名录所在县区 |
| --- | --- | --- | --- | --- | --- | --- |
| static-guilin-05 | 桂林乐满地休闲世界 | overview | 4A | 2025-07 | 100 | 兴安县 |
| static-guilin-06 | 桂林独秀峰-王城景区 | overview | 5A | 2025-07 | 96 | 秀峰区 |
| static-guilin-07 | 七星景区 | overview | 4A | 2025-07 | 104 | 七星区 |
| static-guilin-09 | 桂林尧山景区 | overview | 4A | 2025-07 | 111 | 七星区 |
| static-guilin-10 | 桂林市南溪山景区 | overview | 4A | 2025-07 | 113 | 象山区 |
| static-guilin-11 | 芦笛景区 | overview | 4A | 2025-07 | 103 | 秀峰区 |
| static-guilin-12 | 桂林西山景区 | overview | 4A | 2025-07 | 118 | 秀峰区 |
| static-guilin-13 | 桂林冠岩景区 | overview | 4A | 2025-07 | 105 | 雁山区 |
| static-guilin-14 | 桂林愚自乐园艺术园 | overview | 4A | 2025-07 | 106 | 雁山区 |
| static-guilin-15 | 桂林经典刘三姐大观园景区 | overview | 4A | 2025-07 | 116 | 秀峰区 |
| static-guilin-17 | 桂林世外桃源旅游区 | overview | 4A | 2025-07 | 102 | 阳朔县 |
| static-guilin-19 | 桂林阳朔县蝴蝶泉旅游景区 | overview | 4A | 2025-07 | 117 | 阳朔县 |
| static-guilin-20 | 诗画遇龙景区 | overview | 4A | 2025-07 | 140 | 阳朔县 |
| static-guilin-21 | 阳朔三千漓中国山水人文度假区 | overview | 4A | 2025-07 | 136 | 阳朔县 |
| static-guilin-22 | 兴安灵渠景区 | overview | 4A | 2025-07 | 109 | 兴安县 |
| static-guilin-23 | 桂林市猫儿山景区 | overview | 4A | 2025-07 | 120 | 兴安县 |
| static-guilin-24 | 红军长征突破湘江烈士纪念碑园景区 | overview | 4A | 2025-07 | 129 | 兴安县 |
| static-guilin-25 | 红军长征湘江战役纪念园 | overview | 4A | 2025-07 | 130 | 全州县 |
| static-guilin-26 | 红军长征湘江战役新圩阻击战纪念园 | overview | 4A | 2025-07 | 131 | 灌阳县 |
| static-guilin-28 | 桂林银子岩旅游度假区 | overview | 4A | 2025-07 | 107 | 荔浦市 |
| static-guilin-29 | 桂林丰鱼岩旅游度假区 | overview | 4A | 2025-07 | 110 | 荔浦市 |
| static-guilin-30 | 荔浦荔江湾景区 | overview | 4A | 2025-07 | 112 | 荔浦市 |
| static-guilin-31 | 恭城三庙两馆景区 | overview | 4A | 2025-07 | 126 | 恭城瑶族自治县 |
| static-guilin-32 | 恭城红岩村景区 | overview | 4A | 2025-07 | 125 | 恭城瑶族自治县 |
| static-guilin-33 | 灵川县大圩古镇景区 | overview | 4A | 2025-07 | 132 | 灵川县 |
| static-guilin-34 | 灵川县漓水人家景区 | overview | 4A | 2025-07 | 133 | 灵川县 |
| static-guilin-35 | 桂林古东瀑布景区 | overview | 4A | 2025-07 | 108 | 灵川县 |
| static-guilin-36 | 桂林市逍遥湖景区 | overview | 4A | 2025-07 | 119 | 灵川县 |
| static-guilin-38 | 永福金钟山旅游度假区 | overview | 4A | 2025-07 | 115 | 永福县 |
| static-guilin-39 | 桂林资江·天门山景区 | overview | 4A | 2025-07 | 124 | 资源县 |
| static-guilin-40 | 桂林八角寨景区 | overview | 4A | 2025-07 | 122 | 资源县 |
| static-guilin-41 | 漓江·交通方式 | transport | 5A | 2025-07 | 97 | - |
| static-guilin-42 | 漓江·游览路线 | route | 5A | 2025-07 | 97 | - |
| static-guilin-43 | 桂林米粉 | food | — | — | — | 泛旅游文档，无名录条目 |
| static-guilin-44 | 阳朔住宿区域 | stay | — | — | — | 泛旅游文档，无名录条目 |
| static-guilin-45 | 龙脊梯田·交通方式 | transport | 4A | 2025-07 | 114 | 龙胜各族自治县 |
| static-guilin-46 | 龙脊梯田·游览路线 | route | 4A | 2025-07 | 114 | 龙胜各族自治县 |
| static-guilin-47 | 龙脊梯田·建议 | tips | 4A | 2025-07 | 114 | 龙胜各族自治县 |
| static-guilin-48 | 独秀峰-王城·游览路线 | route | 5A | 2025-07 | 96 | 秀峰区 |
| static-guilin-49 | 猫儿山·交通方式 | transport | 4A | 2025-07 | 120 | 兴安县 |
| static-guilin-50 | 银子岩·游览建议 | tips | 4A | 2025-07 | 107 | 荔浦市 |
| static-guilin-51 | 两江四湖·象山·游览方式 | route | 5A | 2025-07 | 98 | 秀峰区象山区叠彩区 |
| static-guilin-52 | 诗画遇龙·交通方式 | transport | 4A | 2025-07 | 140 | 阳朔县 |
| static-guilin-53 | 桂林城市交通 | city_transport | — | — | — | 泛旅游文档，无名录条目 |
| static-guilin-54 | 桂林市区住宿区域 | stay | — | — | — | 泛旅游文档，无名录条目 |
| static-guilin-55 | 桂林本地风味 | food | — | — | — | 泛旅游文档，无名录条目 |
| static-guilin-56 | 桂林阳朔三日线 | itinerary | — | — | — | 泛旅游文档，无名录条目 |
| static-guilin-57 | 龙脊与桂北两日线 | itinerary | — | — | — | 泛旅游文档，无名录条目 |
| static-guilin-58 | 桂林到阳朔的城际交通 | city_transport | — | — | — | 泛旅游文档，无名录条目 |
| static-guilin-59 | 龙脊住宿区域 | stay | — | — | — | 泛旅游文档，无名录条目 |

### 北海市（44 条）

| id | name | facet | grade | list_version | 名录序号 | 名录所在县区 |
| --- | --- | --- | --- | --- | --- | --- |
| static-beihai-05 | 涠洲岛南湾鳄鱼山景区 | overview | 5A | 2025-07 | 160 | 海城区 |
| static-beihai-06 | 北海海底世界 | overview | 4A | 2025-07 | 168 | 海城区 |
| static-beihai-07 | 北海海洋之窗 | overview | 4A | 2025-07 | 161 | 海城区 |
| static-beihai-08 | 北海金海湾红树林生态旅游区 | overview | 4A | 2025-07 | 163 | 银海区 |
| static-beihai-09 | 北海园博园 | overview | 4A | 2025-07 | 164 | 银海区 |
| static-beihai-10 | 北海汉闾文化园 | overview | 4A | 2025-07 | 169 | 合浦县 |
| static-beihai-11 | 涠洲岛圣堂景区 | overview | 4A | 2025-07 | 170 | 涠洲岛 |
| static-beihai-12 | 星岛湖景区 | overview | 4A | 2025-07 | 165 | 合浦县 |
| static-beihai-13 | 《印象·1876》北海历史文化景区 | overview | 4A | 2025-07 | 166 | 海城区 |
| static-beihai-15 | 月饼小镇 | overview | 4A | 2025-07 | 175 | 合浦县 |
| static-beihai-16 | 海丝首港·合浦始发港景区 | overview | 4A | 2025-07 | 171 | 合浦县 |
| static-beihai-17 | 海上丝路文化遗址公园 | overview | 4A | 2025-07 | 172 | 合浦县 |
| static-beihai-18 | 高德古镇 | overview | 4A | 2025-07 | 173 | 合浦县 |
| static-beihai-19 | 北海银基旅游度假区 | overview | 4A | 2025-07 | 174 | 海城区 |
| static-beihai-20 | 大江埠民俗风情村 | overview | 3A | 2021-12 | 112 | - |
| static-beihai-21 | 北海南珠博物馆 | overview | 3A | 2021-12 | 113 | - |
| static-beihai-22 | 北海贝雕博物馆 | overview | 3A | 2021-12 | 114 | - |
| static-beihai-23 | 槐园景区 | overview | 3A | 2021-12 | 115 | - |
| static-beihai-24 | 合浦县观音山生态旅游区 | overview | 3A | 2021-12 | 116 | - |
| static-beihai-25 | 合浦县东坡亭景区 | overview | 3A | 2021-12 | 117 | - |
| static-beihai-26 | 合浦县古海角景区 | overview | 3A | 2021-12 | 118 | - |
| static-beihai-27 | 合浦县曲樟客家土围城 | overview | 3A | 2021-12 | 119 | - |
| static-beihai-28 | 合浦县永安大士阁景区 | overview | 3A | 2021-12 | 120 | - |
| static-beihai-29 | 合浦县梦唤滨海体育文化园 | overview | 3A | 2021-12 | 121 | - |
| static-beihai-30 | 涠洲岛石螺口景区 | overview | 3A | 2021-12 | 122 | - |
| static-beihai-31 | 涠洲岛滴水丹屏景区 | overview | 3A | 2021-12 | 123 | - |
| static-beihai-32 | 白龙珍珠城景区 | overview | 3A | 2021-12 | 124 | - |
| static-beihai-33 | 北海生巴达科技旅游区 | overview | 3A | 2021-12 | 125 | - |
| static-beihai-34 | 海丝首港·外沙码头景区 | overview | 3A | 2021-12 | 126 | - |
| static-beihai-35 | 疍家小镇 | overview | 3A | 2021-12 | 127 | - |
| static-beihai-36 | 北海城市交通 | city_transport | — | — | — | 泛旅游文档，无名录条目 |
| static-beihai-37 | 涠洲岛·交通方式 | transport | 5A | 2025-07 | 160 | 海城区 |
| static-beihai-38 | 涠洲岛·游览路线 | route | 5A | 2025-07 | 160 | 海城区 |
| static-beihai-39 | 涠洲岛·建议 | tips | 5A | 2025-07 | 160 | 海城区 |
| static-beihai-40 | 银滩·游览方式 | route | 4A | 2025-07 | 167 | 银海区 |
| static-beihai-41 | 北海老城·游览路线 | route | 4A | 2025-07 | 162 | 海城区 |
| static-beihai-42 | 北海海鲜与本地吃法 | food | — | — | — | 泛旅游文档，无名录条目 |
| static-beihai-43 | 涠洲岛住宿区域 | stay | — | — | — | 泛旅游文档，无名录条目 |
| static-beihai-44 | 北海市区住宿区域 | stay | — | — | — | 泛旅游文档，无名录条目 |
| static-beihai-45 | 北海涠洲三日线 | itinerary | — | — | — | 泛旅游文档，无名录条目 |
| static-beihai-46 | 合浦海丝一日线 | itinerary | — | — | — | 泛旅游文档，无名录条目 |
| static-beihai-47 | 北海本地风味 | food | — | — | — | 泛旅游文档，无名录条目 |
| static-beihai-48 | 北海与合浦之间的交通 | city_transport | — | — | — | 泛旅游文档，无名录条目 |
| static-beihai-49 | 北海市区一日线 | itinerary | — | — | — | 泛旅游文档，无名录条目 |

### 南宁市（45 条）

| id | name | facet | grade | list_version | 名录序号 | 名录所在县区 |
| --- | --- | --- | --- | --- | --- | --- |
| static-nanning-05 | 南宁大明山风景旅游区 | overview | 4A | 2025-07 | 30 | 武鸣区 |
| static-nanning-06 | 广西民族博物馆 | overview | 4A | 2025-07 | 31 | 青秀区 |
| static-nanning-07 | 广西科技馆 | overview | 4A | 2025-07 | 29 | 青秀区 |
| static-nanning-08 | 广西药用植物园 | overview | 4A | 2025-07 | 28 | 兴宁区 |
| static-nanning-09 | 南宁市动物园 | overview | 4A | 2025-07 | 3 | 西乡塘区 |
| static-nanning-10 | 南宁九曲湾温泉景区 | overview | 4A | 2025-07 | 27 | 兴宁区 |
| static-nanning-11 | 南宁嘉和城景区 | overview | 4A | 2025-07 | 26 | 兴宁区 |
| static-nanning-12 | 广西八桂田园 | overview | 4A | 2025-07 | 2 | 西乡塘区 |
| static-nanning-14 | 南宁市武鸣区伊岭岩景区 | overview | 4A | 2025-07 | 4 | 武鸣区 |
| static-nanning-15 | 南宁市良凤江森林旅游区 | overview | 4A | 2025-07 | 5 | 江南区 |
| static-nanning-16 | 广西规划馆景区 | overview | 4A | 2025-07 | 6 | 良庆区 |
| static-nanning-17 | 南宁市民歌湖景区 | overview | 4A | 2025-07 | 33 | 青秀区 |
| static-nanning-18 | 隆安县龙虎山旅游景区 | overview | 4A | 2025-07 | 34 | 隆安县 |
| static-nanning-19 | 南宁市凤岭儿童公园 | overview | 4A | 2025-07 | 32 | 青秀区 |
| static-nanning-20 | 南宁马山金伦洞景区 | overview | 4A | 2025-07 | 7 | 马山县 |
| static-nanning-22 | 南宁市人民公园 | overview | 4A | 2025-07 | 8 | 兴宁区 |
| static-nanning-23 | 南宁花花大世界景区 | overview | 4A | 2025-07 | 35 | 武鸣区 |
| static-nanning-24 | 南宁昆仑关旅游风景区 | overview | 4A | 2025-07 | 37 | 兴宁区 |
| static-nanning-25 | 南宁上林县大龙湖景区 | overview | 4A | 2025-07 | 36 | 上林县 |
| static-nanning-26 | 九龙瀑布景区 | overview | 4A | 2025-07 | 11 | 横州市 |
| static-nanning-27 | 龙门水都景区 | overview | 4A | 2025-07 | 10 | 西乡塘区 |
| static-nanning-28 | 广西马山弄拉旅游景区 | overview | 4A | 2025-07 | 12 | 马山县 |
| static-nanning-29 | 南宁园博园景区 | overview | 4A | 2025-07 | 13 | 邕宁区 |
| static-nanning-30 | 南宁万达茂景区 | overview | 4A | 2025-07 | 14 | 邕宁区 |
| static-nanning-31 | 南宁金花茶公园 | overview | 4A | 2025-07 | 38 | 青秀区 |
| static-nanning-32 | 广西百益上河城旅游景区 | overview | 4A | 2025-07 | 16 | 江南区 |
| static-nanning-33 | 南宁花雨湖生态休闲旅游区 | overview | 4A | 2025-07 | 20 | 青秀区 |
| static-nanning-34 | 古辣稻花香里旅游区 | overview | 4A | 2025-07 | 39 | 宾阳县 |
| static-nanning-35 | 广西高峰森林公园 | overview | 4A | 2025-07 | 40 | 兴宁区 |
| static-nanning-36 | 秀美邕江·邕州古韵旅游景区 | overview | 4A | 2025-07 | 21 | 西乡塘区 |
| static-nanning-37 | 五象湖公园 | overview | 4A | 2025-07 | 42 | 良庆区 |
| static-nanning-38 | 顶蛳山田园风光区 | overview | 4A | 2025-07 | 43 | 邕宁区 |
| static-nanning-39 | 会展·东博文化旅游区 | overview | 4A | 2025-07 | 44 | 青秀区 |
| static-nanning-41 | 南宁两日城市线 | itinerary | — | — | — | 泛旅游文档，无名录条目 |
| static-nanning-42 | 青秀山·游览路线 | route | 5A | 2025-07 | 1 | 青秀区 |
| static-nanning-43 | 青秀山·交通方式 | transport | 5A | 2025-07 | 1 | 青秀区 |
| static-nanning-44 | 大明山·交通方式 | transport | 4A | 2025-07 | 30 | 武鸣区 |
| static-nanning-45 | 南宁园博园·游览路线 | route | 4A | 2025-07 | 13 | 邕宁区 |
| static-nanning-46 | 南宁老友粉 | food | — | — | — | 泛旅游文档，无名录条目 |
| static-nanning-47 | 南宁本地小吃 | food | — | — | — | 泛旅游文档，无名录条目 |
| static-nanning-48 | 南宁城市交通 | city_transport | — | — | — | 泛旅游文档，无名录条目 |
| static-nanning-49 | 南宁住宿区域 | stay | — | — | — | 泛旅游文档，无名录条目 |
| static-nanning-50 | 南宁周边两日线 | itinerary | — | — | — | 泛旅游文档，无名录条目 |
| static-nanning-51 | 南宁三日线 | itinerary | — | — | — | 泛旅游文档，无名录条目 |
| static-nanning-52 | 南宁近郊住宿区域 | stay | — | — | — | 泛旅游文档，无名录条目 |

## 四、给 grep 脚本的白名单

以下字符串是景区名录登记名或地理标志产品名，含禁词清单里的字，但与时间、季节、客流无关：

| 字符串 | 命中禁词 | 出现位置 |
| --- | --- | --- |
| 广西高峰森林公园 | 高峰 | static-nanning-35 的 name 与正文 |
| 月饼小镇 / 合浦大月饼 | 月 | static-beihai-15、static-beihai-47、static-beihai-48 |

除这两项外，全库禁词 grep 零命中；等级与开放状态一律不入正文，只在 `grade` / `list_version` 字段。

## 五、写作口径与已知局限

- 正文 80–200 字，每条至少两个具体信息点（公里数、面积、年代、海拔、构件名、工序名等）。
- 不写月份、季节、旺淡、人流、节假日、价格数字、「提前预订」、开放状态、A 级等级、营销语。
- 泛旅游 26 条（food 6 / stay 7 / city_transport 5 / itinerary 8），低于手册第六节 ~30 的预算；景点与分面相应多出，总数 139 条高于 ≥120 的要求。
- 2025 名录表把灌阳的纪念园写作「新圩**狙**击战」，2021 表与史料均作「新圩**阻**击战」，本库取后者。
- 手册称北海 4A 以上 18 家，2025 表实际 17 条。
- 「国家级自然保护区」「国家森林公园」「全国重点文物保护单位」「广西壮族自治区文物保护单位」是文物与自然保护地称号，非旅游景区 A 级等级，保留在正文中。
- v1（`data/static_kb.json`）未改动，问题清单见 `docs/v1_禁词问题清单.md`。

## 六、正式版 `static_kb_v2.json` 相对草稿的改动（2026-09-16，研究者确认，Claude 执行）

- 删除 `static-nanning-33` 花雨湖：在 2025 名单内但名单原文标注"已停业"。手册第三节已补"标注已停业的不收"。
- `static-guilin-59` 正文"住的人少"改"住宿点少"（人少为客流词）。
- v1（`data/static_kb.json`）12 条全部按七字段改写并入，id 不变，facet 一律 overview，正文 80–200 字，删营销语与"免费开放""四季花开""游客数量持续增长""最佳时节"等禁词，name 对齐名录登记名（象鼻山→桂林两江四湖·象山景区，龙脊梯田→龙胜龙脊梯田景区，侨港镇→侨港小镇，青秀山→南宁青秀山风景旅游区）。
- **研究者保留的名录外条目（4 条，grade / list_version 留空）**：`static-beihai-02` 涠洲岛（全岛概况，名录登记的是其中的鳄鱼山景区）、`static-nanning-02` 南宁之夜、`static-nanning-03` 方特东盟神画、`static-nanning-04` 壮族三月三歌圩。理由：南宁常驻特色旅游内容与游客出行前需要的民俗知识；三月三条目只写节日日期与活动内容，不写客流与"最佳时节"。
- 正式版 150 条：桂林 54 / 北海 48 / 南宁 48；禁词与营销语 grep 零命中（白名单见第四节）。
- 尚未接入代码：`02_build_vectordb.py` 的 `build_static_kb()` 仍硬编码 v1 十二条，W2 落地时改为读取本文件并重建向量库。
