# -*- coding: utf-8 -*-
"""生成两张手机长图 + 一份含可点击链接的 PDF。"""
import os, sys, html, shutil
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(__file__))
from content import LINKS

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "交付物")
TMP = os.path.join(BASE, "build", "html")
os.makedirs(OUT, exist_ok=True)
os.makedirs(TMP, exist_ok=True)
CHROME = os.environ.get("CHROME_PATH") or shutil.which("chrome") or shutil.which("google-chrome")

# ---------------------------------------------------------------------------
# 公共样式（长图版）
# ---------------------------------------------------------------------------
IMG_CSS = r"""
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body {
  width: 1080px; background: #080d1a; color: #e8eef9;
  font-family: "Microsoft YaHei","Segoe UI",sans-serif;
  -webkit-font-smoothing: antialiased;
}
.page {
  width: 1080px; padding: 48px 44px 64px;
  background:
    radial-gradient(900px 480px at 90% 0%, rgba(56,189,248,.16), transparent 70%),
    radial-gradient(700px 420px at 0% 22%, rgba(167,139,250,.12), transparent 70%),
    linear-gradient(180deg,#0b1226 0%,#080d1a 60%,#0a1020 100%);
}
.kicker { color:#38bdf8; font-size:24px; font-weight:700; letter-spacing:3px; margin-bottom:14px; }
.h1 { font-size:62px; line-height:1.22; font-weight:800; letter-spacing:-1px; color:#f8fbff; }
.h1 .grad { background:linear-gradient(90deg,#38bdf8,#34d399); -webkit-background-clip:text; color:transparent; }
.sub { font-size:29px; line-height:1.6; color:#a9b8d2; margin-top:18px; }
.meta { display:flex; gap:14px; flex-wrap:wrap; margin-top:26px; }
.tag { font-size:22px; padding:9px 18px; border-radius:999px; border:1px solid #2b3c60; background:#131d35; color:#93c5fd; }
.tag.g { color:#6ee7b7; border-color:#1f5a4a; background:#0f2a26; }
.tag.a { color:#fcd34d; border-color:#6b5220; background:#2a2210; }
.sec { margin-top:52px; }
.sec-h { display:flex; align-items:center; gap:16px; margin-bottom:22px; }
.sec-n { width:52px; height:52px; border-radius:16px; background:linear-gradient(135deg,#0ea5e9,#6366f1);
  display:flex; align-items:center; justify-content:center; font-size:28px; font-weight:800; color:#fff; flex:none; }
.sec-t { font-size:38px; font-weight:800; color:#f1f6ff; }
.sec-d { font-size:22px; color:#7f92b2; margin-top:4px; }
.card { background:#111a30; border:1px solid #243456; border-radius:24px; padding:30px 32px; margin-bottom:22px; }
.card.hl { border-color:#2b6cb0; background:linear-gradient(135deg,#102744,#111a30 70%); }
.card.warn { border-color:#8a5a1f; background:linear-gradient(135deg,#2b2111,#111a30 70%); }
.card.ok { border-color:#1f6b54; background:linear-gradient(135deg,#0e2a24,#111a30 70%); }
.card.bad { border-color:#8a3244; background:linear-gradient(135deg,#2b141d,#111a30 70%); }
.card-t { font-size:30px; font-weight:800; margin-bottom:14px; color:#f8fbff; }
.card-t .em { color:#38bdf8; }
.p { font-size:26px; line-height:1.72; color:#c3d0e6; }
.p + .p { margin-top:12px; }
strong { color:#f8fbff; font-weight:700; }
code { font-family:Consolas,"Microsoft YaHei",monospace; font-size:23px; color:#7dd3fc; background:#0b1428; padding:2px 8px; border-radius:7px; border:1px solid #1e3154; }
.grid3 { display:flex; gap:16px; }
.grid3 > * { flex:1; }
.mini { background:#0d162a; border:1px solid #223154; border-radius:18px; padding:20px; }
.mini-t { font-size:25px; font-weight:800; margin-bottom:10px; }
.mini-p { font-size:22px; line-height:1.6; color:#a8b8d3; }
.dot { display:inline-block; width:12px; height:12px; border-radius:50%; margin-right:9px; }
.b-cyan { color:#38bdf8; } .b-green { color:#34d399; } .b-amber { color:#fbbf24; } .b-rose { color:#fb7185; } .b-violet { color:#a78bfa; }
table { width:100%; table-layout:fixed; border-collapse:separate; border-spacing:0; font-size:23px; line-height:1.5; }
th { background:#182647; color:#93c5fd; font-weight:700; text-align:left; padding:16px 14px; border-top:1px solid #2a3d66; }
td { padding:15px 14px; border-top:1px solid #1e2d4c; color:#c8d5e9; vertical-align:top; }
tr:first-child th:first-child { border-radius:14px 0 0 0; }
tr:first-child th:last-child { border-radius:0 14px 0 0; }
.tbl-wrap { border:1px solid #243456; border-radius:18px; overflow:hidden; background:#0e172b; margin-bottom:22px; }
.yes { color:#34d399; font-weight:700; } .mid { color:#fbbf24; font-weight:700; } .no { color:#fb7185; font-weight:700; }
.svgbox { background:#0d162a; border:1px solid #243456; border-radius:22px; padding:16px; margin-bottom:22px; }
.svgbox svg { display:block; width:100%; height:auto; }
.step { position:relative; padding-left:96px; padding-bottom:34px; }
.step:not(:last-child)::before { content:""; position:absolute; left:33px; top:70px; bottom:-4px; width:3px; background:linear-gradient(180deg,#38bdf8,#4f46e5); opacity:.55; }
.step-badge { position:absolute; left:0; top:0; width:68px; height:68px; border-radius:20px;
  background:linear-gradient(135deg,#0284c7,#4f46e5); color:#fff; font-size:27px; font-weight:800;
  display:flex; align-items:center; justify-content:center; box-shadow:0 8px 24px rgba(14,165,233,.25); }
.step-body { background:#111a30; border:1px solid #243456; border-radius:22px; padding:24px 26px; }
.step-h { font-size:30px; font-weight:800; color:#f8fbff; margin-bottom:6px; }
.step-h span { font-size:21px; color:#7dd3fc; font-weight:600; margin-left:10px; }
.kv { display:flex; gap:16px; flex-wrap:wrap; margin-top:16px; }
.kv-item { flex:1 1 42%; background:#0b1428; border-radius:12px; padding:12px 14px; border:1px solid #1c2b4a; }
.kv-k { font-size:20px; color:#7f92b2; margin-bottom:4px; }
.kv-v { font-size:22px; color:#dce7f9; line-height:1.5; }
.code { background:#080f1f; border:1px solid #213257; border-radius:16px; padding:20px 22px;
  font-family:Consolas,"Microsoft YaHei",monospace; font-size:21px; line-height:1.75; color:#a5d8ff; white-space:pre-wrap; word-break:break-all; margin:14px 0; }
.bullets { list-style:none; }
.bullets li { font-size:25px; line-height:1.68; color:#c3d0e6; padding-left:32px; position:relative; margin-bottom:10px; }
.bullets li::before { content:"▸"; position:absolute; left:0; color:#38bdf8; font-weight:800; }
.link-row { font-size:22px; line-height:1.6; padding:11px 0; border-bottom:1px solid #1d2b49; color:#c8d5e9; }
.link-row b { color:#7dd3fc; }
.link-row span { color:#6f84a8; font-size:20px; }
.foot { margin-top:56px; padding-top:26px; border-top:1px solid #223154; font-size:22px; color:#7f92b2; line-height:1.7; }
"""

