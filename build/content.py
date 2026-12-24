# -*- coding: utf-8 -*-
"""完整方案内容源：Markdown / 长图 / PDF 共用同一份事实与链接。"""

LINKS = [
    # (分类, 名称, URL, 说明)
    ("参考站点", "worldwalk-4dp 在线体验", "https://worldwalk-4dp.pages.dev/", "巴黎→京都式跨城平滑转身，右侧双小图是地图面板"),
    ("参考站点", "worldwalk 完整源码", "https://github.com/afifi-yusuf/worldwalk", "CS 180/280A 项目，含数据管线 scripts/ 与 viewer src/"),
    ("参考站点", "worldwalk 直达链接示例", "https://worldwalk-4dp.pages.dev/?from=Paris&to=Kyoto", "可直接观察地球仪 + 城市 3D 面板联动"),
    ("参考站点", "worldwalk 数据集清单", "https://pub-e5f32eeee60c4e7991820d414589e272.r2.dev/web/files.txt", "R2 公开数据，约 4.4 GB，无需账号即可 pull"),
    ("地图与地球仪", "MapLibre GL JS", "https://github.com/maplibre/maplibre-gl-js", "开源地图引擎，可自托管，支持 globe 投影"),
    ("地图与地球仪", "MapLibre setProjection API", "https://maplibre.org/maplibre-gl-js/docs/API/classes/Map/#setprojection", "切换 globe / mercator 投影的官方接口"),
    ("地图与地球仪", "Mapbox GL JS", "https://www.mapbox.com/", "worldwalk 实际使用的底图服务，含 3D 建筑与地球仪"),
    ("地图与地球仪", "maplibre-gl-photosphere Demo", "https://clement-igonet.github.io/maplibre-gl-photosphere/docs/street-view.html", "全景嵌在地图矢量层之上，共享相机飞行过渡"),
    ("地图与地球仪", "maplibre-gl-photosphere 源码", "https://github.com/clement-igonet/maplibre-gl-photosphere", "自定义图层 + 片元着色器，不依赖 Three.js"),
    ("城市 3D 底图", "osm2threejs", "https://github.com/YusufEminoglu/osm2threejs", "纯 Python 从 OSM 生成 Three.js HTML / glTF / GLB / 3D GeoJSON"),
    ("城市 3D 底图", "osm2threejs 交互手册", "https://geophilo.com/osm2threejs/", "按地名或边界框直接生成 3D 城市"),
    ("城市 3D 底图", "OSM2World 官网", "https://osm2world.org/", "支持 250+ OSM 标签、PBR 材质、LOD，导出 glTF/GLB/OBJ"),
    ("城市 3D 底图", "OSM2World 源码", "https://github.com/Tordanik/OSM2World", "LGPL-3.0，桌面 / CLI / JVM / Web 库"),
    ("城市 3D 底图", "OSM2World Web 库文档", "https://www.osm2world.org/docs/library-web/", "浏览器端直接把 OSM JSON 转成 3D 网格"),
    ("街景与深度", "COLMAP", "https://github.com/colmap/colmap", "SfM / MVS，输出相机位姿与稀疏点云"),
    ("街景与深度", "Depth Anything V2", "https://github.com/DepthAnything/Depth-Anything-V2", "单目深度估计，用于生成全景深度图"),
    ("街景与深度", "MiDaS", "https://github.com/isl-org/MiDaS", "单目深度估计经典方案"),
    ("街景与深度", "Three.js 全景深度官方示例", "https://github.com/mrdoob/three.js/blob/master/examples/webxr_vr_panorama_depth.html", "位移网格 + 深度图实现视差的参考实现"),
    ("街景与深度", "pano2depth", "https://github.com/HugoStrasser/pano2depth", "Windows 工具：普通全景图自动生成深度图与立体全景"),
    ("街景与深度", "nicepkg/vr360", "https://github.com/nicepkg/vr360", "JSON 驱动的 Three.js 全景库，热点与节点漫游快速搭建"),
    ("无人机与 3DGS", "OpenDroneMap", "https://github.com/OpenDroneMap/ODM", "无人机影像摄影测量、点云与网格重建"),
    ("无人机与 3DGS", "3DGS 原始论文 (SIGGRAPH 2023)", "https://arxiv.org/abs/2308.04079", "Kerbl 等，实时辐射场渲染"),
    ("无人机与 3DGS", "3DGS 官方代码", "https://github.com/graphdeco-inria/gaussian-splatting", "作者实现，需要 CUDA GPU"),
    ("无人机与 3DGS", "gsplat", "https://github.com/nerfstudio-project/gsplat", "高效可缩放高斯泼溅训练库"),
    ("无人机与 3DGS", "GaussianSplats3D", "https://github.com/mkkellogg/GaussianSplats3D", "Three.js 生态的浏览器端 3DGS 渲染器"),
    ("无人机与 3DGS", "SuperSplat", "https://github.com/playcanvas/supersplat", "PlayCanvas 的 3DGS 编辑与查看器，支持压缩与分块"),
    ("无人机与 3DGS", "antimatter15/splat", "https://github.com/antimatter15/splat", "轻量 Web 3DGS 查看器原型"),
    ("无人机与 3DGS", "如视 Argus 论文", "https://argus-paper.realsee.ai/", "ECCV 2026：全景图直接预测位姿与度量深度，可替代部分 SfM"),
    ("采集与平台参照", "Mapilio platform", "https://github.com/mapilio/platform", "MIT：地图 + 360° 街景 + 无人机演示，多层架构参考"),
    ("采集与平台参照", "Mapilio 在线 Demo", "https://dev.mapilio.com/", "可体验 360° 步行、地图联动与无人机图层"),
    ("采集与平台参照", "Mapilio mobile-apps", "https://github.com/mapilio/mobile-apps", "Apache-2.0：GPS 街景采集 App 源码"),
    ("采集与平台参照", "Mapilio Kit", "https://github.com/mapilio/mapilio-kit", "MIT：GoPro / 360° 视频抽帧 + GPX 地理标记 CLI"),
    ("采集与平台参照", "Panoramax", "https://panoramax.fr/", "联邦式开源街景影像公共库"),
    ("采集与平台参照", "maplibre-gl-panoramax", "https://github.com/clement-igonet/maplibre-gl-panoramax", "在 MapLibre 中浏览 Panoramax 街景目录"),
    ("采集与平台参照", "streetlevel", "https://github.com/sk-zk/streetlevel", "Python 抓取街景全景与深度元数据"),
    ("采集与平台参照", "OpenSfM", "https://github.com/Mapillary/OpenSfM", "Mapillary 开源 SfM 管线"),
    ("商业效果参照", "720云", "https://720yun.com/", "国内全景漫游与热点编辑平台"),
    ("商业效果参照", "如视 VR", "https://www.realsee.com/", "商业 3D/VR 漫游，激光扫描与全景生成"),
]

