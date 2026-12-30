# DrawBuddy 维护指南

[安装和使用](README.md) · [入口脚本](scripts/drawbuddy.mjs) · [通用绘图规范](references/drawing.md)

## 入口与版本更新

[全局安装的 CLI](README.md) 由用户运行 `npm install -g drawbuddy@latest` 更新。以下缓存和更新周期只适用于 Skill 随包的启动脚本。

WorkBuddy 市场和本地入口均显示为「智能绘图」，英文名为 Smart Diagramming。GitHub 安装包与市场提审包共用同一个 ZIP。三个快捷示例分别展示彩铅风、白板手绘和极简手绘，自选画风的 CDN 示例在概述正文里。

已发布的 1.2.4 安装包保留原有的 11 种画风说明。云端现提供 13 种画风，新增[单色点睛风](https://skills.peter-pan.website/excalidraw/gallery/index.html#spot)和[淡彩马克笔风](https://skills.peter-pan.website/excalidraw/gallery/index.html#marker)。已安装用户联网即可获取。

WorkBuddy 只需安装一个技能。每次任务通过随包的 Node.js 启动脚本读取[通用绘图规范](references/drawing.md)，再按需获取图种、布局、画风和素材。首次使用需要联网。

手动导入的用户从旧版升级时，请导入完整 ZIP 替换原有的 `drawbuddy` 入口。1.2.1 及更早版本仍要求明确指定云端交付。此后日常更新 CLI、绘图规范或画风无需重装入口。

- 首次启动解析 npm 的 `drawbuddy@latest`，安装并检查 CLI 能否启动。后续 24 小时直接运行本地副本。到期后的首次调用检查一次，有新版才安装。没有定时后台任务。
- 检查或安装失败时继续使用已有副本，24 小时后再检查。显式离线模式跳过更新检查，不推迟下次联网检查。未安装过且无可用 npm 缓存时，需要先联网安装。
- CLI 默认缓存目录为 `~/.cache/drawbuddy/cli`，设置 `DRAWBUDDY_CACHE` 可切换缓存根目录。CLI 0.2.6 对远端规范、目录和资源清单另缓存 24 小时。更新通用规范后可运行 `drawbuddy skills show drawing --refresh` 立即复核。
- 在仓库根目录运行 `node scripts/drawbuddy.mjs skills show drawing` 可验证入口。使用 `node scripts/drawbuddy.mjs --offline skills show drawing` 检查离线缓存。

## 构建、测试与部署

在仓库根目录运行以下命令。将 `DRAWBUDDY_TEST_CLI` 设为配套 CLI 的 `draw.mjs` 绝对路径。示例假设两个仓库位于同一父目录。

```sh
python3 -B tools/package.py 新输出目录
DRAWBUDDY_TEST_CLI="$PWD/../draw-cli-compat/draw.mjs" node --test tools/test-*.mjs
```

打包器构建单入口 ZIP 和独立资源包，校验技能标识、中英文展示名，以及每种语言最多 3 条快捷示例的限制。调试时可将 `DRAWBUDDY_SKILLS_URL` 指向含 `index.json` 的 `excalidraw/` 测试目录。上线时保留兼容路径，先发布资源文件，再更新 `manifest.json` 和 `index.json`，最后更新 `drawing` 通用规范。

## 绘图与画风

- 模型根据通用规范自主选择图种、画法、布局、分页和是否查公共库。画风统一登记在 references/catalog.json，signature 描述画面特征，visualCheck 指导目检。用户指定画风优先，局部修改保留原画风。物件、设备、存储、系统架构与数据路径优先彩铅，时序、概念辨析和逐步推理优先白板手绘。混合题材按学习目标选择，适配度相近优先彩铅。其他特色画风可按需选用。密集图先精简装饰并调整布局，简洁框图最后兜底。所有画风共用 presentation 进行页面组织，版式另选。
- 可选参数保存在 cloud/风格名/references/style.json。支持字体、线宽、粗糙度、填充方式、背景、透明节点、箭头参数。区间约束保留范围内原值，颜色语义由模型决定。修改这些数据不需要修改 CLI。增加参数种类或资源格式时需要相应的 CLI 支持。
- 单图、图卡、组件预览各自独立。components.json 和 source.excalidraw 成对维护，更新原生文件后重新核对组 ID。彩铅样例来自 pratheeshpm 的 Basic system design。社区资源出处和许可见[第三方声明](THIRD_PARTY_NOTICES.txt)。
- 打包器生成每份规范的 SKILL.md、references/layout.md，以及风格专属的 manifest.json 和校验值。资源和入口分开部署。风格画廊由 CLI 根据目录实时生成，作品库见 `assets/gallery.html`。更新 assets/examples/works.json 后用 `python3 tools/gallery.py 输出文件.html` 同时生成仓库页和独立离线页。作品归类只用于浏览，创作时按需求选择画风。
- 彩铅图卡与极简手绘图卡都由画风和通用图卡组织组合而成。单页、系列和具体版式由需求决定。图像需交给宿主看图工具，下载和缓存不能证明模型理解了图片。

### 首稿检查

- 先按需求记录每条边的方向和线型，首次渲染前读回最终文件，核对两端绑定、反向引用和 strokeStyle。风格应用只调整视觉参数，不会推断业务线型或补建绑定。
- 复合图标按实例编组，专属说明与图标同属节点组。边标签通过 containerId 与箭头 boundElements 双向关联。原生标签会跟随连线，独立旁注则单独定位。
- 本机渲染器的彩铅排线间距由线宽决定。带排线的主面推荐用 1.5，避免非整数间距导致空白，详见 references/style-pencil.md。
- 每种画风的文字规范包含造型指导和视觉验收。原图只供结构参考时按目标风格重设外观。自绘、组件复用和混合绘制均可，不以导入数量评定风格。

### 在线画廊

[13 种画风一览](https://skills.peter-pan.website/excalidraw/gallery/index.html) · [彩铅风](https://skills.peter-pan.website/excalidraw/gallery/index.html#pencil) · [白板手绘](https://skills.peter-pan.website/excalidraw/gallery/index.html#outline) · [极简手绘](https://skills.peter-pan.website/excalidraw/gallery/index.html#minimal-sketch)

运行 `python3 tools/gallery-site.py 资源包目录/excalidraw 静态输出目录` 生成 index.html。脚本逐张比对仓库作品和资源包图片，网页复用同站的画风资源。部署到 excalidraw/gallery/ 时同步检查 overview.png 是否仍与画风一览一致。只发布已公开的样例和提示词。

### 多张视觉参考

画廊封面由作品的 cover 标记指定，所有画风的默认 preview.png 对应画风一览的封面。单图复用作品原图，多页作品用首页单独预览，完整图卡仍按原编号取用。更新多页封面时同步导出首页。使用 `python3 -B tools/style-showcase.py assets/showcase` 可重新生成八张原生代表作与 PNG。

作品库与资源包共读 `assets/examples/works.json`。每种画风可收录多件作品。相同主题用 topic 合并展示，每件作品保留独立的画风、提示词和参考图。新增作品时使用稳定的英文文件名或设置唯一的 `slug`。同步运行画廊和资源打包命令，CLI 无需为新作品单独升级。

1. 先选择画法，再运行 `drawbuddy skills examples style-clean`。清单只含作品摘要和版本。
2. 例如订单状态图可以运行 `drawbuddy skills preview style-clean ref-orders`。用宿主看图工具打开返回的 PNG。其他题目根据清单选择，不把示例名称写入决策规则。
3. 清单和单件作品支持 `--offline`。同一份图片可复用已有单图或图卡缓存。清单为空时仍能用原有默认预览。查看一件多页作品获取该作品的整张 PNG，不下载同风格的其他作品。

### 风格资源

各画风均配有视觉参考、可编辑组件、文字规范和视觉参数。cards.png 是可选作品参考，缺少时不影响制作图卡。指定画法后按需读取，单张图无需下载整套图卡。图卡示例的业务内容、页数与配色仅供参考。

其中 9 套样例使用 DrawBuddy 新绘制的原生分组，每套含浏览器、手机、网关、服务、缓存、消息队列、数据库和存储副本。彩铅风沿用已有 6 个分组。极简手绘风配备独立绘制的原生组件。分片、分布式锁和熔断三页原图来自本地 WorkBuddy 作品，主体素材来自 Michel Caradec 的 Cloud Design Patterns。画廊按主体画法归类，原始生成过程和素材出处另行保留。各风格的组件名称和数量可以不同，读取当前版本的 components.json 获取分组，勿跨版本保存组 ID。公共素材库仍可按需选用。

维护内置图形时运行 `python3 tools/style-kits.py 临时目录`，可在末尾加风格短名只重建特定套件。工具使用本机 CLI 转换原生画布，保留未选中的套件，三页可编辑示例留在临时目录。极简手绘组件和同题样张用 `python3 tools/minimal-sketch.py 临时目录` 生成，保留三页原作作为独立参考。单色点睛和淡彩马克笔的组件由各自的三张原生作品提取，运行 `python3 tools/ink-kits.py` 重建两套组件索引、画布和预览。仅更新静态资源时重新打包资源树即可，入口和 CLI 不需要重新安装。

黑白打印、技术评审、手写名牌和左侧色条示例收录在简洁框图中，白板圈注示例收录在白板手绘中。原有编号与投影作品保留在同题版本中。