# ---------------------------------------------------------------------------
# SVG 图示
# ---------------------------------------------------------------------------
def svg_worldwalk():
    return r"""<svg viewBox="0 0 960 470" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1e3a5f"/><stop offset="0.55" stop-color="#475569"/><stop offset="1" stop-color="#0f172a"/></linearGradient>
    <linearGradient id="seam" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#38bdf8" stop-opacity="0"/><stop offset="0.5" stop-color="#38bdf8" stop-opacity="0.45"/><stop offset="1" stop-color="#34d399" stop-opacity="0"/></linearGradient>
  </defs>
  <rect x="8" y="8" width="944" height="454" rx="24" fill="#0b1428" stroke="#2a3d66" stroke-width="2"/>
  <text x="36" y="46" fill="#93c5fd" font-size="22" font-weight="700">worldwalk-4dp 界面拆解</text>
  <!-- 主视图 -->
  <rect x="34" y="66" width="596" height="366" rx="16" fill="url(#sky)" stroke="#38bdf8" stroke-width="2"/>
  <path d="M34 290 L120 250 L210 285 L320 220 L420 275 L540 230 L630 280 L630 432 L34 432 Z" fill="#16233c"/>
  <rect x="34" y="66" width="596" height="366" rx="16" fill="url(#seam)"/>
  <path d="M330 66 C 315 180, 350 290, 325 432" stroke="#34d399" stroke-width="3" stroke-dasharray="9 7" fill="none"/>
  <rect x="56" y="88" width="330" height="42" rx="10" fill="#0b1428" fill-opacity="0.85"/>
  <text x="72" y="117" fill="#e2e8f0" font-size="22" font-weight="700">主视图：360° 全景 + 多频段接缝融合</text>
  <rect x="56" y="358" width="520" height="52" rx="10" fill="#0b1428" fill-opacity="0.85"/>
  <text x="74" y="391" fill="#7dd3fc" font-size="21">转身 → 视觉相似街道 → 跨城（无几何视差）</text>
  <!-- 右上地球仪 -->
  <rect x="652" y="66" width="274" height="172" rx="16" fill="#0f1b33" stroke="#2a3d66" stroke-width="2"/>
  <circle cx="789" cy="150" r="56" fill="#122c4a" stroke="#38bdf8" stroke-width="2"/>
  <ellipse cx="789" cy="150" rx="26" ry="56" fill="none" stroke="#38bdf8" stroke-opacity="0.45"/>
  <line x1="733" y1="150" x2="845" y2="150" stroke="#38bdf8" stroke-opacity="0.45"/>
  <circle cx="804" cy="134" r="7" fill="#fbbf24"/>
  <text x="672" y="222" fill="#e2e8f0" font-size="20" font-weight="700">右上：地球仪定位</text>
  <!-- 右下 3D 建筑 -->
  <rect x="652" y="256" width="274" height="176" rx="16" fill="#0f1b33" stroke="#2a3d66" stroke-width="2"/>
  <g stroke="#7dd3fc" stroke-width="1.6" fill="#1e3a5f">
    <polygon points="700,380 730,362 730,310 700,328"/>
    <polygon points="730,362 760,380 760,328 730,310" fill="#17304f"/>
    <polygon points="700,328 730,310 760,328 730,346" fill="#2b5a86"/>
    <polygon points="768,392 804,372 804,292 768,312" fill="#224a73"/>
    <polygon points="804,372 840,392 840,312 804,292" fill="#17304f"/>
    <polygon points="768,312 804,292 840,312 804,332" fill="#2b5a86"/>
    <polygon points="850,372 874,358 874,318 850,332" fill="#1e3a5f"/>
    <polygon points="874,358 898,372 898,332 874,318" fill="#17304f"/>
  </g>
  <text x="672" y="416" fill="#e2e8f0" font-size="20" font-weight="700">右下：城市 3D 建筑</text>
</svg>"""

def svg_arch():
    return r"""<svg viewBox="0 0 960 620" xmlns="http://www.w3.org/2000/svg">
  <defs><marker id="arr" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto"><path d="M0,0 L10,4 L0,8 Z" fill="#38bdf8"/></marker></defs>
  <rect x="150" y="14" width="660" height="66" rx="16" fill="#102b47" stroke="#38bdf8" stroke-width="2"/>
  <text x="480" y="56" text-anchor="middle" fill="#e0f2fe" font-size="24" font-weight="800">真值锚：WGS84 (EPSG:4326) + 局部 ENU 米制</text>
  <!-- 三列 -->
  <rect x="24" y="126" width="288" height="200" rx="18" fill="#111c34" stroke="#2a3d66" stroke-width="2"/>
  <text x="168" y="164" text-anchor="middle" fill="#38bdf8" font-size="23" font-weight="800">① 360° 街景节点</text>
  <text x="48" y="202" fill="#cbd5e1" font-size="19">全景相机 / 双鱼眼拼接</text>
  <text x="48" y="236" fill="#cbd5e1" font-size="19">COLMAP 位姿 + 稀疏点云</text>
  <text x="48" y="270" fill="#cbd5e1" font-size="19">Depth Anything V2 + 米制拟合</text>
  <text x="48" y="304" fill="#7dd3fc" font-size="19">16bit 深度 PNG + graph.json</text>

  <rect x="336" y="126" width="288" height="200" rx="18" fill="#111c34" stroke="#2a3d66" stroke-width="2"/>
  <text x="480" y="164" text-anchor="middle" fill="#34d399" font-size="23" font-weight="800">② 无人机 3DGS</text>
  <text x="360" y="202" fill="#cbd5e1" font-size="19">斜向 45–60° 航线 + RTK/GCP</text>
  <text x="360" y="236" fill="#cbd5e1" font-size="19">COLMAP/ODM → 3DGS 训练</text>
  <text x="360" y="270" fill="#cbd5e1" font-size="19">7 参数相似变换 → ENU → WGS84</text>
  <text x="360" y="304" fill="#6ee7b7" font-size="19">.splat 分块 + transform.json</text>

  <rect x="648" y="126" width="288" height="200" rx="18" fill="#111c34" stroke="#2a3d66" stroke-width="2"/>
  <text x="792" y="164" text-anchor="middle" fill="#fbbf24" font-size="23" font-weight="800">③ 全景实时录像</text>
  <text x="672" y="202" fill="#cbd5e1" font-size="19">360° 相机连续录制</text>
  <text x="672" y="236" fill="#cbd5e1" font-size="19">HLS / MP4 切片 + GPX</text>
  <text x="672" y="270" fill="#cbd5e1" font-size="19">时间戳 → 最近 place_id</text>
  <text x="672" y="304" fill="#fcd34d" font-size="19">现场感浮层 + 点位同步</text>

  <line x1="168" y1="80" x2="168" y2="122" stroke="#38bdf8" stroke-width="2" marker-end="url(#arr)"/>
  <line x1="480" y1="80" x2="480" y2="122" stroke="#38bdf8" stroke-width="2" marker-end="url(#arr)"/>
  <line x1="792" y1="80" x2="792" y2="122" stroke="#38bdf8" stroke-width="2" marker-end="url(#arr)"/>
  <line x1="168" y1="326" x2="440" y2="378" stroke="#38bdf8" stroke-width="2"/>
  <line x1="480" y1="326" x2="480" y2="378" stroke="#38bdf8" stroke-width="2"/>
  <line x1="792" y1="326" x2="520" y2="378" stroke="#38bdf8" stroke-width="2"/>

  <rect x="230" y="382" width="500" height="60" rx="16" fill="#1d3557" stroke="#7dd3fc" stroke-width="2"/>
  <text x="480" y="420" text-anchor="middle" fill="#f8fbff" font-size="23" font-weight="800">统一 place_id / lat / lon / alt / heading</text>

  <rect x="24" y="484" width="288" height="106" rx="16" fill="#0f1b33" stroke="#2a3d66" stroke-width="2"/>
  <text x="168" y="524" text-anchor="middle" fill="#e2e8f0" font-size="21" font-weight="700">主视图 A</text>
  <text x="168" y="560" text-anchor="middle" fill="#94a3b8" font-size="19">Three.js 全景位移网格</text>
  <rect x="336" y="484" width="288" height="106" rx="16" fill="#0f1b33" stroke="#2a3d66" stroke-width="2"/>
  <text x="480" y="524" text-anchor="middle" fill="#e2e8f0" font-size="21" font-weight="700">主视图 B</text>
  <text x="480" y="560" text-anchor="middle" fill="#94a3b8" font-size="19">3DGS Web 渲染器</text>
  <rect x="648" y="484" width="288" height="106" rx="16" fill="#0f1b33" stroke="#2a3d66" stroke-width="2"/>
  <text x="792" y="524" text-anchor="middle" fill="#e2e8f0" font-size="21" font-weight="700">浮层 C</text>
  <text x="792" y="560" text-anchor="middle" fill="#94a3b8" font-size="19">VideoTexture 实时录像</text>
  <line x1="480" y1="442" x2="480" y2="480" stroke="#38bdf8" stroke-width="2" marker-end="url(#arr)"/>
</svg>"""

