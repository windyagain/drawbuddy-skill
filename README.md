# DrawBuddy · 智能绘图

在 WorkBuddy 里用中文描述需求，生成可编辑的 Excalidraw 架构图、时序图、流程图或状态图。想调整已有图时，直接说要改哪个节点、哪条箭头，或附上原画布文件。

**[下载 WorkBuddy 安装包 v1.1.3](https://github.com/windyagain/drawbuddy-skill/raw/refs/heads/main/drawbuddy-workbuddy-1.1.3.zip)** · [查看入口规则](SKILL.md) · [查看高清效果图](assets/flash-sale.png)

## 安装

1. 准备 [Node.js 22 或更高版本](https://nodejs.org/)，并确认终端可以运行 `node --version` 和 `npx --version`。
2. 下载上方的安装包，保留 ZIP 格式。GitHub 的 **Code → Download ZIP** 会打包整个仓库，请选上方的专用安装包。
3. 在 WorkBuddy 打开「专家·技能·连接器 → 技能」，点击右上角「+」，选择「上传技能」，导入安装包并启用「智能绘图」。
4. 新建任务，输入 `/` 选择「智能绘图」，再描述想画的内容。

首次使用需要联网并允许执行命令。Skill 通过 npx 下载并缓存 [drawbuddy@0.1.0](https://www.npmjs.com/package/drawbuddy)，无需全局安装 CLI。绘图规范和素材按需联网读取。

## 彩铅风图例

同样的彩色斜线和手绘轮廓，可以用来画出系统角色，也可以标出一次请求经过的参与者。

| [AI Agent 服务架构](assets/styles/pencil.png) | [异步任务时序](assets/styles/pencil-task.png) |
| --- | --- |
| ![彩铅风架构图](assets/styles/pencil.png) | ![彩铅风异步任务时序图](assets/styles/pencil-task.png) |
| 看接入、编排、模型与工具之间的调用关系。 | 看请求何时被受理，以及任务编号如何返回。 |

新版彩铅风预览。当前公开安装包 v1.1.3 暂未包含这套点名规范。

## 一张架构图，19 种画法

用同一张 AI Agent 服务架构图比较 19 种画风。接入层提交任务，Agent 编排层调用模型和工具，再将结果返回接入层。图中实线表示请求，虚线表示返回。

试试说「用工程蓝图风画一张 AI Agent 服务架构图」。

[下载离线风格对比页](https://raw.githubusercontent.com/windyagain/drawbuddy-skill/main/assets/styles/styles.html) · [查看高清总览](assets/styles/overview.png)

将对比页保存为 `styles.html` 后用浏览器打开，可以按用途筛选、放大、并排比较和下载单张 PNG。以下为独立制作的风格示意，实际生成效果会随内容和模型变化。

![AI Agent 服务架构的 19 种画风](assets/styles/overview.png)

| 风格与原图 | 适用场景 | 视觉特点 |
| --- | --- | --- |
| [白板手绘风](assets/styles/outline.png) | 日常绘图、架构讨论 | 空心彩框，留白多，适合边讲边改。 |
| [教学手绘风](assets/styles/handdrawn.png) | 协议原理、知识讲解 | 浅色框搭配手写字，便于跟踪消息方向。 |
| [简洁专业风](assets/styles/clean.png) | 产品文档、业务流程 | 弱化装饰，让读者先看清步骤。 |
| [技术评审风](assets/styles/technical.png) | 技术方案、复杂架构 | 分区、编号和线型便于逐条核对调用。 |
| [演示文稿风](assets/styles/presentation.png) | PPT、技术分享 | 放大主节点，适合投影和口头讲解。 |
| [技术博客风](assets/styles/tech-blog.png) | 技术文章、架构解析 | 编号、色带和浅底分区适合长文插图。 |
| [暗黑科技风](assets/styles/dark.png) | 技术视频、投屏演示 | 深色底和高亮路径适合暗场播放。 |
| [云架构风](assets/styles/cloud.png) | 云部署、微服务架构 | 资源图形与虚线边界突出服务归属。 |
| [信息图风](assets/styles/infographic.png) | 科普、数据解读 | 大编号和对比色强调模块分工。 |
| [手账涂鸦风](assets/styles/doodle.png) | 学习笔记、自媒体 | 纸张纹理、胶带和随手标记。 |
| [极简黑白风](assets/styles/monochrome.png) | 论文、打印 | 依靠字重和虚实线区分信息。 |
| [工程蓝图风](assets/styles/blueprint.png) | 系统设计、工程原理 | 制图网格、定位标记与细描边。 |
| [便利贴风](assets/styles/sticky.png) | 头脑风暴、需求梳理 | 纸片和轻微旋转强调可移动的讨论单元。 |
| [马卡龙风](assets/styles/pastel.png) | 知识分享、轻量课件 | 柔和色块与大圆角降低视觉密度。 |
| [像素风](assets/styles/pixel.png) | 趣味技术科普 | 硬阴影、阶梯角与等宽字模拟游戏界面。 |
| [字节技术文章风](assets/styles/bytedance.png) | 平台架构、技术拆解 | 统一蓝色模块头，强化平台分层。 |
| [Apple发布会风](assets/styles/apple.png) | 产品发布、主题演讲 | 极简黑底、大字和单一高亮重点。 |
| [白板教学风](assets/styles/whiteboard.png) | 圈注讲解、教学视频 | 红色圈注锁定讲解重点。 |
| [彩铅风](assets/styles/pencil.png) | 技术图解、知识分享 | 用物件轮廓和斜排线区分角色，也可看[异步任务时序图](assets/styles/pencil-task.png)。 |

## WorkBuddy 实测 · 从生成到局部修改

第一轮可以这样说：

> 用白板手绘风画一张电商秒杀架构图。突出 Redis 防超卖、消息队列削峰和异步建单失败后的库存补偿。使用简体中文和合适的图标，保存可编辑画布和 PNG 到本地。

初稿误用了 RabbitMQ 图标。第二轮让 WorkBuddy 在原画布副本上修正：

> 只替换 Redis 库存缓存节点的图标，从素材库选择正确的 Redis 标志，避开文字和连线。其他内容保持不变，另存为新文件。

下图是第二轮的实际输出。对比两份画布，除图标外的 184 个原有元素均保持不变，包括全部 14 条箭头。

[![WorkBuddy 绘制的电商秒杀系统架构图，展示库存预扣、异步下单和失败补偿](assets/flash-sale.png)](assets/flash-sale.png)

## 保存与分享

默认保存到本地。保留 `.excalidraw` 文件供下次编辑，PNG 用于预览和分享。只有明确要求云端交付时才将完整画布上传到 DrawBuddy 画布服务，持链接者可查看和修改。涉及敏感信息时请勿使用公开链接，并留意 WorkBuddy 自身的数据处理设置。
