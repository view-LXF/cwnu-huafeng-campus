# 数据来源与许可

[MIT](LICENSE) 覆盖本项目可授权的原创程序代码。第三方数据、已有标识、依赖及其衍生数据分别遵守原有条款。使用单文件漫游或导出网格时，请一并保留相关署名。

## 空间数据

- [OpenStreetMap 校区关系](https://www.openstreetmap.org/relation/19478636) · © OpenStreetMap contributors · [ODbL 1.0](https://www.openstreetmap.org/copyright)。`data/osm.xml` 是输入快照。基于它的轮廓、道路及相关数据库沿用对应许可。GeoJSON 使用经纬度，建模和街景表使用局部米制坐标。
- `data/dem.tif` 取自 [Copernicus WorldDEM-30 GLO-30，N30 E106](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N30_00_E106_00_DEM/Copernicus_DSM_COG_10_N30_00_E106_00_DEM.tif)。[数据集说明及使用条件](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM)。场景内的地形经过插值和平整处理。

  Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

  Terrain produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

## 运行时与材质

- Three.js 的浏览器版本在 `vendor/three.min.js`，附 [Three.js MIT 声明](vendor/THREE-LICENSE.txt)。
- 天空与表面贴图使用 [Poly Haven 的 CC0 资源](https://polyhaven.com/license)。树冠和湖岸遮罩可从场景重算。铭牌文件仅含场景所用的成品标牌几何，不包含字体文件。
- Python 依赖通过 pip 安装，各自保留原许可证。

## 参考资料

模型依据[校方全景](https://www.cwnu.edu.cn/mlsd/xyqj.htm)、校园公开图文和观察记录校准。来源见 [楼名与校园服务](reference/楼名与校园服务.csv) 和 [补充来源](reference/补充来源.csv)。这些链接用于复核，不代表原作者授予转载或再授权许可。学校名称、标识和商标归相关权利人。本项目为个人制作的校园外景模型。

## 本次增补的来源与处理

本地改版基于 [yulia02221/cwnu-huafeng-campus](https://github.com/yulia02221/cwnu-huafeng-campus) 的《华凤漫游 XIII》。原单页 SHA-256 为 32f2e1c434b1df547e7a0bee4628b77bde41d1f088c1f455bf6d028adb420eb9。场景沿用原项目几何和地图数据，改版保留原程序及数据署名。

- 晴昼、夕照与雨后、蓝调、微雨分别使用 [Kloofendal 48d Partly Cloudy Pure Sky](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky)、[Rocky Ridge Pure Sky](https://polyhaven.com/a/rocky_ridge_puresky)、[Qwantani Dusk 2 Pure Sky](https://polyhaven.com/a/qwantani_dusk_2_puresky)、[Mud Road Pure Sky](https://polyhaven.com/a/mud_road_puresky)。从 4K HDR 取天空半球，压缩亮度并重新编码，运行时按天气调整色温、曝光和太阳方位。天空素材来自不同地区，并非南充当地的气象记录。
- [Asphalt 02](https://polyhaven.com/a/asphalt_02) 沿用原沥青颜色，增加同套法线和粗糙度。[Bark Willow 02](https://polyhaven.com/a/bark_willow_02) 用于树干。以上来自 [Poly Haven](https://polyhaven.com/license)，发布为 CC0。
- 人行铺装使用 ambientCG 的 [Paving Stones 131](https://ambientcg.com/view?id=PavingStones131)，按 [CC0](https://docs.ambientcg.com/license/) 提供。三套材质的 OpenGL 法线 XY 和粗糙度合并到各自的 RGB 贴图中。
- [国际在线四川的校园图集](https://sc.cri.cn/20240428/869566d4-85d3-bd6c-4ed8-21fcf5303e1c.html) 仅用于对照湖岸色调、林荫道和花木密度。未嵌入新闻图片、游戏截图或商业游戏资产。
- 车辆为程序构建的虚构车型，车牌为装饰文字。校外补植为程序生成的环境示意。音效由 Web Audio 合成。精选缩略图均来自本程序自身的实时渲染。

## Three.js 许可全文

The MIT License

Copyright © 2010-2023 three.js authors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
THE SOFTWARE.