def svg_align():
    return r"""<svg viewBox="0 0 960 520" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="a2" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto"><path d="M0,0 L10,4 L0,8 Z" fill="#38bdf8"/></marker>
    <marker id="a2g" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto"><path d="M0,0 L10,4 L0,8 Z" fill="#34d399"/></marker>
    <marker id="a2y" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto"><path d="M0,0 L10,4 L0,8 Z" fill="#fbbf24"/></marker>
    <marker id="a2r" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto"><path d="M0,0 L10,4 L0,8 Z" fill="#fb7185"/></marker>
  </defs>
  <rect x="300" y="12" width="360" height="58" rx="14" fill="#1d3557" stroke="#38bdf8" stroke-width="2"/>
  <text x="480" y="50" text-anchor="middle" fill="#f8fbff" font-size="23" font-weight="800">无人机斜向航线采集（重叠 ≥80%）</text>
  <line x1="480" y1="70" x2="480" y2="106" stroke="#38bdf8" stroke-width="2" marker-end="url(#a2)"/>
  <polygon points="500,110 720,164 500,218 280,164" fill="#162a48" stroke="#fbbf24" stroke-width="2"/>
  <text x="500" y="172" text-anchor="middle" fill="#fde68a" font-size="21" font-weight="700">有 RTK/PPK 且帧时间同步？</text>

  <line x1="280" y1="164" x2="254" y2="164" stroke="#34d399" stroke-width="2" marker-end="url(#a2g)"/>
  <text x="267" y="150" text-anchor="middle" fill="#6ee7b7" font-size="19" font-weight="700">是</text>
  <rect x="24" y="116" width="226" height="96" rx="16" fill="#0f2a24" stroke="#34d399" stroke-width="2"/>
  <text x="137" y="154" text-anchor="middle" fill="#6ee7b7" font-size="21" font-weight="800">直接建 ENU</text>
  <text x="137" y="188" text-anchor="middle" fill="#cbd5e1" font-size="17">转 WGS84 · 厘米～分米</text>

  <line x1="500" y1="218" x2="500" y2="258" stroke="#fbbf24" stroke-width="2" marker-end="url(#a2y)"/>
  <text x="532" y="244" fill="#fbbf24" font-size="20" font-weight="700">否</text>
  <polygon points="500,262 720,316 500,370 280,316" fill="#2a2210" stroke="#fbbf24" stroke-width="2"/>
  <text x="500" y="324" text-anchor="middle" fill="#fde68a" font-size="21" font-weight="700">能布 ≥4 个已知 GCP？</text>

  <line x1="280" y1="316" x2="254" y2="316" stroke="#fbbf24" stroke-width="2" marker-end="url(#a2y)"/>
  <text x="267" y="302" text-anchor="middle" fill="#fbbf24" font-size="19" font-weight="700">是</text>
  <rect x="24" y="268" width="226" height="96" rx="16" fill="#2a2210" stroke="#fbbf24" stroke-width="2"/>
  <text x="137" y="306" text-anchor="middle" fill="#fcd34d" font-size="21" font-weight="800">7 参数相似变换</text>
  <text x="137" y="340" text-anchor="middle" fill="#cbd5e1" font-size="19">p' = s·R·p + t</text>

  <line x1="500" y1="370" x2="500" y2="410" stroke="#fb7185" stroke-width="2" marker-end="url(#a2r)"/>
  <text x="532" y="396" fill="#fb7185" font-size="20" font-weight="700">否</text>
  <rect x="280" y="414" width="656" height="88" rx="16" fill="#2b141d" stroke="#fb7185" stroke-width="2"/>
  <text x="608" y="452" text-anchor="middle" fill="#fda4af" font-size="22" font-weight="800">仅作「概览层」，不要叠加高精底图</text>
  <text x="608" y="484" text-anchor="middle" fill="#cbd5e1" font-size="19">消费级 GNSS 水平约 CE90 5.26 m，垂直 LE90 0.56 m</text>
</svg>"""

def svg_timeline():
    rows = [
        ("D1", "复刻 worldwalk", "地球仪 + 3D 建筑可联动", "#38bdf8"),
        ("D2", "定数据契约 + 采 10 个节点", "节点位置误差 &lt; 2 m", "#38bdf8"),
        ("D3", "COLMAP + 深度 + 米制拟合", "左右平移有合理视差", "#34d399"),
        ("D4", "无人机斜向航线 + 4~6 个 GCP", "重叠 ≥80%，覆盖立面", "#fbbf24"),
        ("D5", "3DGS 训练 + GCP 配准 + 切片", "与底图叠加无明显漂移", "#34d399"),
        ("D6", "三视图切换 + 统一相机", "手机端共享位置状态", "#a78bfa"),
        ("D7", "移动端优化 + 部署实测", "手机可打开、可保存", "#38bdf8"),
    ]
    parts = ['<svg viewBox="0 0 960 548" xmlns="http://www.w3.org/2000/svg">',
             '<line x1="76" y1="40" x2="76" y2="510" stroke="#2a3d66" stroke-width="4"/>']
    for i, (d, task, out, c) in enumerate(rows):
        y = 24 + i * 72
        parts.append(f'<circle cx="76" cy="{y+28}" r="26" fill="{c}"/>')
        parts.append(f'<text x="76" y="{y+36}" text-anchor="middle" fill="#08101f" font-size="21" font-weight="800">{d}</text>')
        parts.append(f'<rect x="122" y="{y}" width="818" height="58" rx="14" fill="#111c34" stroke="#243456" stroke-width="2"/>')
        parts.append(f'<text x="146" y="{y+37}" fill="#f1f5f9" font-size="22" font-weight="700">{task}</text>')
        parts.append(f'<text x="922" y="{y+37}" text-anchor="end" fill="{c}" font-size="19">{out}</text>')
    parts.append('</svg>')
    return "".join(parts)

# ---------------------------------------------------------------------------
# 长图 1：操作流程长图
# ---------------------------------------------------------------------------
PHASES = [
    ("0", "复刻参考站，先跑通交互", "1–2 天",
     "worldwalk 源码 / MapLibre globe / osm2threejs",
     "地球仪 + 3D 建筑 + 全景联动原型",
     "clone → npm install → share-data.mjs pull (4.4GB) → npm run dev；不依赖 Token 可改用 MapLibre + osm2threejs。"),
    ("1", "锁定采集规范与数据契约", "0.5–1 天",
     "目标街道、采样间距 8–15 m、place.json schema",
     "用占位图 + 真经纬度跑通前端加载",
     "先定 WGS84 / ENU、真北朝向与精度标签；三条管线都按同一份 place_id 输出，避免事后返工。"),
    ("2", "360° 街景 + 深度视差", "2–5 天",
     "全景相机 / COLMAP / Depth Anything V2",
     "全景 JPG + 16bit 深度 PNG + graph.json",
     "单目深度用 SfM 稀疏点 RANSAC 拟合到米制；Three.js 位移网格实现近大远小的视差平移。"),
    ("3", "无人机斜向 3DGS + GPS 对齐", "3–7 天",
     "斜向 45–60° 航线 / RTK 或 GCP / 3DGS",
     ".splat 分块 + transform.json（附残差报告）",
     "GCP 求 7 参数相似变换 → ENU → WGS84；按 100–200 m 切片 + LOD，手机端按需加载。"),
    ("4", "Agent 编排 + 人工质量门控", "贯穿全程",
     "pipeline.yaml / CLI 脚本 / schema 校验",
     "可重复执行的流水线 + 质检报告",
     "Agent 负责抽帧、调 SfM/深度/3DGS、坐标换算；人负责 GCP、尺度抽检、接缝与残差验收。"),
    ("5", "前端融合、移动端优化与发布", "3–7 天",
     "Three.js + GaussianSplats3D + VideoTexture",
     "手机可打开的三模式交互站点",
     "底部模式条切换 360/3DGS/实时录像；右上地球仪 + 右下 3D 建筑同步；静态托管 + 对象存储。"),
]

def html_long_flow():
    steps = []
    for num, title, dur, tool, out, desc in PHASES:
        steps.append(f"""
        <div class="step">
          <div class="step-badge">{num}</div>
          <div class="step-body">
            <div class="step-h">{title}<span>{dur}</span></div>
            <div class="p">{desc}</div>
            <div class="kv">
              <div class="kv-item"><div class="kv-k">工具 / 输入</div><div class="kv-v">{tool}</div></div>
              <div class="kv-item"><div class="kv-k">阶段产出 / 验收</div><div class="kv-v">{out}</div></div>
            </div>
          </div>
        </div>""")
    return f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><style>{IMG_CSS}</style></head><body>
