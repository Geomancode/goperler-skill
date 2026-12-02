# MARD Photo-to-Bead Pattern Skill

一个面向 Codex 的照片转拼豆 Skill：先进行主体提取与像素级艺术设计，再生成可直接施工的 **52×52** 或 **78×78** MARD 拼豆图纸。

它不是把整张照片均匀马赛克化。人物会优先保护身份、姿态、发型、服装和关键配件，并将五官重新设计为在有限网格上依然清晰、美观的动漫 Q 版像素结构。

> MARD 是第三方品牌与色号体系。本项目与 MARD 无隶属或背书关系。本仓库不包含或自动下载色卡数据。请自行提供有权使用的 MARD 221 CSV；屏幕颜色与实物可能有差异。

## 主要能力

- 52×52：默认不超过 20 色；明确要求时最多 30 色。
- 78×78：明确要求时最多 40 色。
- 使用用户自行导入的 MARD 221 色标准屏幕参考色表进行 CIEDE2000 色差匹配。
- 支持透明主体、外部蒙版、自动去除伪棋盘格背景。
- 人物采用信息分级：脸部与身份锚点优先，姿态和配件其次，低价值背景与纹理最后。
- 白色衣物与白色主体区域会被保留为真实白豆，不会与透明背景混淆。
- 输出逐格色号施工图、CSV、色数统计、购豆预留量、预览图和机器可读 JSON。
- 每个尺寸分开输出四种独立成品图和四种对应场景效果图：常规有孔、无孔平烫、毛巾纹、澡巾/细网纹；不会再把成品展示与手持场景混为一类。
- 为让实物最终方向与输入照片一致，施工图在生成时已经是输入照片的整图水平镜像；熨烫翻面后的成品图再镜像一次，回到输入照片方向。
- 四种成品及其四种场景主体由同一份逐格 MARD 色号确定性渲染；图像生成只可提供空手掌/工作台背景。因此头发白色高光、眼睛高光和每一颗豆的颜色在八图中完全一致。
- 单格只对应一颗豆，单颗豆本体只允许一种 MARD 颜色；豆孔和同色塑料高光可以存在，但禁止半颗双色、扇区混色或把五官画在豆面上。
- 圆豆网格工程渲染另存为 `bead-layout-preview.png`，不会再冒充成品效果图；施工仍以确定性图纸为准。

## 人像设计规则

- 默认使用 `portrait-cartoon`：先获得经过审美设计的透明 Q 版母图，再确定性映射到拼豆网格。
- 头部适度放大，半身人物的头/发区域通常占已用网格约 45%–58%，但必须保留肩、躯干、手势、服装和关键物件。
- 五官不是从照片机械缩小，而是在网格上重新组织为清晰的眼、眉、鼻、嘴结构。
- 52×52 每只可见眼睛只放置 **1 颗瞳孔内高光豆**；正脸双眼必须同向、同行，避免斗鸡眼和白色竖条。
- 78×78 每只可见眼睛使用瞳孔内部的紧凑 2×2 白色高光组。
- 真侧脸可使用 `--portrait-view profile-left|profile-right`：只保护和验证照片中实际可见的一只眼睛，不从头发或阴影中伪造第二只正脸眼睛。
- 纯背面使用 `--portrait-view back`：不检测或生成五官，改为保护头顶/后脑发型、肩线、背部服装、发流、动作与配件；必要时用 `--head-box` 指定头发锚点。
- 不允许随机肤色噪点、连续渐变、厚重黑框、错位眼睛或缺失的白色衣物区域。

完整运行规范见 [SKILL.md](SKILL.md)，设计原则见 [docs/DESIGN_RULES.md](docs/DESIGN_RULES.md)。

## 仓库结构

```text
.
├── SKILL.md                         Codex Skill 主指令
├── agents/openai.yaml              UI 名称与默认提示
├── scripts/
│   ├── make_bead_pattern.py        确定性图纸生成器
│   ├── make_finish_contact_sheet.py 可选的四种烫法汇总图
│   ├── render_exact_effects.py     逐格锁色的四种成品渲染与审计
│   ├── make_size_comparison.py     可选的双尺寸效果对比图
│   └── remove_fake_checkerboard.py 伪棋盘格转真透明
├── references/
│   ├── palette-provenance.md
│   └── craft-photo-rendering.md
├── docs/                            GitHub 使用文档
├── service/                         可选自托管服务（REST + MCP）
├── Dockerfile                       托管服务容器入口
├── examples/                        命令示例
├── tests/test_smoke.py              核心生成器端到端测试
├── tests/test_service.py            服务与下载包测试
└── tests/test_api.py                REST/MCP 协议测试
```

## 安装

需要 Python 3.10+。

```powershell
git clone https://github.com/Geomancode/mard-photo-to-bead-pattern-skill.git
cd mard-photo-to-bead-pattern-skill
python -m pip install -r requirements.txt
```

作为个人 Codex Skill 安装时，将整个仓库放到：

```text
%USERPROFILE%\.codex\skills\make-52x52-bead-pattern
```

详细步骤见 [docs/INSTALLATION.md](docs/INSTALLATION.md)。

## 导入自己的色卡 / Bring your own palette