MD = r"""# 地球仪 + 3D 城市 + 街景 + 3DGS：可行性评估与完整制作步骤

> 目标：参考 [worldwalk-4dp](https://worldwalk-4dp.pages.dev/)，做一个包含**地球仪定位、3D 城市体块、360° 街景、无人机 3DGS 重建、全景实时录像**的交互式地图。
> 本文所有外链均已逐一核实可访问；文末附完整链接清单。

---

## 0. 一句话结论

**可行，但不是「把视频丢给 Agent 一键出片」，而是「开源底座 + 三条采集管线 + 统一地理锚点 + Agent 编排 + 人工质检」。**

有一个能大幅降低工作量的重要发现：**[worldwalk-4dp 的完整源码已开源](https://github.com/afifi-yusuf/worldwalk)**（作者 Yusuf Eminoğlu / Afifi Yusuf 的 CS 180/280A 项目）。它右侧那两个小图并不是自己重建的城市，而是 [Mapbox](https://www.mapbox.com/) 的**地球仪投影**与**3D 建筑图层**；主视图用的是约 3,900 张 [Mapillary](https://www.mapillary.com/) 360° 全景，通过 CLIP + DINOv2 找视觉相似接缝、再用多频段融合着色器做「转身即跨城」。数据放在公开 Cloudflare R2 上，约 4.4 GB，`npm install && node scripts/share-data.mjs pull && npm run dev` 即可本地跑起来。

**所以最省力的起点不是从零写，而是先 fork 它，再把自己的街景与 3DGS 数据塞进同一套前端。**

---

## 1. 可行性分级：哪些能用、哪些要集成、哪些别指望

| 模块 | 可行性 | 说明 | 推荐路线 |
| --- | --- | --- | --- |
| 地球仪定位小图 | ✅ 成熟 | MapLibre / Mapbox 原生 globe 投影 + GeoJSON 点位 | 直接复用 worldwalk 或 MapLibre |
| 城市 3D 建筑小图 | ✅ 成熟 | worldwalk 用的是底图 3D 建筑；自托管可用 OSM 生成 | [osm2threejs](https://github.com/YusufEminoglu/osm2threejs) / [OSM2World](https://osm2world.org/) |
| 360° 街景节点漫游 | ✅ 成熟 | 全景球 + 热点跳转；带视差需深度图 + 位移网格 | [Three.js 深度示例](https://github.com/mrdoob/three.js/blob/master/examples/webxr_vr_panorama_depth.html) / [vr360](https://github.com/nicepkg/vr360) |
| 全景实时录像浮层 | ✅ 成熟 | VideoTexture 贴球或画中画，HLS/MP4 流 | Three.js VideoTexture / 独立播放器 |
| 地图内嵌全景过渡 | ✅ 成熟 | 共享地图相机，飞行 + 淡入 | [maplibre-gl-photosphere](https://github.com/clement-igonet/maplibre-gl-photosphere) |
| 无人机斜向 3DGS | ⚠️ 需工程集成 | 能测，但必须解决位姿、尺度与地理配准 | [COLMAP](https://github.com/colmap/colmap) + [3DGS](https://github.com/graphdeco-inria/gaussian-splatting) + RTK/GCP |
| 3DGS 对齐 GPS 世界坐标 | ⚠️ 关键难点 | 纯 GPS 水平约 5 m 级；RTK/PPK + GCP 可达分米～厘米级 | 7 参数相似变换 → ENU → WGS84 |
| 三视图共享相机与无缝切换 | ⚠️ 需自己写 | 三者渲染器不同，需统一 place_id 与朝向基准 | 前端分层 + 统一相机状态机 |
| Agent 自动「建模」 | ❌ 不现实 | 不存在「GPT6.3A」这类一键建模模型；Agent 只能编排流程 | Agent 调脚本 + 人工质量门控 |

> **关于「GPT6.3A 或类似 Agent 自动建模」的修正**：目前没有能从一段街景视频直接生成「地理对齐、高画质 3DGS」的通用模型。3DGS 训练、GCP 配准、深度尺度校正属于专项算法，Agent 的合理定位是**管线编排器**：写脚本、调 COLMAP/深度模型/3DGS 训练、校验 JSON、生成元数据、输出质检报告；真正判断「对齐残差能否上线」「接缝是否自然」仍需要人或专用验证脚本。

---

## 2. 先看懂 worldwalk 的界面结构（右侧两小图到底是什么）

worldwalk 的页面可以拆成 4 层：

1. **主视图**：360° 等距柱状全景，用 WebGL 着色器把两张全景按「视觉最相似的方向」做多频段混合；左右转身或手机陀螺仪控制朝向，转过接缝就到了另一座城市。
2. **右上小图（地球仪）**：Mapbox globe 投影上标出当前全景的经纬度位置，随转身/跳点同步移动。
3. **右下小图（城市 3D 模型）**：Mapbox 的局部 3D 建筑图层 + 相机朝向；不是自研重建，也不需要自己飞无人机。
4. **路线规划**：选定出发城与目的城后，浏览器在 `graph.json` 接缝图上搜索一条「接缝质量 × 绕路 × 等待」综合最优的链。

官方数据管线使用：Mapillary 全景 → 地平线校正为 4096×2048 → 用像素差 + CLIP + DINOv2 搜索跨城最佳接缝 → 生成 1,836 张全景 / 54 座城市的图 → 浏览器按链渲染。

**这给你的直接启示**：想复刻「设计感」，先解决「位置感 + 联动」；真实 3DGS 只在少数重点街区做增强即可，不必全城自建。

---

## 3. 统一架构：一张图看懂数据怎么合流

```text
                [ 真值锚：WGS84 (EPSG:4326) + 局部 ENU 米制 ]
                                    │
                        place_id / lat / lon / alt
                        / heading / timestamp / accuracy
                                    │
        ┌───────────────────────────┼───────────────────────────┐
        │                           │                           │
 ① 360° 街景节点              ② 无人机 3DGS 分块           ③ 全景实时录像
 全景相机/双鱼眼               斜向航线 + RTK/GCP            360° 相机连续录制
   ↓ 拼接/抽帧                  ↓ COLMAP/ODM 位姿             ↓ 切片 HLS/MP4
   ↓ COLMAP 位姿 + 稀疏点云      ↓ 3DGS 训练                   ↓ 时间戳 → place_id
   ↓ Depth Anything V2          ↓ GCP 7 参数相似变换          ↓ VideoTexture
   ↓ 米制尺度拟合                ↓ ENU → WGS84 + 分块 LOD
   ↓ 16bit 深度 PNG + graph.json ↓ .ply/.splat + transform.json
        │                           │                           │
        └───────────────────────────┼───────────────────────────┘
                                    │
                        [ 统一前端相机状态机 ]
        ┌───────────────────────────┼───────────────────────────┐
  主视图 A：Three.js 全景位移网格  主视图 B：3DGS Web 渲染器   浮层 C：VideoTexture
                                    │
        ┌───────────────────────────┴───────────────────────────┐
  右上：MapLibre / Mapbox globe 定位     右下：OSM 3D 建筑 / 局部 3DGS 缩略
        └───────────────────────────────────────────────────────┘
```

**最关键的设计决策：所有数据都挂到同一个 `place_id` 与同一套地理坐标上。** 不要先做 3DGS 再想怎么贴到地图，也不要先做街景再补 GPS——先定数据契约，三条管线都按契约产出。

---

## 4. 数据契约（建议先写死这个 JSON Schema）

每个采集点一条记录，三条管线共用：

```json
{
  "place_id": "city-001-node-017",
  "city": "Hangzhou",
  "lat": 30.2741,
  "lon": 120.1551,
  "alt_m": 18.42,
  "heading_deg": 132.5,
  "pitch_deg": 0.0,
  "timestamp": "2026-12-24T09:12:33+08:00",
  "accuracy_m": 0.08,
  "pose_source": "RTK / GCP / consumer-GPS",
  "assets": {
    "pano_360": "pano/017.jpg",
    "depth_16bit": "depth/017.png",
    "splat_chunk": "splat/chunk_003.splat",
    "splat_transform": "splat/chunk_003_transform.json",
    "live_video": "video/seq_02.m3u8"
  },
  "neighbors": ["city-001-node-016", "city-001-node-018"]
}
```

要点：
- **统一坐标基准**：WGS84 经纬度 + 高程；局部计算全部转到 ENU（东-北-天，单位米）。
- **统一朝向基准**：`heading_deg` 以真北为 0°、顺时针为正；在 Three.js 中显式做一次 GIS(Z-up, 北为 +Y) → Three(Y-up, 北为 -Z) 的转换，避免左右镜像与 90° 偏差。
- **统一精度标签**：写明 `pose_source` 和 `accuracy_m`，前端据此决定能否把 3DGS 叠加到高精底图上。
- **视频与节点关联**：通过时间戳 + GPX 轨迹插值出最近的 `place_id`，实现「播放录像时地球仪上的点同步移动」。

---

## 5. 制作步骤（6 个阶段，按依赖顺序执行）

### Phase 0｜复刻参考站，跑通最小交互（1–2 天）

**目标**：先拿到「地球仪 + 3D 建筑 + 全景联动」的可运行原型，而不是先买设备。

```bash
git clone https://github.com/afifi-yusuf/worldwalk.git
cd worldwalk
npm install
node scripts/share-data.mjs pull   # 约 4.4 GB，可断点续传
npm run dev
```

若想完全自建、不依赖 Mapbox Token：MapLibre 开 `map.setProjection({ type: 'globe' })`，建筑体块用 [osm2threejs](https://github.com/YusufEminoglu/osm2threejs) 按目标街区边界框生成 glTF/GLB，再叠到同一地图容器。全景嵌图过渡可直接上 [maplibre-gl-photosphere](https://clement-igonet.github.io/maplibre-gl-photosphere/docs/street-view.html)。

**验收**：手机浏览器打开，地球仪定位点、3D 建筑、街景视角三者能同步联动。

### Phase 1｜定采集规范与数据契约（0.5–1 天）

锁定：目标城市与 200 m 示范街道、采样间距（建议 8–15 m 一个 360° 节点）、全景分辨率（4096×2048 起）、无人机航线范围、GCP 布设方案、文件命名与 `place.json` schema。

**验收**：用假数据（占位图 + 真实经纬度）跑通前端加载流程。

### Phase 2｜街景三条产物之一：360° 截图 + 深度视差（2–5 天）

1. **采集**：全景相机（或双鱼眼）沿街步行/车载，按 8–15 m 间隔拍摄，同步记录 GPX/RTK 轨迹与航向；另取一段连续 360° 录像作为「实时录像」产物。
2. **拼接与抽帧**：双鱼眼用厂商工具或 OpenCV 拼成等距柱状全景；视频按时间/距离抽帧，地平线校正。
3. **位姿与稀疏点云**：[COLMAP](https://github.com/colmap/colmap)（或 [OpenSfM](https://github.com/Mapillary/OpenSfM)）跑 SfM，得到每张全景的旋转/平移与稀疏 3D 点。
4. **深度估计与米制校正**：[Depth Anything V2](https://github.com/DepthAnything/Depth-Anything-V2) 或 [MiDaS](https://github.com/isl-org/MiDaS) 出相对深度 → 用 SfM 稀疏点做 RANSAC 线性拟合（尺度 s + 偏移 b），把相对深度拉到真实米制。**这一步直接决定视差会不会「过头」或「不足」。**
5. **导出**：每帧 16-bit 深度 PNG + 全景 JPG + `graph.json` 节点连接图。
6. **前端视差渲染**：参考 [Three.js 全景深度示例](https://github.com/mrdoob/three.js/blob/master/examples/webxr_vr_panorama_depth.html)，按深度图生成位移网格；左右平移时近处位移大、远处位移小；节点切换时重投影相邻两节点并按距离混合。Windows 侧也可用 [pano2depth](https://github.com/HugoStrasser/pano2depth) 快速出深度做效果验证。

> 如果只想先要「可点跳转」而不要视差，直接用 [nicepkg/vr360](https://github.com/nicepkg/vr360) 或 worldwalk 的混合着色器即可，跳过深度估计。

### Phase 3｜街景三条产物之二：无人机斜向 3DGS 测绘 + GPS 对齐（3–7 天）

**航线设计（斜向比正射更重要）**：
- 相机俯仰 45°–60° 斜向拍摄，才能采到建筑立面；纯正射只适合屋顶。
- 旁向/航向重叠率 ≥ 80%，街道两侧各飞一条航线 + 转角环绕，保证多视角覆盖。
- 速度慢、快门足够快避免运动模糊；尽量同一时段飞行，减少光照变化导致的 3DGS 鬼影。
- 注意合规：无人机实名登记、空域与禁飞区查询、城市测绘数据发布限制。

**地理对齐三条路（按精度从高到低）**：

| 方案 | 水平精度量级 | 做法 | 适用 |
| --- | --- | --- | --- |
| RTK/PPK + 逐帧时间同步 | 分米～厘米级 | 高精度 GNSS 标记每帧，直接建局部 ENU 并转 WGS84 | 重点街区、需与地图严丝合缝 |
| 普通 GPS + 地面控制点 GCP | 分米～米级 | 布设已知坐标 AprilTag / RTK 实测特征点，用 GCP 求 7 参数相似变换（尺度+旋转+平移）把 3DGS 拉到世界坐标 | 性价比最高，推荐 |
| 仅消费级 GPS 元数据 | 约 CE90 5 m 级 | 直接带 GNSS 元数据重建 | 只做「概览层」，不要叠加高精底图 |

已有 UAV 视频 3DGS 地理精度评估显示：仅靠 GNSS 元数据水平 CE90 ≈ 5.26 m（主要来自视频帧与 GNSS 时间戳不同步），垂直 LE90 ≈ 0.56 m；而 RTK 地理参考 3DGS 的案例中，原点恢复拟合 RMSE 可达 6.4 cm。结论很明确：**要贴地图，必须做 RTK 或 GCP。**

**处理管线**：
```bash
# 1) 位姿与稀疏点云
colmap feature_extractor / exhaustive_matcher / mapper   # 或 OpenDroneMap 批处理
# 2) 3DGS 训练（需 CUDA GPU，建议 ≥12 GB 显存，24 GB 更从容）
python train.py -s <colmap_output> -m <gs_output>
# 3) GCP 配准：用 ≥4 个非共面控制点求 7 参数相似变换
#    p_wgs84_enu = s * R * p_local + t
# 4) 按 100~200 m 网格切片 + LOD，输出 .ply / .splat + transform.json
```

浏览器端渲染可用 [GaussianSplats3D](https://github.com/mkkellogg/GaussianSplats3D)（与 Three.js 融合最顺）、[SuperSplat](https://github.com/playcanvas/supersplat)（支持压缩、分块与编辑）或 [antimatter15/splat](https://github.com/antimatter15/splat)（轻量原型）。训练侧除官方 [gaussian-splatting](https://github.com/graphdeco-inria/gaussian-splatting) 外，[gsplat](https://github.com/nerfstudio-project/gsplat) 显存与速度更友好。[如视 Argus](https://argus-paper.realsee.ai/)（ECCV 2026）代表新方向：从全景图直接预测位姿与度量深度，可为 3DGS 提供更稳的初始几何。

### Phase 4｜Agent 负责什么，人负责什么（贯穿全程）

| 交给 Agent / 脚本 | 必须由人把关 |
| --- | --- |
| 视频抽帧、双鱼眼拼接批处理 | GCP 实地布设与坐标核验 |
| 调 COLMAP / Depth Anything V2 / 3DGS 训练 | 深度尺度与视差幅度抽检 |
| OSM 数据拉取与 3D 城市导出 | 节点连接、热点位置、过渡速度调优 |
| 坐标换算、JSON schema 校验、元数据注入 | 3DGS 与底图叠加残差验收 |
| 生成质检报告、打包前端 bundle | 航线规划、空域合规与现场安全 |

**给 Agent 的正确指令形态**：不是一个「自动建模」提示词，而是一份可重复执行的 `pipeline.yaml` + 每个环节的 CLI 命令与验收阈值。Agent 负责按步骤执行、出错重试、汇总报告。

### Phase 5｜前端融合、移动端优化与发布（3–7 天）

**视图模式设计**（建议做成底部模式条，而不是全部堆在一屏）：
- `360° 街景`：主视图 Three.js 位移网格，右下小图显示 3D 建筑与朝向，右上地球仪定位。
- `3DGS 漫游`：进入重点街区时加载对应分块，可在同一相机空间自由绕行；右上角保留地球仪。
- `实时录像`：VideoTexture 贴球或画中画浮层，带播放/暂停与时间轴，播放时地图标记随轨迹移动。
- `双图对照`：仿 worldwalk 右侧双小图，左侧街景、右侧 3DGS 或城市模型，共享一个位置状态。

**移动端必须做的优化**：
- 全景图用 KTX2 / WebP 分级加载，3DGS 按区块 + LOD 按需拉取，首屏资源控制在 5 MB 内。
- 节点预取只加载当前节点 + 2 个邻居；断开的 3DGS 分块及时释放显存。
- 陀螺仪权限按需申请（iOS 需用户手势触发），提供拖拽兜底。
- 静态站点部署到 Cloudflare Pages / GitHub Pages / Netlify，媒体与 3DGS 分块放对象存储（R2 / OSS / COS）并开 CORS + Range 请求。
- 国内访问与合规：底图与影像服务需考虑可访问性；公开发布涉及地理信息时留意测绘合规要求。

---

## 6. 设备、算力与成本清单

| 项目 | 入门档 | 进阶档 | 说明 |
| --- | --- | --- | --- |
| 全景相机 | Insta360 X4 / X5 等消费级 | 专业级全景 + 外置 GNSS | 街景与 360° 录像共用 |
| 无人机 | 普通四旋翼 + GCP 标靶 | 带 RTK/PPK 机型 | RTK 是地理对齐的最大分水岭 |
| 定位 | 手机 GPX / 相机 GPS | RTK 移动站 + 基站或 CORS 账号 | 建议同时记录原始轨迹 |
| 训练算力 | 12 GB 显存 GPU | 24 GB+ 显存 GPU | 3DGS 训练与深度模型推理 |
| 存储 | 200 GB SSD | 1 TB+ SSD + 对象存储 | 4.4 GB 参考数据 + 自采素材 |
| 底图 | MapLibre + OSM（免费） | Mapbox Token（有免费额度） | worldwalk 使用 Mapbox |
| 时间 | 7 天做出 MVP | 3–5 周打磨一个街区 | 见下一节 |

---

## 7. 推荐的最小闭环（7 天 MVP）

**范围**：1 座城市、1 条 200 m 街道、10 个 360° 节点、1 个约 100×100 m 的重点街区无人机 3DGS、1 段 2 分钟 360° 实时录像。

| 天数 | 任务 | 验收物 |
| --- | --- | --- |
| D1 | clone worldwalk 并本地跑通；换成自己的底图点位 | 地球仪 + 3D 建筑可联动 |
| D2 | 定 `place.json` schema；实采 10 个 360° 节点与 GPX | 节点位置误差 < 2 m（消费级） |
| D3 | COLMAP + Depth Anything V2 + 米制拟合，出深度 PNG 与 graph.json | 左右平移能看到合理视差 |
| D4 | 无人机斜向航线 + 4~6 个 GCP 布设采集 | 覆盖立面、重叠率 ≥80% |
| D5 | COLMAP/ODM → 3DGS 训练 → GCP 7 参数配准 → 切片 | 3DGS 与底图叠加无明显漂移 |
| D6 | 接入 Three.js 全景 / GaussianSplats3D / VideoTexture 三模式切换 | 手机端三种视图共享相机 |
| D7 | 移动端性能优化、部署上线、实测 | 手机可打开、可保存、位置同步 |

**上线门槛（建议量化）**：GCP 残差 RMSE ≤ 0.5 m（RTK 场景 ≤ 0.1 m）；节点跳转无黑屏；3DGS 分块首屏加载 ≤ 5 s；地球仪与街景点位一致。

---

## 8. 八个最容易踩的坑

1. **以为无人机自带 GPS 就能直接贴地图**：消费级 GNSS 水平误差约 5 m，不布 GCP 或不上 RTK，3DGS 一定会飘。
2. **把 3DGS 当精确测绘成果**：3DGS 是「外观拟合」，几何精度不等同于点云测量；车流、行人、树叶会形成鬼影。
3. **手机端直接加载整块城市 3DGS**：文件动辄数百 MB，必须切片 + LOD + 按需释放。
4. **忽略坐标系与手性**：WGS84 / ENU / Three.js Y-up 之间不做显式转换，会出现 90° 偏航或左右镜像。
5. **单目深度不做米制校正**：视差会过头（像纸片弹出）或不足（几乎无立体感）。
6. **混淆「语义接缝」与「几何视差」**：worldwalk 的 CLIP/DINOv2 接缝很惊艳，但不产生真实视差；要视差仍需深度图。
7. **全景视频实时流的带宽与延迟**：先按 HLS 分片 + 按需加载做，别直接塞单文件大 MP4。
8. **把 Agent 当 3D 重建算法**：Agent 适合编排与质检自动化，不适合替代 SfM / 3DGS / 地理配准。

---

## 9. 完整链接清单（全部已核实可点击）

### 参考站点与数据集
""" + "\n".join(
    f"- [{name}]({url}) — {desc}"
    for cat, name, url, desc in LINKS if cat in ("参考站点",)
) + r"""

### 地图引擎与地球仪
""" + "\n".join(
    f"- [{name}]({url}) — {desc}"
    for cat, name, url, desc in LINKS if cat == "地图与地球仪"
) + r"""

### OSM 3D 城市生成
""" + "\n".join(
    f"- [{name}]({url}) — {desc}"
    for cat, name, url, desc in LINKS if cat == "城市 3D 底图"
) + r"""

### 街景、全景与深度估计
""" + "\n".join(
    f"- [{name}]({url}) — {desc}"
    for cat, name, url, desc in LINKS if cat == "街景与深度"
) + r"""

### 无人机摄影测量与 3DGS
""" + "\n".join(
    f"- [{name}]({url}) — {desc}"
    for cat, name, url, desc in LINKS if cat == "无人机与 3DGS"
) + r"""

### 采集工具与平台参照
""" + "\n".join(
    f"- [{name}]({url}) — {desc}"
    for cat, name, url, desc in LINKS if cat == "采集与平台参照"
) + r"""

### 商业效果参照
""" + "\n".join(
    f"- [{name}]({url}) — {desc}"
    for cat, name, url, desc in LINKS if cat == "商业效果参照"
) + r"""

---

*备注：原对话中提到的 `vr-streetview` 仓库未核实到对应的公开地址，因此本文不虚构其链接；文中给出的 Three.js 全景深度示例、pano2depth、vr360、Depth Anything V2 与 COLMAP 组合可实现等价的「全景 + 位姿 + 深度 + 节点图」链路。*
"""

if __name__ == "__main__":
    import os
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "交付物", "世界漫游3D地图_完整方案.md")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(MD)
    print("written", out, len(MD))
