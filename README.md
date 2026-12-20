# 西华师范大学 · 华凤校区三维漫游 XIII

可编辑的华凤校区西河、西山两个片区三维外景模型。支持步行、驾车、飞行和地图定位。第十三版包含 115 处建筑轮廓、251 段道路和 117 个观察机位。

**参与建模**　从 [分区源码索引](model/README.md) 找到目标建筑或道路，再看 [修改示例和 PR 流程](CONTRIBUTING.md)。

## 体验新版驾驶和漫游

下载本分支后，在项目根目录执行以下命令。只需安装 Pillow，即可用仓库内的原始参考场景生成新版网页。

```powershell
python -m pip install -r requirements-web.txt
python -X utf8 build.py --web-only
```

打开 **`build/index.html`**。Windows 双显卡电脑可以双击 [tools/Play.cmd](tools/Play.cmd) 请求使用高性能显卡，实际选择由系统决定。浏览器使用独立的临时配置。右上角设置可显示帧率、渲染尺寸和显卡品牌，也可关闭动态分辨率。

按 **N** 选择路线，**G** 巡航，**C** 换镜头，**T** 在夕照、晴昼、蓝调、微雨和雨后之间切换。按 **F** 搜索地点或选择精选机位，**O** 进入摄影模式，**P** 保存 PNG。另见[操作说明](操作说明.md)和[渲染与测试说明](docs/漫游性能.md)。

## 直接打开第十三版

[下载项目 ZIP](https://github.com/yulia02221/cwnu-huafeng-campus/archive/refs/heads/main.zip)，解压后用启用硬件加速的 Chrome 或 Edge 打开根目录的 `index.html`。此文件保留第十三版可离线运行的成品。修改源码后，请打开新生成的 `build/index.html` 查看效果。

鼠标拖动环视，滚轮调焦。WASD 移动，Q 和 E 升降，Shift 加速，M 切换地图，H 隐藏界面。在地址末尾追加 `#view-106` 查看进德楼长梯，也可用 `#road-84` 或 `#osm-1350866719` 定位。

## 从源码构建

以下命令以 Python 3.13 和 Windows PowerShell 为例。若已在当前分支的项目根目录，从创建虚拟环境开始执行。首次安装依赖需要网络，模型生成过程使用仓库内的数据。

```powershell
git clone https://github.com/yulia02221/cwnu-huafeng-campus.git
cd cwnu-huafeng-campus
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
.\.venv\Scripts\python.exe tools/check.py
```

构建后打开 `build/index.html`。macOS 或 Linux 可将 Python 路径换成 `.venv/bin/python`。本分支在 Windows、Python 3.13 和 Chrome 上验证。构建时请预留数 GB 内存。

| 要改的内容 | 文件 |
| --- | --- |
| 楼体、台阶、连廊、道路、水岸、植被 | [model/](model/README.md) 中按编号执行的 32 个 Python 模块 |
| 地图、高程、标牌、机位、建筑检索、车辆与行人 | [data/](data/) |
| 云层、路面、草坪、墙面、法线与水波 | [textures/](textures/) · [遮罩生成器](masks.py) |
| 光照、天气、材质与后处理 | [天空](web/atmosphere.js) · [表面](web/surfaces.js) · [植被和反射](web/landscape.js) · [后处理](web/film.js) |
| 网格、碰撞、相机与分辨率 | [主场景](web/viewer.js) · [空间分块](web/visibility.js) · [帧间隔](web/pacing.js) |
| 驾驶和交互 | [导航](web/navigation.js) · [底盘](web/chassis.js) · [手柄](web/gamepad.js) · [界面](web/interface.js) · [页面模板](web/index.template.html) |
| 重建、打包与复核 | [geometry.py](geometry.py) · [build.py](build.py) · [tools/](tools/) |
| 成品网格、元数据、地理轮廓与校准依据 | [reference/](reference/) · [逐栋表](reference/逐栋核查.csv) · [逐路表](reference/逐路核查.csv) |

调整网页、机位或贴图可运行 `python build.py --web-only`。如 `build` 中没有场景文件，该命令会从 `reference` 复制完整的一对文件。自行重建模型后，网页打包会复用 `build` 中的结果。改动岸线或树群后可运行 `python build.py --refresh-masks`，同时更新相关遮罩。更多选项见 [贡献指南](CONTRIBUTING.md)。

## 精度与授权

模型用于校园外景漫游。部分楼高、轮廓、店铺、出入口、坡度和植被依据公开图文估算，具体疑点见 [第十三版核查记录](reference/核查记录.md)。这是个人项目，未经学校官方测绘认证。

原创代码使用 [MIT 许可证](LICENSE)。地图、高程、材质、Three.js 及其他第三方内容的许可和署名见 [THIRD_PARTY.md](THIRD_PARTY.md)。