<div class="page">
  <div class="kicker">FEASIBILITY &amp; WORKFLOW · 01 / 02</div>
  <div class="h1">地球仪 · 3D 城市<br><span class="grad">街景 + 3DGS 交互地图</span></div>
  <div class="sub">可行性判断与操作流程长图｜参考 worldwalk-4dp，按手机竖屏排版，可长按保存</div>
  <div class="meta"><span class="tag">2026-12-24</span><span class="tag g">整体可行</span><span class="tag a">7 天出 MVP</span><span class="tag">详细版见第 2 张</span></div>

  <div class="sec">
    <div class="sec-h"><div class="sec-n">01</div><div><div class="sec-t">一句话结论</div><div class="sec-d">先给判断，再给路径</div></div></div>
    <div class="card hl">
      <div class="card-t"><span class="em">可行</span>，但不是「视频丢给 Agent 一键出片」</div>
      <div class="p">正确路径是：<strong>开源底座 + 三条采集管线 + 统一地理锚点 + Agent 编排 + 人工质检</strong>。目前不存在「GPT6.3A」这类一键生成地理对齐 3DGS 的模型；Agent 负责串联工具，3D 重建与地理配准仍靠专门算法。</div>
    </div>
    <div class="card ok">
      <div class="card-t"><span class="b-green">●</span> 关键发现：worldwalk 源码已开源</div>
      <div class="p">右侧两块小图并不是自研城市建模，而是 <strong>Mapbox 地球仪 + 3D 建筑图层</strong>；主视图是 Mapillary 360° 全景，用 CLIP + DINOv2 找相似接缝、多频段融合实现「转身跨城」。数据公开在 R2（约 4.4 GB），本地 3 条命令即可跑通。</div>
    </div>
  </div>

  <div class="sec">
    <div class="sec-h"><div class="sec-n">02</div><div><div class="sec-t">可行性三色分级</div><div class="sec-d">先看哪些不用自研，哪些是真正的难点</div></div></div>
    <div class="grid3">
      <div class="mini" style="border-color:#1f6b54;">
        <div class="mini-t b-green">✓ 成熟可直接用</div>
        <div class="mini-p">地球仪定位<br>OSM / Mapbox 3D 建筑<br>360° 节点街景<br>全景录像浮层<br>地图内嵌全景过渡</div>
      </div>
      <div class="mini" style="border-color:#8a5a1f;">
        <div class="mini-t b-amber">△ 需工程集成</div>
        <div class="mini-p">无人机斜向 3DGS<br>RTK / GCP 地理配准<br>三视图共享相机<br>分块 LOD 与移动端性能</div>
      </div>
      <div class="mini" style="border-color:#8a3244;">
        <div class="mini-t b-rose">✕ 不要指望</div>
        <div class="mini-p">Agent 一键从视频生成<br>地理对齐的 3DGS<br>自动判定残差与接缝质量</div>
      </div>
    </div>
  </div>

  <div class="sec">
    <div class="sec-h"><div class="sec-n">03</div><div><div class="sec-t">界面参考：右侧两小图怎么来</div><div class="sec-d">worldwalk-4dp 的布局拆解</div></div></div>
    <div class="svgbox">{svg_worldwalk()}</div>
    <div class="card"><div class="p">要复刻「设计感」，优先解决<strong>位置感 + 联动</strong>；自托管可用 MapLibre globe 投影 + <code>osm2threejs</code> 从 OSM 生成建筑体块，零采集成本。真实 3DGS 只在重点街区做局部增强图层。</div></div>
  </div>

  <div class="sec">
    <div class="sec-h"><div class="sec-n">04</div><div><div class="sec-t">总体架构：三条数据如何合流</div><div class="sec-d">一切以 WGS84 / ENU 为唯一真值锚</div></div></div>
    <div class="svgbox">{svg_arch()}</div>
  </div>

  <div class="sec">
    <div class="sec-h"><div class="sec-n">05</div><div><div class="sec-t">制作流程：6 个阶段</div><div class="sec-d">按顺序执行，每阶段都有明确验收物</div></div></div>
    {''.join(steps)}
  </div>

  <div class="sec">
    <div class="sec-h"><div class="sec-n">06</div><div><div class="sec-t">最关键分支：3DGS 如何对齐 GPS</div><div class="sec-d">决定 3DGS 能不能贴到地图上</div></div></div>
    <div class="svgbox">{svg_align()}</div>
    <div class="card warn"><div class="p"><strong>记忆点：</strong>RTK/PPK + 帧时间同步 → 厘米～分米级；普通 GPS + GCP 相似变换 → 分米～米级；只有消费级 GNSS → 约 5 m 级，只能当概览层，别叠高精底图。</div></div>
  </div>

  <div class="sec">
    <div class="sec-h"><div class="sec-n">07</div><div><div class="sec-t">7 天最小闭环（MVP）</div><div class="sec-d">1 城 · 200 m 街道 · 10 节点 · 1 街区 3DGS · 1 段全景录像</div></div></div>
    <div class="svgbox">{svg_timeline()}</div>
    <div class="card ok"><div class="card-t">上线验收门槛</div><div class="p">GCP 残差 RMSE ≤ 0.5 m（RTK 场景 ≤ 0.1 m）· 节点跳转无黑屏 · 3DGS 分块首屏加载 ≤ 5 s · 地球仪与街景点位一致。</div></div>
  </div>

  <div class="sec">
    <div class="sec-h"><div class="sec-n">08</div><div><div class="sec-t">下一步</div><div class="sec-d">准备事项</div></div></div>
    <div class="card hl">
      <div class="p">① 先跑通 worldwalk 本地 Demo，确认视觉目标；<br>② 选定 1 条 200 m 街道与 1 个小街区；<br>③ 确认无人机是否带 RTK，若无则准备 4–6 个 GCP 标靶；<br>④ GPU 建议 ≥12 GB 显存（3DGS 训练）。</div>
    </div>
  </div>

  <div class="foot">第 2 张长图包含：可行性分级表、数据契约 JSON、采集参数、Agent 分工、设备成本、八大坑与全部项目链接。<br>另附完整 Markdown 与可点击链接 PDF，可配套保存。</div>
