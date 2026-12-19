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
