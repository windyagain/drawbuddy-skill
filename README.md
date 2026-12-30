# <img src="assets/drawbuddy.png" alt="" width="42"> DrawBuddy · 智能绘图

用自然语言画架构图、流程图、时序图和系列图卡。支持 13 种画风。你可以指定画风，也可以让 AI 按内容选择。设备、存储和系统架构优先用彩铅风，时序交互和概念辨析优先用白板手绘。

**生成后可直接在网页上手动编辑**。打开编辑链接，就能修改文字、拖动节点、调整连线。本地还会保留 Excalidraw 源文件和 PNG 预览。

[浏览画廊和提示词](https://skills.peter-pan.website/excalidraw/gallery/index.html#styles) · [npm 包](https://www.npmjs.com/package/drawbuddy) · [在 WorkBuddy 中安装](#workbuddy) · [SkillHub 详情页](https://skillhub.cn/skills/user_4af6d270/drawbuddy)

## 用 npm 安装命令行工具

需要 [Node.js 22 或更高版本](https://nodejs.org/) 和 npm。首次安装和后续升级都在终端运行这条命令。

```sh
npm install -g drawbuddy@latest
```

安装后，运行第一条命令查看帮助，再运行第二条确认能联网读取绘图规范。列表中应有 `drawing`、`style-pencil` 等条目。

```sh
drawbuddy --help
drawbuddy skills list
```

如果只想试用，可以跳过全局安装，用 npx 查看同一份列表。下文命令里的 `drawbuddy` 也可以换成 `npx --yes drawbuddy@latest`。

```sh
npx --yes drawbuddy@latest skills list
```

### 让 AI 画第一张图

npm 安装的是 `drawbuddy` 命令。它不会自动给 AI 助手注册 Skill。在能执行终端命令的 Codex、Claude Code 或 Cursor 中，复制这段话即可开始。

> 请先执行 `drawbuddy skills show drawing`，读取绘图规范。用彩铅风画一张中文示意图，解释手机拍的照片为什么能在电脑上看到。标清原图存在哪里、电脑如何发现新照片，以及点开时从哪里下载原图。仅在本地保存可编辑的 .excalidraw 文件和 PNG 预览。

AI 负责理解需求、设计布局和生成图元。CLI 提供规范、素材、检查和渲染工具。导出 PNG 需要本机安装 Chrome。

### 在终端把 Mermaid 转成可编辑的图

手头已经有 Mermaid 文本时，可直接在空目录试下面两条命令。第一条生成可编辑的画布，第二条导出预览。两份文件都保存在当前目录。

```sh
echo 'flowchart LR; A[手机] -->|上传| B[云相册] -->|同步| C[电脑]' | drawbuddy mermaid - --out album.excalidraw
drawbuddy render album.excalidraw --out album.png
```

<a id="workbuddy"></a>

## 在 WorkBuddy 中安装智能绘图

使用 WorkBuddy 时，直接安装 Skill 即可。它会通过 npm 自动获取 CLI，无需再全局安装。请先准备 Node.js 22+ 和 npm，首次使用需联网并允许执行命令。

1. 打开「专家·技能·连接器 → 技能」，搜索「智能绘图」。也可以在 [SkillHub](https://skillhub.cn/skills/user_4af6d270/drawbuddy) 搜索 `drawbuddy`。
2. 安装并启用「智能绘图」。已安装的用户可以在「已安装」列表中找到它。
3. 新建任务，输入 `/` 选择「智能绘图」，然后说「用白板手绘画一张 Redis 主从全量同步时序图」。

**手动导入**时，下载 [WorkBuddy 专用安装包 v1.2.4](./drawbuddy-workbuddy-1.2.4.zip?raw=1)。保留 ZIP 格式，在技能页点击「+ → 上传技能」。GitHub 的「Code → Download ZIP」包含整个源码仓库，不能直接当作技能包导入。

## 保存与分享

使用 WorkBuddy 的「智能绘图」时，默认返回可点击的网页编辑链接，并在当前任务目录保留同一版的 `.excalidraw` 源文件和 PNG 预览。完整画布和附件会上传到 draw.peter-pan.website，**持链接者可以查看和修改**。网页上的后续编辑不会自动覆盖本地文件。

如需仅保存在本机，请说“只存本地”或“不要上传”。离线时不访问云端画布。遇到敏感内容，先在本地交付并征得同意后再上传。云端保存或核验失败时仍保留本地成果，并说明具体情况。

## 彩铅风图例

同样的彩色斜线和手绘轮廓，可以用来画出系统角色，也可以标出一次请求经过的参与者。

| [AI Agent 服务架构](assets/styles/pencil.png) | [异步任务时序](assets/styles/pencil-task.png) |
| --- | --- |
| ![彩铅风架构图](assets/styles/pencil.png) | ![彩铅风异步任务时序图](assets/styles/pencil-task.png) |
| 看接入、编排、模型与工具之间的调用关系。 | 看请求何时被受理，以及任务编号如何返回。 |

可以直接点名画风，例如“用彩铅风画手机日志上报架构”。

## 画风一览

[浏览作品和提示词](https://skills.peter-pan.website/excalidraw/gallery/index.html) · [同题对照](https://skills.peter-pan.website/excalidraw/gallery/index.html#same)

| 画风 | 识别特征 | 规范 |
| --- | --- | --- |
| [彩铅风](assets/examples/logs.png) | 用椭圆顶、侧面或叠片画出体积，在主面铺开清晰的彩色斜排线 | [style-pencil](references/style-pencil.md) |
| [极简手绘](assets/kits/minimal-sketch/cover.png) | 用几笔黑色细线勾出物件，短标签放在轮廓外，少量实色点题 | [style-minimal-sketch](references/style-minimal-sketch.md) |
| [白板手绘](assets/showcase/outline.png) | 彩色马克笔勾出空心轮廓，转角和收笔处有轻微重影 | [style-outline](references/style-outline.md) |
| [像素风](assets/showcase/pixel.png) | 用整格色块拼出物件，外轮廓和内部图案都沿网格逐级转折 | [style-pixel](references/style-pixel.md) |
| [纸张拼贴](assets/showcase/sticky.png) | 用有独立纸边的便签拼出层次，轻微偏角、薄投影和固定点交代前后关系 | [style-sticky](references/style-sticky.md) |
| [手账涂鸦风](assets/showcase/doodle.png) | 在同一页纸上画出随手小画，用手写旁注和荧光笔迹标出重点 | [style-doodle](references/style-doodle.md) |
| [暗黑科技风](assets/showcase/dark.png) | 在深色面上用亮边标出活跃节点，沿连续亮线追踪数据流 | [style-dark](references/style-dark.md) |
| [工程蓝图风](assets/showcase/blueprint.png) | 深蓝图纸上画细线结构，用刻度、定位十字和工程标注交代位置 | [style-blueprint](references/style-blueprint.md) |
| [马卡龙风](assets/showcase/pastel.png) | 用柔和圆润的浅色块拼出主体，靠相邻色面的深浅变化区分层次 | [style-pastel](references/style-pastel.md) |
| [Apple 发布会风](assets/showcase/apple.png) | 用大幅留白托起一个主角，配一句醒目的短标题 | [style-apple](references/style-apple.md) |
| [单色点睛风](assets/showcase/spot.png) | 白纸上用石墨灰细线勾形，只用一种亮色斜排线点出关键变化 | [style-spot](references/style-spot.md) |
| [淡彩马克笔风](assets/showcase/marker.png) | 细墨线勾形，半透明宽笔扫出色面，留有白缝和叠色 | [style-marker](references/style-marker.md) |
| [简洁框图](assets/examples/orders.png) | 精确的几何框与细直线沿基线对齐，用间距和字级划分主次 | [style-clean](references/style-clean.md) |

## WorkBuddy 实测 · 从生成到局部修改

先描述业务流程和交付要求。

> 用白板手绘风画一张电商秒杀架构图。突出 Redis 防超卖、消息队列削峰和异步建单失败后的库存补偿。使用简体中文和合适的图标，保存可编辑画布和 PNG 到本地。

初稿误用了 RabbitMQ 图标。第二轮只要求 WorkBuddy 修正副本里的图标。

> 只替换 Redis 库存缓存节点的图标，从素材库选择正确的 Redis 标志，避开文字和连线。其他内容保持不变，另存为新文件。

下图是第二轮的实际输出。对比两份画布，除图标外的 184 个原有元素均保持不变，包括全部 14 条箭头。

[![WorkBuddy 绘制的电商秒杀系统架构图，展示库存预扣、异步下单和失败补偿](assets/flash-sale.png)](assets/flash-sale.png)

## 维护与资源

[技能入口](SKILL.md) · [通用绘图规范](references/drawing.md) · [维护指南](MAINTENANCE.md) · [第三方素材与许可](THIRD_PARTY_NOTICES.txt)