</div></body></html>"""

# ---------------------------------------------------------------------------
# 长图 2：详细方案长图
# ---------------------------------------------------------------------------
FEAS_ROWS = [
    ("地球仪定位小图", '<span class="yes">✓ 成熟</span>', "MapLibre / Mapbox 原生 globe 投影 + GeoJSON", "复用 worldwalk / MapLibre"),
    ("城市 3D 建筑", '<span class="yes">✓ 成熟</span>', "worldwalk 用底图 3D 建筑；可自托管 OSM 生成", "osm2threejs / OSM2World"),
    ("360° 街景漫游", '<span class="yes">✓ 成熟</span>', "全景球 + 热点；带视差需深度图 + 位移网格", "Three.js 深度示例 / vr360"),
    ("全景实时录像", '<span class="yes">✓ 成熟</span>', "VideoTexture 贴球或画中画，HLS 流", "Three.js / 独立播放器"),
    ("无人机斜向 3DGS", '<span class="mid">△ 需集成</span>', "能测，必须解决位姿、尺度与地理配准", "COLMAP + 3DGS + RTK/GCP"),
    ("3DGS 对齐 GPS", '<span class="mid">△ 关键难点</span>', "纯 GPS 约 5 m；RTK + GCP 可达分米～厘米", "7 参数相似变换 → ENU → WGS84"),
    ("三视图共享相机", '<span class="mid">△ 需自研</span>', "三套渲染器不同，需统一 place_id 与朝向", "前端分层 + 相机状态机"),
    ("Agent 自动建模", '<span class="no">✕ 不现实</span>', "无一键生成地理对齐 3DGS 的通用模型", "Agent 编排 + 人工质检"),
]
ALIGN_ROWS = [
    ("RTK/PPK + 逐帧时间同步", "分米～厘米级", "高精度 GNSS 逐帧标记，直接建局部 ENU 再转 WGS84", "重点街区，需严丝合缝"),
    ("普通 GPS + 地面控制点 GCP", "分米～米级", "≥4 个已知坐标 AprilTag / RTK 实测点，求 7 参数相似变换", "性价比最高，推荐"),
    ("仅消费级 GPS 元数据", "约 CE90 5.26 m", "直接带 GNSS 元数据重建（垂直 LE90 ≈ 0.56 m）", "只做概览层，不叠高精底图"),
]
AGENT_ROWS = [
    ("视频抽帧 / 双鱼眼拼接", "GCP 实地布设与坐标核验"),
    ("调 COLMAP / Depth Anything V2 / 3DGS 训练", "深度尺度与视差幅度抽检"),
    ("OSM 拉取与 3D 城市导出", "节点连接、热点位置、过渡速度调优"),
    ("坐标换算 / schema 校验 / 元数据注入", "3DGS 与底图叠加残差验收"),
    ("生成质检报告 / 打包前端 bundle", "航线规划、空域合规与现场安全"),
]
COST_ROWS = [
    ("全景相机", "Insta360 X4 / X5 等消费级", "专业全景 + 外置 GNSS", "街景与实时录像共用"),
    ("无人机", "普通四旋翼 + GCP 标靶", "带 RTK / PPK 机型", "RTK 是地理对齐分水岭"),
    ("定位", "手机 GPX / 相机 GPS", "RTK 移动站 + 基站或 CORS", "同时保存原始轨迹"),
    ("算力", "≥12 GB 显存 GPU", "≥24 GB 显存 GPU", "3DGS 训练 + 深度推理"),
    ("存储", "200 GB SSD", "1 TB+ SSD + 对象存储", "参考数据即 4.4 GB"),
    ("底图", "MapLibre + OSM（免费）", "Mapbox Token（有免费额度）", "worldwalk 用 Mapbox"),
]
MVP_ROWS = [
    ("D1", "clone worldwalk 并本地跑通；换自己的底图点位", "地球仪 + 3D 建筑可联动"),
    ("D2", "定 place.json schema；实采 10 个 360° 节点与 GPX", "节点位置误差 < 2 m（消费级）"),
    ("D3", "COLMAP + Depth Anything V2 + 米制拟合，出深度与图", "左右平移能看到合理视差"),
    ("D4", "无人机斜向航线 + 4~6 个 GCP 布设采集", "覆盖立面，重叠率 ≥80%"),
    ("D5", "COLMAP/ODM → 3DGS → GCP 7 参数配准 → 切片", "3DGS 与底图无明显漂移"),
    ("D6", "接入全景 / 3DGS / VideoTexture 三模式切换", "手机端三种视图共享相机"),
    ("D7", "移动端性能优化、部署上线、真机实测", "手机可打开、可保存、位置同步"),
]
PITFALLS = [
    ("以为无人机自带 GPS 就能贴地图", "消费级 GNSS 水平误差约 5 m；不布 GCP 或不上 RTK，3DGS 一定会飘。"),
    ("把 3DGS 当精确测绘成果", "3DGS 是外观拟合，几何精度不等同于测量；车流、行人、树叶会形成鬼影。"),
    ("手机端加载整块城市 3DGS", "文件动辄数百 MB，必须按区块 + LOD 按需加载并及时释放显存。"),
    ("忽略坐标系与手性", "WGS84 / ENU / Three.js Y-up 之间不做显式转换，会 90° 偏航或左右镜像。"),
    ("单目深度不做米制校正", "视差会过头（纸片弹出感）或不足（几乎无立体感）。"),
    ("混淆语义接缝与几何视差", "CLIP/DINOv2 接缝很惊艳但不产生真实视差；要视差仍需深度图。"),
    ("全景录像直接塞单文件 MP4", "带宽与延迟大；用 HLS 分片 + 按需加载，并用时间戳关联 place_id。"),
    ("把 Agent 当 3D 重建算法", "Agent 适合编排与质检自动化，替代不了 SfM / 3DGS / 地理配准。"),
]

def tbl(headers, rows, widths=None):
    cols = "".join(f'<col style="width:{w}">' for w in widths) if widths else ""
    h = "".join(f"<th>{x}</th>" for x in headers)
    b = ""
    for r in rows:
        b += "<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>"
    return f'<div class="tbl-wrap"><table>{cols}<thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'

def link_groups():
    cats = ["参考站点", "地图与地球仪", "城市 3D 底图", "街景与深度", "无人机与 3DGS", "采集与平台参照", "商业效果参照"]
    out = []
    for c in cats:
        out.append(f'<div class="card" style="padding:22px 26px;"><div class="card-t b-cyan" style="font-size:26px;margin-bottom:10px;">{c}</div>')
        for cat, name, url, desc in LINKS:
            if cat == c:
                dom = url.split("//")[-1].split("/")[0]
                out.append(f'<div class="link-row"><b>{html.escape(name)}</b><br><span>{dom} · {html.escape(desc)}</span></div>')
        out.append("</div>")
    return "".join(out)

def html_long_detail():
    pit = "".join(
        f'<div class="card" style="padding:20px 24px;margin-bottom:14px;"><div class="card-t" style="font-size:26px;margin-bottom:8px;">{i}. {t}</div><div class="p" style="font-size:23px;">{d}</div></div>'
        for i, (t, d) in enumerate(PITFALLS, 1)
    )
    return f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><style>{IMG_CSS}</style></head><body>
<div class="page">
  <div class="kicker">TECHNICAL BLUEPRINT · 02 / 02</div>
  <div class="h1">详细技术方案<br><span class="grad">参数 · 契约 · 风险 · 链接</span></div>
  <div class="sub">配合第 1 张「操作流程长图」阅读｜全部链接已核实，配套 MD 与 PDF 中可直接点击</div>
  <div class="meta"><span class="tag">2026-12-24</span><span class="tag g">38 个已核实链接</span><span class="tag a">含参数与验收标准</span></div>

  <div class="sec">
    <div class="sec-h"><div class="sec-n">01</div><div><div class="sec-t">可行性逐项分级</div></div></div>
    {tbl(["模块", "可行性", "依据", "推荐路线"], FEAS_ROWS, ["22%", "15%", "35%", "28%"])}
    <div class="card warn"><div class="p"><strong>关于「GPT6.3A 或类似 Agent 自动建模」：</strong>目前没有能从街景视频直接生成地理对齐高画质 3DGS 的通用模型。3DGS 训练、GCP 配准与深度尺度校正仍是专项算法；Agent 的合理定位是<strong>管线编排器</strong>。</div></div>
  </div>

  <div class="sec">
    <div class="sec-h"><div class="sec-n">02</div><div><div class="sec-t">worldwalk 的 4 层结构</div><div class="sec-d">先看懂要复刻什么</div></div></div>
    <div class="svgbox">{svg_worldwalk()}</div>
    <ul class="bullets">
      <li><strong>主视图</strong>：4096×2048 水平校正全景，用像素差 + CLIP + DINOv2 找跨城最佳接缝，着色器多频段混合。</li>
      <li><strong>右上小图</strong>：Mapbox globe 投影上标出当前全景经纬度。</li>
      <li><strong>右下小图</strong>：Mapbox 局部 3D 建筑与相机朝向，<strong>不是自研建模</strong>。</li>
      <li><strong>路线图</strong>：1,836 张全景 / 54 城，浏览器按接缝质量 × 绕路 × 等待搜链。</li>
    </ul>
    <div class="code">git clone https://github.com/afifi-yusuf/worldwalk.git
npm install
node scripts/share-data.mjs pull   # 约 4.4 GB，可断点续传
npm run dev</div>
  </div>

  <div class="sec">
    <div class="sec-h"><div class="sec-n">03</div><div><div class="sec-t">统一数据契约</div><div class="sec-d">三管线共用同一 place_id 与坐标基准</div></div></div>
    <div class="code">{{
  "place_id": "city-001-node-017",
  "city": "Hangzhou", "lat": 30.2741, "lon": 120.1551,
  "alt_m": 18.42, "heading_deg": 132.5, "pitch_deg": 0,
  "timestamp": "2026-12-24T09:12:33+08:00",
  "accuracy_m": 0.08, "pose_source": "RTK / GCP / consumer-GPS",
  "assets": {{
    "pano_360": "pano/017.jpg", "depth_16bit": "depth/017.png",
    "splat_chunk": "splat/chunk_003.splat",
    "splat_transform": "splat/chunk_003_transform.json",
    "live_video": "video/seq_02.m3u8"
  }},
  "neighbors": ["city-001-node-016", "city-001-node-018"]
}}</div>
    <div class="card"><div class="p"><strong>坐标与朝向：</strong>WGS84 为真值，局部计算转 ENU（米）；<code>heading_deg</code> 以真北 0° 顺时针为正；须显式完成 GIS(Z-up,+Y北) → Three.js(Y-up,-Z北) 转换，避免 90° 偏航或镜像。<code>pose_source</code> 与 <code>accuracy_m</code> 决定前端是否允许高精叠加。</div></div>
  </div>

  <div class="sec">
    <div class="sec-h"><div class="sec-n">04</div><div><div class="sec-t">街景管线参数（360° + 深度）</div></div></div>
    <ul class="bullets">
      <li>采样间距 <strong>8–15 m</strong> 一个 360° 节点；全景输出 <strong>4096×2048</strong> 等距柱状，地平线校正。</li>
      <li>COLMAP / OpenSfM 出位姿与稀疏点云；Depth Anything V2 / MiDaS 出相对深度。</li>
      <li>用稀疏点做 <strong>RANSAC 线性拟合（s + b）</strong> 把深度拉到米制 → 导出 16-bit 深度 PNG。</li>
      <li>Three.js 按深度生成位移网格；节点切换重投影相邻两节点并按距离混合填补遮挡。</li>
      <li>只要热点跳转而不要视差时，可直接用 vr360 或 worldwalk 混合着色器，跳过深度估计。</li>
    </ul>
    <div class="svgbox">{svg_arch()}</div>
  </div>

  <div class="sec">
    <div class="sec-h"><div class="sec-n">05</div><div><div class="sec-t">无人机斜向 3DGS 与地理对齐</div><div class="sec-d">全方案精度成败的关键</div></div></div>
    <div class="card"><div class="card-t b-amber">航线设计</div><div class="p">俯仰 <strong>45°–60°</strong> 斜向拍立面（纯正射只有屋顶）；航向/旁向重叠率 <strong>≥80%</strong>；街道两侧各一条航线 + 转角环绕；快门足够快、尽量同一时段飞行减少光照变化与动态鬼影。</div></div>
    <div class="svgbox">{svg_align()}</div>
    {tbl(["方案", "水平精度量级", "做法", "适用场景"], ALIGN_ROWS, ["28%", "16%", "36%", "20%"])}
    <div class="card"><div class="card-t">处理链路</div>
    <div class="code"># 1) 位姿与稀疏点云（或 OpenDroneMap 批处理）
colmap feature_extractor / exhaustive_matcher / mapper
# 2) 3DGS 训练（CUDA GPU，建议 ≥12 GB 显存）
python train.py -s &lt;colmap_output&gt; -m &lt;gs_output&gt;
# 3) GCP 求 7 参数相似变换：p_enu = s * R * p_local + t
# 4) 按 100~200 m 网格切片 + LOD → .splat + transform.json</div>
    <div class="p">浏览器端：<strong>GaussianSplats3D</strong>（与 Three.js 最顺）、<strong>SuperSplat</strong>（压缩/分块/编辑）、antimatter15/splat（轻量原型）；训练侧可选官方 gaussian-splatting 或更省显存的 gsplat。如视 Argus（ECCV 2026）代表从全景直接预测位姿与度量深度的新方向。</div></div>
  </div>

  <div class="sec">
    <div class="sec-h"><div class="sec-n">06</div><div><div class="sec-t">Agent 与人工分工</div><div class="sec-d">把 Agent 当编排器，而不是重建算法</div></div></div>
    {tbl(["交给 Agent / 脚本", "必须由人把关"], AGENT_ROWS, ["50%", "50%"])}
    <div class="card hl"><div class="p">给 Agent 的正确输入不是一句「自动建模」，而是一份可重复执行的 <code>pipeline.yaml</code> + 每步 CLI 命令 + 验收阈值；Agent 负责执行、重试与汇总报告。</div></div>
  </div>

  <div class="sec">
    <div class="sec-h"><div class="sec-n">07</div><div><div class="sec-t">前端融合与移动端优化</div></div></div>
    <ul class="bullets">
      <li><strong>模式条</strong>：360° 街景 / 3DGS 漫游 / 实时录像 / 双图对照，共享一个位置与朝向状态。</li>
      <li><strong>右上地球仪 + 右下 3D 建筑</strong>：MapLibre globe + osm2threejs 或 Mapbox，随主视图同步高亮。</li>
      <li><strong>首屏 &lt; 5 MB</strong>：全景 KTX2/WebP 分级，3DGS 分块 + LOD 按需拉取，预取当前 + 2 邻居，离开即释放显存。</li>
      <li><strong>录像关联</strong>：HLS 分片 + GPX 时间戳插值最近 place_id，播放时地图点位同步移动。</li>
      <li><strong>交互</strong>：陀螺仪按需授权（iOS 需用户手势），保留拖拽兜底。</li>
      <li><strong>发布</strong>：Cloudflare Pages / GitHub Pages / Netlify + R2 / OSS / COS 对象存储（开 CORS 与 Range）。</li>
    </ul>
  </div>

  <div class="sec">
    <div class="sec-h"><div class="sec-n">08</div><div><div class="sec-t">设备、算力与成本</div></div></div>
    {tbl(["项目", "入门档", "进阶档", "说明"], COST_ROWS, ["18%", "28%", "28%", "26%"])}
    <div class="card bad"><div class="card-t b-rose">合规提醒</div><div class="p">无人机实名登记、空域与禁飞区查询、城市测绘与地理信息公开发布限制，动手前先确认；个人非商业体验与对外提供地图服务的要求不同。</div></div>
  </div>

  <div class="sec">
    <div class="sec-h"><div class="sec-n">09</div><div><div class="sec-t">7 天 MVP 与上线门槛</div><div class="sec-d">1 城 · 200 m 街道 · 10 节点 · 1 街区 3DGS · 1 段录像</div></div></div>
    <div class="svgbox">{svg_timeline()}</div>
    {tbl(["天", "任务", "验收物"], MVP_ROWS, ["8%", "52%", "40%"])}
    <div class="card ok"><div class="p"><strong>量化门槛：</strong>GCP 残差 RMSE ≤ 0.5 m（RTK ≤ 0.1 m）· 节点跳转无黑屏 · 3DGS 首屏分块 ≤ 5 s · 地球仪与街景点位一致。</div></div>
  </div>

  <div class="sec">
    <div class="sec-h"><div class="sec-n">10</div><div><div class="sec-t">八个最容易踩的坑</div></div></div>
    {pit}
  </div>

  <div class="sec">
    <div class="sec-h"><div class="sec-n">11</div><div><div class="sec-t">项目与工具链接清单</div><div class="sec-d">38 个链接已核实；MD / PDF 中均为可点击超链接</div></div></div>
    {link_groups()}
    <div class="card warn"><div class="p">备注：原对话提到的 <code>vr-streetview</code> 未核实到对应公开仓库地址，故不虚构链接；本文所列 Three.js 全景深度示例 + pano2depth + vr360 + Depth Anything V2 + COLMAP 组合可实现等价链路。</div></div>
  </div>

  <div class="foot">配套交付：01_操作流程长图.png · 02_详细方案长图.png · 世界漫游3D地图_完整方案.md · 世界漫游3D地图_完整方案.pdf</div>
</div></body></html>"""