必须先准备包含 **221 个唯一色号**的 UTF-8 CSV：必填列 `code,hex`，可选列 `name`。色号范围为 A1–A26、B1–B32、C1–C29、D1–D26、E1–E24、F1–F25、G1–G21、H1–H23、M1–M15。

将以下命令中的 `USER_MARD_221.csv` 替换为你有权使用的本地 CSV 路径。不要把它上传到本仓库。详见[中文/英文导入说明](docs/PALETTE_IMPORT.md)。代码、核心提示及 Skill 开源；第三方色卡、个人照片和部署密钥不随项目发布。

## 快速使用

```powershell
python scripts/make_bead_pattern.py --palette USER_MARD_221.csv input.png output-pattern `
  --grid-size 52 `
  --subject-mode cutout `
  --design-mode semantic `
  --max-colors 20 `
  --require-white-beads
```

经过 Q 版设计的透明人物母图：

```powershell
python scripts/make_bead_pattern.py --palette USER_MARD_221.csv q-master.png output-52 `
  --grid-size 52 `
  --subject-mode cutout `
  --design-mode portrait-cartoon `
  --portrait-view front `
  --face-box X,Y,W,H `
  --focus-box X,Y,W,H `
  --focus-weight 8 `
  --max-colors 30 `
  --exact-colors `
  --require-white-beads
```

更多示例见 [examples/README.md](examples/README.md) 与 [docs/USAGE.md](docs/USAGE.md)。

## 可选自托管服务

仓库包含带鉴权的 REST + MCP 服务。代码、提示与质量检查均可审阅和自托管；使用者自行配置 `BEAD_PALETTE_PATH`、API 密钥和存储。AI 调用计入使用者配置的提供商账户；安装 Skill 本身不会调用或扣费于作者账户。部署限制及说明见 [docs/SERVICE.md](docs/SERVICE.md)。

## 输出

每次成功转换会生成：

- `grid.png`：带坐标和 MARD 图例的施工图。
- `grid.csv`：每一格的 MARD 色号。
- `color-counts.csv`：所需颗数、预留量和建议购买量。
- `pattern.png`：精确 52×52 或 78×78 RGBA 施工图，已相对输入照片镜像。
- `presentation-pattern.png`：施工图的精确水平镜像；方向与输入照片一致，是四种成品主体的唯一依据。
- `presentation-preview.png`：放大的成品方向参考。
- `preview-on-grid.png`：区分白豆与空格的棋盘预览。
- `distance-preview.png`：正常观看距离的识别测试。
- `bead-layout-preview.png`：由精确施工网格渲染的圆豆工程预览。
- `product-standard-hole.png`、`product-full-fuse.png`、`product-towel.png`、`product-textured-mesh.png`：中性背景上的四种独立成品图。
- `scene-standard-hole.png`、`scene-full-fuse.png`、`scene-towel.png`、`scene-textured-mesh.png`：对应的四种手持/工作台场景效果图。
- `product-preview.png`、`scene-preview.png`：仅在用户明确要求汇总图时额外生成；不能替代八张独立图片。
- `effect-color-audit.json`：验证四种成品与四种场景共享同一逐格配色、保留全部白色高光，并回到输入照片方向。
- `summary.json`：验证结果、色数、豆数、五官锚点和色卡来源。
- `product-size-comparison.png`、`scene-size-comparison.png`：仅在用户明确要求尺寸对比时额外生成。

完整字段说明见 [docs/OUTPUTS.md](docs/OUTPUTS.md)。

## 验证

```powershell
python -m py_compile scripts/make_bead_pattern.py scripts/render_exact_effects.py scripts/make_finish_contact_sheet.py scripts/make_size_comparison.py scripts/remove_fake_checkerboard.py
python -m pip install -r requirements-service.txt
python tests/test_palette_import.py
python tests/test_smoke.py
python tests/test_service.py
python tests/test_api.py
```

只有 `summary.json` 中 `ok: true` 且人工检查正常距离预览仍然美观时，图纸才算通过。

## 隐私

- 仓库不包含用户照片、生成的人像母图或个人施工成品。
- 不应把过去用户的照片当作后续用户的风格参考。
- 推荐在本地处理照片，并仅提交代码、规则和非个人数据。

## 许可证

原创代码与文档采用 MIT License。MARD 名称、色号体系以及第三方色表数据不因本许可证而获得额外授权，详见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) 与 [docs/PALETTE_AND_LICENSES.md](docs/PALETTE_AND_LICENSES.md)。

## English summary

This Codex skill art-directs a photograph into a readable Q-style pixel character and exports a validated 52×52 or 78×78 fuse-bead construction pattern using a MARD 221 screen-reference palette. It prioritizes identity, pose, facial clarity, white-bead preservation, exact cell counts, and buildable outputs instead of applying uniform photo mosaic reduction.


The original code, core prompts, and Skill are MIT-licensed. **No MARD RGB/HEX dataset is bundled or downloaded.** Supply your own authorized 221-entry CSV via `--palette`; the hosted service reads `BEAD_PALETTE_PATH`. See [palette import](docs/PALETTE_IMPORT.md). Deterministic generation runs locally; optional AI art direction uses your configured provider account and its charges. Photos, credentials, and deployment settings stay private.
