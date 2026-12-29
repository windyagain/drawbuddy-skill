# DrawBuddy · 智能绘图

在 WorkBuddy 里用中文描述需求，生成可编辑的 Excalidraw 架构图、时序图、流程图或状态图。想调整已有图时，直接说要改哪个节点、哪条箭头，或附上原画布文件。

**[下载 WorkBuddy 安装包 v1.1.3](https://github.com/windyagain/drawbuddy-skill/raw/refs/heads/main/drawbuddy-workbuddy-1.1.3.zip)** · [查看入口规则](SKILL.md) · [查看高清效果图](assets/flash-sale.png)

## 安装

1. 准备 [Node.js 22 或更高版本](https://nodejs.org/)，并确认终端可以运行 `node --version` 和 `npx --version`。
2. 下载上方的安装包，保留 ZIP 格式。GitHub 的 **Code → Download ZIP** 会打包整个仓库，请选上方的专用安装包。
3. 在 WorkBuddy 打开「专家·技能·连接器 → 技能」，点击右上角「+」，选择「上传技能」，导入安装包并启用「智能绘图」。
4. 新建任务，输入 `/` 选择「智能绘图」，再描述想画的内容。

首次使用需要联网并允许执行命令。Skill 通过 npx 下载并缓存 [drawbuddy@0.1.0](https://www.npmjs.com/package/drawbuddy)，无需全局安装 CLI。绘图规范和素材按需联网读取。

## WorkBuddy 实测 · 从生成到局部修改

第一轮可以这样说：

> 用白板手绘风画一张电商秒杀架构图。突出 Redis 防超卖、消息队列削峰和异步建单失败后的库存补偿。使用简体中文和合适的图标，保存可编辑画布和 PNG 到本地。

初稿误用了 RabbitMQ 图标。第二轮让 WorkBuddy 在原画布副本上修正：

> 只替换 Redis 库存缓存节点的图标，从素材库选择正确的 Redis 标志，避开文字和连线。其他内容保持不变，另存为新文件。

下图是第二轮的实际输出。对比两份画布，除图标外的 184 个原有元素均保持不变，包括全部 14 条箭头。

[![WorkBuddy 绘制的电商秒杀系统架构图，展示库存预扣、异步下单和失败补偿](assets/flash-sale.png)](assets/flash-sale.png)

## 保存与分享

默认保存到本地。保留 `.excalidraw` 文件供下次编辑，PNG 用于预览和分享。只有明确要求云端交付时才将完整画布上传到 DrawBuddy 画布服务，持链接者可查看和修改。涉及敏感信息时请勿使用公开链接，并留意 WorkBuddy 自身的数据处理设置。