# ---------------------------------------------------------------------------
# PDF 版 HTML（A4 打印，全部链接可点击）
# ---------------------------------------------------------------------------
PDF_CSS = r"""
@page { size: A4; margin: 16mm 14mm 18mm 14mm; }
* { box-sizing:border-box; margin:0; padding:0; }
body { font-family:"Microsoft YaHei","Segoe UI",sans-serif; color:#1e293b; font-size:10.5pt; line-height:1.65; background:#fff; }
a { color:#0369a1; text-decoration:none; }
h1 { font-size:25pt; line-height:1.3; color:#0f172a; margin-bottom:10px; }
h2 { font-size:15pt; color:#0f172a; margin:22px 0 10px; padding-left:12px; border-left:5px solid #0284c7; page-break-after:avoid; }
h3 { font-size:11.5pt; color:#0369a1; margin:14px 0 6px; page-break-after:avoid; }
p { margin:6px 0; }
.cover { page-break-after:always; padding-top:34mm; }
.cover .kick { color:#0284c7; font-size:11pt; font-weight:700; letter-spacing:2px; margin-bottom:18px; }
.cover h1 { font-size:30pt; }
.cover .sub { font-size:13pt; color:#475569; margin-top:18px; }
.verdict { margin-top:36px; padding:18px 20px; background:#e0f2fe; border-left:5px solid #0284c7; border-radius:8px; font-size:12pt; }
.finding { margin-top:18px; padding:16px 20px; background:#dcfce7; border-left:5px solid #16a34a; border-radius:8px; font-size:11pt; }
.meta { margin-top:28px; color:#64748b; font-size:10pt; }
.card { border:1px solid #cbd5e1; border-radius:8px; padding:12px 14px; margin:10px 0; background:#f8fafc; page-break-inside:avoid; }
.card.hl { background:#eff6ff; border-color:#93c5fd; }
.card.warn { background:#fffbeb; border-color:#fcd34d; }
.card.ok { background:#f0fdf4; border-color:#86efac; }
.card.bad { background:#fef2f2; border-color:#fca5a5; }
.card-t { font-weight:800; font-size:11.5pt; margin-bottom:6px; color:#0f172a; }
table { width:100%; table-layout:fixed; border-collapse:collapse; font-size:9pt; margin:10px 0; page-break-inside:avoid; }
th { background:#e2e8f0; color:#0f172a; text-align:left; padding:7px 8px; border:1px solid #cbd5e1; }
td { padding:7px 8px; border:1px solid #cbd5e1; vertical-align:top; }
figure { margin:12px 0; page-break-inside:avoid; }
figure svg { width:100%; height:auto; border:1px solid #cbd5e1; border-radius:8px; }
figcaption { font-size:8.5pt; color:#64748b; text-align:center; margin-top:4px; }
pre { background:#0f172a; color:#e2e8f0; padding:12px 14px; border-radius:8px; font-family:Consolas,"Microsoft YaHei",monospace;
  font-size:8.5pt; line-height:1.55; white-space:pre-wrap; word-break:break-all; page-break-inside:avoid; margin:9px 0; }
ul { padding-left:20px; margin:6px 0; }
li { margin:4px 0; }
.yes { color:#15803d; font-weight:700; } .mid { color:#b45309; font-weight:700; } .no { color:#be123c; font-weight:700; }
.links a { display:inline; }
.linkitem { margin:4px 0; font-size:9pt; }
.linkitem span { color:#64748b; }
.pagebreak { page-break-before:always; }
"""

