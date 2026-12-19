# 建模模块索引

在 [逐栋表](../reference/逐栋核查.csv) 中找到 OSM 编号，搜索对应的数字或建筑名称。常规建筑由 16_buildings 分派，一部分独立地标在后面的专用模块生成。修改楼体后还需检查入口铺地、地形、植被、碰撞边界与导航机位。

## 坐标和生成顺序

以东经 106.061°、北纬 30.817° 为原点。X 向东，Y 向上，Z 向南。长度单位为米，旋转角为弧度。平面轮廓使用 [x, z]，三维坐标使用 [x, y, z]。用 H(x, z) 查询模型地表高度。

geometry.py 按文件名排序执行以下模块，所有模块共用同一个 Python 作用域。部分函数会在定义后的其他模块中调用，单独执行某个分区脚本会缺少依赖。02_site.py 中的 local(x, z, a, b) 创建局部坐标系，返回的函数依次接收材质、局部横坐标、纵深、底面相对高度、宽、深、高和可选转角。

| 模块 | 修改范围 |
| --- | --- |
| [00_library_roads.py](00_library_roads.py) | 图书馆周边连接线和支路 |
| [01_terrain.py](01_terrain.py) | 坐标转换、地形网格、坡度与道路校准 |
| [02_site.py](02_site.py) | 平地、基本几何和路面生成函数 |
| [03_lake.py](03_lake.py) | 迎曦湖岸线和水体 |
| [04_roads.py](04_roads.py) | 道路走向、路口与连接线 |
| [05_sports_hall.py](05_sports_hall.py) | 看台、体育馆与西山运动设施 |
| [06_dorms.py](06_dorms.py) | 学生公寓立面、阳台与门窗 |
| [07_museum_training.py](07_museum_training.py) | 楼梯、博物馆和实训楼 |
| [08_facades.py](08_facades.py) | 通用立面、场馆细部和红砖楼 |
| [09_third_canteen.py](09_third_canteen.py) | 第三食堂主体与外部构件 |
| [10_liyuan.py](10_liyuan.py) | 李园餐厅、楼梯、扶梯和平台 |
| [11_activity.py](11_activity.py) | 窗组、教职工活动中心及架空结构 |
| [12_signs.py](12_signs.py) | 文字牌几何和字体回退 |
| [13_tianjiabing.py](13_tianjiabing.py) | 田家炳 A 至 D 栋及连廊 |
| [14_science.py](14_science.py) | 专家楼、理科楼、实验中心和院落 |
| [15_rental.py](15_rental.py) | 公租房推定范围与分栋 |
| [16_buildings.py](16_buildings.py) | 按 OSM 编号分派各楼的生成函数 |
| [17_library.py](17_library.py) | 图书馆场地与场馆组装 |
| [18_tower.py](18_tower.py) | 钟鼓楼 |
| [19_fields.py](19_fields.py) | 跑道、足球场、球场与看台 |
| [20_river.py](20_river.py) | 河道与邻近场地 |
| [21_landmarks.py](21_landmarks.py) | 朝阳楼、图书馆等重点立面和广场 |
| [22_lake_garden.py](22_lake_garden.py) | 迎曦湖绿化、柳树与水边草丛 |
| [23_gates.py](23_gates.py) | 校门、门卫和出入口 |
| [24_underpass.py](24_underpass.py) | 地下通道和入口结构 |
| [25_landscape.py](25_landscape.py) | 道路绿化、树木避让、铺地衔接 |
| [26_shops.py](26_shops.py) | 生活服务、通信、饮品店与餐饮立面 |
| [27_forecourts.py](27_forecourts.py) | 进德楼入口与食堂前场 |
| [28_west.py](28_west.py) | 西侧组团、绿化层次、围栏与净距 |
| [29_confucius.py](29_confucius.py) | 孔子像及基座 |
| [30_finalize.py](30_finalize.py) | 最后的树木避让和路口修正 |
| [31_materials.py](31_materials.py) | 材质色表、网格量化、压缩与元数据 |

## 几何与运行时

- data/osm.xml 提供轮廓，data/dem.tif 提供底层高程。data/terrain-survey.json 保存地形校准用的道路、碰撞区及湖泊平面样本。
- build/scene.json 的 chunks 记录每个材质名和顶点数。scene.gz 解压后首先是 551 行 × 601 列的小端有符号 16 位地形高程，单位为厘米，网格步长 4 米。后续按 chunks 的顺序保存小端有符号 32 位 XYZ 坐标，单位为毫米。每三个顶点组成一个三角形。附带的 reference/scene.gz 和 reference/scene.json 是已发布网格，可用于对照或自编导入器。
- build/campus.js 将几何与元数据装入网页。树木实例、材质着色器、水面、交通动画与相机逻辑由 [viewer.js](../web/viewer.js) 处理。embeddedJSON、embeddedPhoto、embeddedPhotos 和 rawPixels 在打包时替换。
- data/cameras.json 存放带编号的机位覆盖项，基础机位在 viewer.js 顶部。data/buildings.json 负责定位和索引，data/layout.json 依次存放汽车、自行车与行人轨迹。
