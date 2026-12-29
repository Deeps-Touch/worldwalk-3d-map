# WorldWalk · 实景漫游地图

[在线体验](https://deeps-touch.github.io/worldwalk-3d-map/) · [地图](https://deeps-touch.github.io/worldwalk-3d-map/#map) · [场景库](https://deeps-touch.github.io/worldwalk-3d-map/#gallery) · [制作指南](https://deeps-touch.github.io/worldwalk-3d-map/guide.html) · [添加素材](tools/IMPORT.md)

从南昌的日落出发，在江西的城市、湖畔和街巷之间切换。首批从 [浮光图册 Splat Atlas](https://deeps-touch.github.io/splat-atlas/#gallery) 选取 12 张全景、6 张照片、3 个高斯场景和 1 个 GLB 模型，组成 15 组场景。图片、轻量三维文件和浏览器查看器随站点发布。在线地图按需加载。

![天台晚霞](media/arrival.webp)

## 体验路线

1. 打开[南昌 699](https://deeps-touch.github.io/worldwalk-3d-map/#scene/guitar-pano58)，拖动全景，用滚轮或双指缩放。「切换视角」提供两种飞行高度、3DGS 和网格模型。全景分享链接包含当前朝向、仰角和视场角。
2. 在[高斯场景](https://deeps-touch.github.io/worldwalk-3d-map/#scene/guitar-699)选择「步行漫游」，手机可从「切换视角」进入。用 WASD 或摇杆移动，拖动观察，Esc 退出。火炬广场和电吉他可步行，缦山谣可环绕。
3. 在[地球视图](https://deeps-touch.github.io/worldwalk-3d-map/#map/guitar-pano58?mode=globe)点击点位，展开同一区域的场景。可切换三维楼块、缩放回全部点位，或从列表选择具体镜头。收藏保存在当前浏览器。
4. 左右方向键切换场景，R 重置，H 隐藏界面，F 全屏，/ 搜索。未开启 WebGL 的设备使用平面环视与本地点位预览，三维浏览需 WebGL 2。

## 添加自己的素材

将原片放入 `inbox/`，用 Python 3.10+ 安装 Pillow，再运行导入脚本。工具按相对路径生成稳定 ID，新增内容与内置样片分开管理。GPS 缺失时要补坐标，三维文件需附封面。具体输入格式、机位和更新方法见[导入说明](tools/IMPORT.md)。

```sh
python -m pip install "Pillow>=10"
python tools/import_media.py --dry-run
python tools/import_media.py
python -m http.server 8080 --bind 127.0.0.1
```

通过 http://127.0.0.1:8080/ 检查素材、公开位置和版权后，发布 `data/custom.json` 与 `media/custom/`。原片目录默认被 Git 忽略。完整站点可直接托管于 GitHub Pages，浏览器端无需构建或 API 密钥。

## 数据和边界

- `data/scenes.json` 按精选顺序记录每个视角。相同 `group` 构成一组，`label` 区分机位。`data/models.json` 按 ID 保存三维相机、天空和行走配置。`data/custom.json` 保存新导入的条目。
- 地图坐标使用源作品的纬度、经度。角度相对于全景原图，未做真北校准。地图和实景按点位互通，全景与三维并未逐帧相机配准。步行范围来自源站的简化碰撞体。
- 展开地图会连接 [OpenFreeMap](https://openfreemap.org/) 获取矢量瓦片、地球纹理和字体。缩略底图按原点位用同源数据制作。底图数据来自 [© OpenMapTiles](https://www.openmaptiles.org/)、[© OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright) 和 Natural Earth。楼块覆盖和建筑高度取决于可用数据。新点位的角标可直接打开实时地图。
- 三维查看器改编自同账号 Splat Atlas。Three.js、Spark、MapLibre GL JS、Lucide 的许可文件随 `vendor/` 提供。3DGS 优先加载轻量版本，软件渲染下大场景帧率可能较低。单个素材加载失败可回到原作查看。

---

## 原版可行性与制作步骤

参考 [worldwalk-4dp](https://worldwalk-4dp.pages.dev/)，评估「地球仪定位 + 3D 城市建筑 + 360° 街景 + 无人机 3DGS + 全景实时录像」融合的可行性，并给出完整操作流程、矢量图示、手机长图与可点击链接清单。

## 在线浏览

GitHub Pages 站点：`https://deeps-touch.github.io/worldwalk-3d-map/`

## 目录结构

```
.
├── index.html                     # 实景浏览、地图和场景库
├── guide.html                     # 原版手册、图示、长图预览和链接目录
├── assets/
│   ├── workflow-long.png          # 操作流程手机长图（1080×8068）
│   ├── detail-long.png            # 详细方案手机长图（1080×16899）
│   ├── plan.pdf                   # 完整方案 PDF（10 页，64 个可点击链接）
│   ├── plan.md                    # 完整方案 Markdown（64 个可点击链接）
│   ├── pointcosm/                 # 手机拍摄三大顺序：总览长图 + 3 个循环 GIF
│   │   ├── guide-poster.png
│   │   ├── route-wall.gif
│   │   ├── route-corridor.gif
│   │   └── route-object.gif
│   └── svg/                       # 4 张矢量图示
│       ├── worldwalk-ui.svg
│       ├── architecture.svg
│       ├── alignment.svg
│       └── timeline.svg
├── docs/                          # 中文命名的全部原始交付物（与本地完全一致）
├── build/                         # 脱敏后的生成脚本：content.py / render.py
└── README.md
```

## 核心结论

- **可行**，但路径是「开源底座 + 三条采集管线 + 统一地理锚点 + Agent 编排 + 人工质检」，不是视频丢给 Agent 一键出片。
- **重要发现**：worldwalk-4dp 源码已开源于 https://github.com/afifi-yusuf/worldwalk ，右侧两块小图是 Mapbox 地球仪与 3D 建筑图层，并非自研城市建模；数据公开在 R2（约 4.4 GB）。
- **关键难点**：无人机 3DGS 必须做 RTK/PPK 或 GCP 7 参数相似变换才能对齐 WGS84；仅消费级 GNSS 水平约 CE90 5.26 m。
- **Agent 定位**：管线编排与质检自动化，不替代 SfM / 3DGS / 地理配准算法。
- **手机拍摄三大顺序**：沿墙三视差 → 过道正反走 → 物体三视差，配 3 个循环 GIF 与要点总览长图；内容提炼自 [点映数字《手机拍摄指南》](https://www.pointcosm.cn/devices/phone/)，GIF 由原站 SVG + GSAP 动画逐帧录制。

## 复现产出

```bash
python build/content.py   # 生成 Markdown
python build/render.py    # 生成两张长图 + 可点击 PDF + 4 张 SVG
```

原版手册由 `guide.html` 和 `assets/` 组成。发布新版请保留根目录中的脚本、样式、数据及其素材目录。

依赖：Python 3、Playwright、Chrome、Pillow。

## 合规说明

无人机飞行需实名登记并遵守空域规定；城市测绘与地理信息公开发布需符合当地法规。