def pdf_link(name, url):
    return f'<a href="{html.escape(url, quote=True)}">{html.escape(name)}</a>'

def html_pdf():
    def feats(rows):
        if rows is FEAS_ROWS:
            return tbl(["模块", "可行性", "依据", "推荐路线"], rows, ["22%", "15%", "35%", "28%"])
        if rows is ALIGN_ROWS:
            return tbl(["方案", "水平精度量级", "做法", "适用场景"], rows, ["28%", "16%", "36%", "20%"])
        if rows is MVP_ROWS:
            return tbl(["天", "任务", "验收物"], rows, ["8%", "52%", "40%"])
        return tbl(["项目", "入门档", "进阶档", "说明"], rows, ["18%", "28%", "28%", "26%"])
    pit = "".join(f"<li><strong>{html.escape(t)}</strong>：{html.escape(d)}</li>" for t, d in PITFALLS)
    links_html = ""
    cats = ["参考站点", "地图与地球仪", "城市 3D 底图", "街景与深度", "无人机与 3DGS", "采集与平台参照", "商业效果参照"]
    for c in cats:
        links_html += f"<h3>{c}</h3>"
        for cat, name, url, desc in LINKS:
            if cat == c:
                links_html += f'<div class="linkitem">• {pdf_link(name, url)} <span>— {html.escape(desc)}（{html.escape(url)}）</span></div>'
    return f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><style>{PDF_CSS}</style></head><body>
<div class="cover">
  <div class="kick">FEASIBILITY &amp; IMPLEMENTATION BLUEPRINT</div>
  <h1>地球仪 + 3D 城市 + 街景 + 3DGS<br>交互式地图：可行性与制作步骤</h1>
  <div class="sub">参考 worldwalk-4dp · 完整技术方案（含可点击链接与图示）</div>
  <div class="verdict"><strong>一句话结论：</strong>可行，但不是「把视频丢给 Agent 一键出片」，而是「开源底座 + 三条采集管线 + 统一地理锚点 + Agent 编排 + 人工质检」。</div>
  <div class="finding"><strong>关键发现：</strong>{pdf_link("worldwalk-4dp", "https://worldwalk-4dp.pages.dev/")} 的源码已开源于 {pdf_link("afifi-yusuf/worldwalk", "https://github.com/afifi-yusuf/worldwalk")}；右侧两个小图实际是 Mapbox 地球仪与 3D 建筑图层，并非自研城市建模。最快起点是先复刻它，再替换自己的街景与 3DGS 数据。</div>
  <div class="meta">生成日期：2026-12-24 ｜ 全部外链已核实可访问，点击即可打开 ｜ 配套两张手机长图与 Markdown 源文件</div>
</div>

<h2>1. 可行性分级</h2>
{feats(FEAS_ROWS)}
<div class="card warn"><div class="card-t">关于「GPT6.3A 或类似 Agent 自动建模」</div><p>目前不存在能从街景视频直接生成「地理对齐、高画质 3DGS」的通用模型。3DGS 训练、GCP 配准、深度尺度校正属于专项算法。Agent 的合理定位是<strong>管线编排器</strong>：写脚本、调 CLI、校验 schema、生成元数据与质检报告；<strong>质量门控</strong>（残差、视差、接缝）仍需人工或专门验证脚本。</p></div>

<h2>2. 参考站拆解：worldwalk 右侧两小图是什么</h2>
<figure>{svg_worldwalk()}<figcaption>图 1｜worldwalk-4dp 界面结构：主视图为全景接缝融合，右侧为 Mapbox 地球仪与 3D 建筑图层</figcaption></figure>
<ul>
<li><strong>主视图</strong>：约 3,900 张 {pdf_link("Mapillary", "https://www.mapillary.com/")} 360° 全景校正为 4096×2048；用像素差 + CLIP + DINOv2 搜索跨城视觉相似接缝，着色器做多频段混合。</li>
<li><strong>右上小图</strong>：Mapbox globe 投影标出当前全景位置。</li>
<li><strong>右下小图</strong>：Mapbox 局部 3D 建筑图层与朝向，<strong>不需要自己飞无人机重建整座城市</strong>。</li>
<li><strong>路线图</strong>：1,836 张全景 / 54 城，浏览器按接缝质量 × 绕路 × 等待规划链。</li>
<li><strong>本地复刻</strong>：<code>git clone https://github.com/afifi-yusuf/worldwalk.git && npm install && node scripts/share-data.mjs pull && npm run dev</code>；数据约 4.4 GB，清单见 {pdf_link("R2 files.txt", "https://pub-e5f32eeee60c4e7991820d414589e272.r2.dev/web/files.txt")}。</li>
</ul>
<p>自托管替代：{pdf_link("MapLibre GL JS", "https://github.com/maplibre/maplibre-gl-js")} 开 globe 投影（{pdf_link("setProjection API", "https://maplibre.org/maplibre-gl-js/docs/API/classes/Map/#setprojection")}），建筑体块由 {pdf_link("osm2threejs", "https://github.com/YusufEminoglu/osm2threejs")} 或 {pdf_link("OSM2World", "https://osm2world.org/")} 从 OSM 生成；地图内嵌全景过渡可参考 {pdf_link("maplibre-gl-photosphere Demo", "https://clement-igonet.github.io/maplibre-gl-photosphere/docs/street-view.html")}。</p>

<h2>3. 统一架构与数据契约</h2>
<figure>{svg_arch()}<figcaption>图 2｜三条采集管线以 WGS84 / ENU 为唯一真值锚，汇入统一前端相机状态机</figcaption></figure>
<pre>{{
  "place_id": "city-001-node-017",
  "city": "Hangzhou", "lat": 30.2741, "lon": 120.1551,
  "alt_m": 18.42, "heading_deg": 132.5, "pitch_deg": 0,
  "timestamp": "2026-12-24T09:12:33+08:00",
  "accuracy_m": 0.08, "pose_source": "RTK / GCP / consumer-GPS",
  "assets": {{
    "pano_360": "pano/017.jpg", "depth_16bit": "depth/017.png",
    "splat_chunk": "splat/chunk_003.splat",
    "splat_transform": "splat/chunk_003_transform.json",
    "live_video": "video/seq_02.m3u8"
  }},
  "neighbors": ["city-001-node-016", "city-001-node-018"]
}}</pre>
<p><strong>坐标与朝向</strong>：WGS84 为真值，局部计算转 ENU（米）；heading 以真北 0° 顺时针为正；须显式做 GIS(Z-up, +Y北) → Three.js(Y-up, -Z北) 转换。<code>pose_source</code> 与 <code>accuracy_m</code> 决定前端是否允许高精叠加。</p>

