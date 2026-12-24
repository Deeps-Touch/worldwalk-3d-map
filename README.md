# 世界漫游 3D 地图：可行性与制作步骤

参考 [worldwalk-4dp](https://worldwalk-4dp.pages.dev/)，评估「地球仪定位 + 3D 城市建筑 + 360° 街景 + 无人机 3DGS + 全景实时录像」融合的可行性，并给出完整操作流程、矢量图示、手机长图与可点击链接清单。

## 在线浏览

GitHub Pages 站点：`https://deeps-touch.github.io/worldwalk-3d-map/`

## 目录结构

```
.
├── index.html                     # GitHub Pages 主页（响应式，含图示、长图预览、链接目录）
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

`index.html` 与 `assets/` 即网站源码，可直接托管到任意静态站点服务。

依赖：Python 3、Playwright、Chrome、Pillow。

## 合规说明

无人机飞行需实名登记并遵守空域规定；城市测绘与地理信息公开发布需符合当地法规。