<h2>4. 制作步骤</h2>
<h3>Phase 0｜复刻参考站，跑通最小交互（1–2 天）</h3>
<p>按上文命令本地运行 worldwalk，确认视觉目标与联动方式；不依赖 Mapbox Token 的方案是 MapLibre globe + {pdf_link("osm2threejs", "https://github.com/YusufEminoglu/osm2threejs")} 生成建筑 glTF/GLB，或直接用 {pdf_link("maplibre-gl-photosphere", "https://github.com/clement-igonet/maplibre-gl-photosphere")} 做地图内嵌全景。<strong>验收</strong>：地球仪、3D 建筑、街景视角同步联动。</p>
<h3>Phase 1｜定采集规范与数据契约（0.5–1 天）</h3>
<p>锁定目标 200 m 街道、采样间距 8–15 m、全景 4096×2048、无人机航线范围、GCP 方案与 <code>place.json</code> schema。<strong>验收</strong>：用占位图 + 真实经纬度跑通前端加载。</p>
<h3>Phase 2｜360° 街景节点 + 深度视差（2–5 天）</h3>
<ul>
<li>全景相机/双鱼眼按 8–15 m 采点，同步记录 GPX/RTK 轨迹与航向；另录一段连续 360° 视频作为实时录像。</li>
<li>拼接为等距柱状全景并做地平线校正；{pdf_link("COLMAP", "https://github.com/colmap/colmap")}（或 {pdf_link("OpenSfM", "https://github.com/Mapillary/OpenSfM")}）求相机位姿与稀疏点云。</li>
<li>{pdf_link("Depth Anything V2", "https://github.com/DepthAnything/Depth-Anything-V2")} / {pdf_link("MiDaS", "https://github.com/isl-org/MiDaS")} 生成相对深度，再用稀疏点云做 RANSAC 线性拟合（s + b）校正到米制——这一步决定视差是否物理合理。</li>
<li>导出 16-bit 深度 PNG + 全景 JPG + <code>graph.json</code>；参考 {pdf_link("Three.js 全景深度示例", "https://github.com/mrdoob/three.js/blob/master/examples/webxr_vr_panorama_depth.html")} 用位移网格实现近大远小视差。Windows 侧可用 {pdf_link("pano2depth", "https://github.com/HugoStrasser/pano2depth")} 快速验证，节点跳转可用 {pdf_link("nicepkg/vr360", "https://github.com/nicepkg/vr360")}。</li>
</ul>
<h3>Phase 3｜无人机斜向 3DGS 测绘 + GPS 对齐（3–7 天）</h3>
<p><strong>航线</strong>：俯仰 45°–60° 斜向拍立面（纯正射只有屋顶），航向/旁向重叠率 ≥80%，街道两侧各一条航线 + 转角环绕；快门足够快、尽量同一时段飞行。</p>
<figure>{svg_align()}<figcaption>图 3｜3DGS 地理对齐决策树：RTK/PPK、GCP 相似变换与消费级 GPS 的精度分层</figcaption></figure>
{feats(ALIGN_ROWS)}
<p>已有 UAV 视频 3DGS 地理精度评估显示：仅用 GNSS 元数据时水平 CE90 ≈ 5.26 m（主要来自帧与 GNSS 时间不同步）、垂直 LE90 ≈ 0.56 m；RTK 地理参考 3DGS 案例的原点恢复拟合 RMSE 可达 6.4 cm。<strong>要贴地图必须做 RTK 或 GCP。</strong></p>
<pre># 1) 位姿与稀疏点云（或 OpenDroneMap 批处理）
colmap feature_extractor / exhaustive_matcher / mapper
# 2) 3DGS 训练（CUDA GPU，建议 ≥12 GB 显存）
python train.py -s &lt;colmap_output&gt; -m &lt;gs_output&gt;
# 3) GCP 求 7 参数相似变换：p_enu = s * R * p_local + t
# 4) 按 100~200 m 网格切片 + LOD → .splat + transform.json</pre>
<p>工具：{pdf_link("OpenDroneMap", "https://github.com/OpenDroneMap/ODM")}、{pdf_link("3DGS 原始论文", "https://arxiv.org/abs/2308.04079")} 与 {pdf_link("官方代码", "https://github.com/graphdeco-inria/gaussian-splatting")}、更省显存的 {pdf_link("gsplat", "https://github.com/nerfstudio-project/gsplat")}；浏览器端用 {pdf_link("GaussianSplats3D", "https://github.com/mkkellogg/GaussianSplats3D")}、{pdf_link("SuperSplat", "https://github.com/playcanvas/supersplat")} 或 {pdf_link("antimatter15/splat", "https://github.com/antimatter15/splat")}。{pdf_link("如视 Argus", "https://argus-paper.realsee.ai/")}（ECCV 2026）可从全景直接预测位姿与度量深度，是 3DGS 几何约束的新方向。</p>
<h3>Phase 4｜Agent 编排 + 人工质量门控</h3>
{tbl(["交给 Agent / 脚本", "必须由人把关"], AGENT_ROWS, ["50%", "50%"])}
<p>给 Agent 的输入应是可重复执行的 <code>pipeline.yaml</code> + CLI 命令 + 验收阈值，而不是一句「自动建模」。</p>
<h3>Phase 5｜前端融合、移动端优化与发布（3–7 天）</h3>
<ul>
<li>底部模式条切换 <strong>360° 街景 / 3DGS 漫游 / 实时录像 / 双图对照</strong>，共享一个位置与朝向状态；右上地球仪、右下 OSM 3D 建筑同步联动。</li>
<li>首屏 &lt; 5 MB：全景 KTX2/WebP 分级，3DGS 分块 + LOD 按需拉取，预取当前 + 2 邻居，离开即释放显存。</li>
<li>录像用 HLS 分片 + GPX 时间戳插值最近 <code>place_id</code>，播放时地图标记同步移动；VideoTexture 贴球或画中画。</li>
<li>陀螺仪按需授权（iOS 需用户手势）并保留拖拽兜底；静态站点部署 Cloudflare Pages / GitHub Pages / Netlify，媒体放 R2 / OSS / COS（开 CORS 与 Range）。</li>
</ul>

<h2>5. 设备、算力与合规</h2>
{feats(COST_ROWS)}
<div class="card bad"><div class="card-t">合规提醒</div><p>无人机实名登记、空域与禁飞区查询、城市测绘与地理信息公开发布限制需提前确认；个人非商业体验与对外提供地图服务的要求不同。</p></div>

<h2>6. 7 天 MVP 与上线门槛</h2>
<figure>{svg_timeline()}<figcaption>图 4｜7 天最小闭环：1 城 · 200 m 街道 · 10 节点 · 1 街区 3DGS · 1 段全景录像</figcaption></figure>
{feats(MVP_ROWS)}
<div class="card ok"><div class="card-t">量化验收门槛</div><p>GCP 残差 RMSE ≤ 0.5 m（RTK 场景 ≤ 0.1 m）· 节点跳转无黑屏 · 3DGS 首屏分块加载 ≤ 5 s · 地球仪与街景点位一致。</p></div>

<h2>7. 八个最容易踩的坑</h2>
<ol>{pit}</ol>

<h2 class="pagebreak">8. 完整链接清单（全部可点击）</h2>
<p>以下 38 个链接均已逐一核实可访问；在 PDF 阅读器中直接点击名称即可打开。</p>
<div class="links">{links_html}</div>
<div class="card warn" style="margin-top:18px;"><p><strong>备注：</strong>原对话提到的 <code>vr-streetview</code> 仓库未核实到对应的公开地址，因此本文不虚构其链接；文中给出的 Three.js 全景深度示例、pano2depth、vr360、Depth Anything V2 与 COLMAP 组合可实现等价的「全景 + 位姿 + 深度 + 节点图」链路。</p></div>
</body></html>"""

# ---------------------------------------------------------------------------
# 渲染
# ---------------------------------------------------------------------------
def capture_long(page, dst, total_h, chunk=3000):
    """分片滚动截图再拼接，规避 Chrome 全页截图 16384px 高度上限导致的重复渲染。"""
    import io
    from PIL import Image
    page.set_viewport_size({"width": 1080, "height": chunk})
    out = Image.new("RGB", (1080, total_h))
    for y in range(0, total_h, chunk):
        want = min(chunk, total_h - y)
        page.evaluate(f"window.scrollTo(0, {y})")
        page.wait_for_timeout(60)
        actual = page.evaluate("window.scrollY")
        top = y - actual
        im = Image.open(io.BytesIO(page.screenshot())).convert("RGB")
        im = im.crop((0, top, 1080, top + want))
        out.paste(im, (0, y))
    out.save(dst, optimize=True)


def run():
    flow_html = os.path.join(TMP, "flow.html")
    detail_html = os.path.join(TMP, "detail.html")
    pdf_html = os.path.join(TMP, "print.html")
    for path, content in [(flow_html, html_long_flow()), (detail_html, html_long_detail()), (pdf_html, html_pdf())]:
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)

    p1 = os.path.join(OUT, "01_操作流程长图.png")
    p2 = os.path.join(OUT, "02_详细方案长图.png")
    pdf = os.path.join(OUT, "世界漫游3D地图_完整方案.pdf")

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox", "--disable-dev-shm-usage"])
        for src, dst in [(flow_html, p1), (detail_html, p2)]:
            page = browser.new_page(viewport={"width": 1080, "height": 2000}, device_scale_factor=1)
            page.goto("file:///" + src.replace("\\", "/"), wait_until="load")
            page.wait_for_timeout(400)
            h = page.evaluate("document.documentElement.scrollHeight")
            capture_long(page, dst, h)
            print("PNG", dst, "height", h, "size", os.path.getsize(dst))
            page.close()

        page = browser.new_page()
        page.goto("file:///" + pdf_html.replace("\\", "/"), wait_until="load")
        page.emulate_media(media="print")
        page.pdf(path=pdf, format="A4", print_background=True,
                 display_header_footer=True,
                 header_template='<div style="font-size:8px;color:#64748b;width:100%;padding:0 14mm;text-align:right;">世界漫游 3D 地图 · 可行性与制作步骤</div>',
                 footer_template='<div style="font-size:8px;color:#64748b;width:100%;padding:0 14mm;text-align:center;">第 <span class="pageNumber"></span> 页 / 共 <span class="totalPages"></span> 页</div>',
                 margin={"top": "18mm", "bottom": "18mm", "left": "12mm", "right": "12mm"})
        print("PDF", pdf, "size", os.path.getsize(pdf))
        browser.close()

if __name__ == "__main__":
    run()
