---
name: sdbf-dlc-authoring
description: 制作、修改、检查和打包《千界万锻》（SDBF 整合包）的 DLC，也叫扩展包、拓展包。涵盖立项与设计审核、DLC Manager 的包结构与 pack.dc、KubeLoader 内容包与 KubeJS 脚本、Tetra 材料和改造数据、数值平衡、文案、任务章节、贴图、可选的 Forge 子模组、打包测试与发布，附脚手架、静态检查、打包、导出比对、文案表和取色脚本。只要任务涉及新建或维护扩展包、pack.dc、contentpack.json、contentpacks 目录、SDBF_DLC 目录，或者要给整合包加一套可以单独安装和卸载的内容，就先读本 skill，即使没有提到 DLC 这个词。
---

# 制作 SDBF 扩展包

扩展包是整合包的可卸载内容。成品是一个 ZIP，DLC Manager 把里面的文件复制进实例，KubeLoader 加载其中的脚本和数据，脚本做不到的部分写进扩展包自己的 Forge 模组。

适用环境：Minecraft 1.20.1、Forge 47.4.0、Java 17、KubeJS 2001.6.5-build.26、KubeLoader 0.1.0-Alpha、DLC Manager 4.0.3、Tetra 6.9.0、FTB Quests 2001.4.22。先看实例 `mods/` 里的文件名，版本变了就重新核对依赖它的结论。

路径写法：`<实例>` 是整合包的 `minecraft` 目录，`<工程>` 是扩展包的开发目录，`<id>` 是扩展包标识，`<skill>` 是本文件所在目录。

## 动手前先读

- `<实例>/SDBF_DLC/DLC_README.md`：主包提供的接口 `SDBF.*` 与用法。
- `<实例>/AGENTS.md`、`<实例>/kubejs/AGENTS.md`：主包的代码约定，扩展包同样遵守。
- `<实例>/docs/README.md`：主包已有系统的文档目录，避免做重复的内容。
- `<工程>` 已有的 README、设计文档和决定记录。先弄清已经定了什么，再提方案。

## 五条原则

1. **能干净卸载。** 只新增文件，不改主包文件。DLC Manager 卸载时按清单删除装进去的文件，直接改过的主包文件恢复不了，主包更新时还会冲突。
2. **以实例为准，不猜。** 物品 ID、事件、方法和字段都到 jar、脚本、数据包和日志里查，并记下出处。写错 ID 往往不报错，只是配方或效果悄悄消失。查不到的列成问题，逐条问作者。
3. **先审设计，再实装。** 内容、数值和显示文字先写成文档，审核通过后再写代码。第一个体系做完整、验收后再铺开其余体系，返工最少。
4. **一处定义，多处生成。** 数值、名称和说明只写在一个地方，数据、语言文件和文档表格由脚本生成。手改生成结果，下次生成就会丢。
5. **能不加就不加。** 优先用已有的物品、属性、事件和接口。注册新物品、新的效果机制、Mixin、改主包接口，都先说明理由，得到同意再做。

## 流程

| 阶段 | 做什么 | 算完成 |
| --- | --- | --- |
| 1 立项 | 定名称、标识、范围、面向的流程阶段、要附带的模组 | 作者确认。标识定下后不再改 |
| 2 调研 | 查主包现有内容、同类模组的做法和要用的接口 | 每个接口都在 jar 或脚本里找到 |
| 3 设计 | 按体系写主题、来源、效果、数值、文字示例、验收条目 | 待定问题清零，作者审核通过 |
| 4 技术验证 | 没把握的点各做一个最小例子进游戏看 | 结论写进文档，做不到的换方案 |
| 5 样板 | 完整做一个体系：数据、配方、文字、占位贴图 | 作者验收，数据格式随后固定 |
| 6 铺开 | 其余体系分批实装 | 每批检查通过，更新总进度 |
| 7 文案与资源 | 审校文案表，补贴图、JEI 说明、任务章节 | 没有空名称、紫黑贴图和漏译 |
| 8 测试 | 静态检查，安装，按清单进游戏 | 清单每行都有结果 |
| 9 发布 | 定版本、打包、在干净实例里装卸一遍 | 客户端和服务端都能装、能卸 |

内容少的扩展包可以合并 2–6，审核和安装测试不能省。各阶段的写法见 `references/design.md` 和 `references/release.md`。

## 内容放在哪

位置相对 `<工程>/pack/`，内容包指 `kubejs/contentpacks/<id>/`。

| 内容 | 位置 | 改动后怎样生效 |
| --- | --- | --- |
| 物品、方块注册 | 内容包 `startup_scripts/` | 重启 |
| 配方、标签、战利品、服务端事件、`SDBF.*` 接口 | 内容包 `server_scripts/` | `/reload` |
| 要读写主包脚本变量的代码 | `kubejs/server_scripts/<id>/` | `/reload` |
| 新的数据文件 | 内容包 `data/` | `/reload` |
| JEI、客户端提示 | 内容包 `client_scripts/` | F3+T |
| 贴图、模型、语言 | 内容包 `assets/` | F3+T |
| 任务章节 | `config/ftbquests/quests/chapters/<id>.snbt` | 重启 |
| 附带的第三方模组 | `mods/` | 重启 |
| 高频结算、实体数据、网络、Mixin | `<工程>/mod/` 子工程 | 重新构建并重启 |

内容包看不到主包脚本里声明的变量，只有 `SDBF` 接口例外。这是最容易踩的坑，详见 `references/scripts.md`。

## 工具

需要 Python 3.11+，语法检查另需 Node.js，取色另需 Pillow。每个脚本加 `-h` 看全部参数。工程放在实例根目录下时会自动找到实例，否则加 `--instance <实例>`。

| 命令 | 用途 |
| --- | --- |
| `python <skill>/scripts/new_dlc.py <id> --name 中文名 --en-name 英文名 --author 作者 --dir <工程> [--mod]` | 新建工程骨架，`--mod` 另带 Forge 子工程 |
| `python <skill>/scripts/check_dlc.py <工程>` | 静态检查：元数据、脚本语法与约定、JSON、语言、贴图、任务 ID、Tetra 原理图、对主包物品和模组的引用 |
| `python <skill>/scripts/build_dlc.py <工程> [--test]` | 检查、构建模组、打包到 `dist/`；`--test` 写到实例的 `SDBF_DLC/pack/` |
| `python <skill>/scripts/diff_export.py <现有目录> <新导出> [--apply]` | 比对生成数据，看清改动后再覆盖 |
| `python <skill>/scripts/text_table.py <工程>` | 把玩家看得到的文字收成 CSV 供审校 |
| `python <skill>/scripts/item_tints.py --instance <实例> 物品ID …` | 取物品贴图的平均色，给 Tetra 材料着色 |

`assets/export_template.py` 是生成脚本的样例，含数值取整、写文件和清理旧文件。同一形状的数据文件超过二三十个时，复制到 `<工程>/tools/` 改写。

每次改完先跑 `check_dlc.py`。它查不出玩法问题，通过后仍要进游戏。

## 参考文档

用到哪一块再读哪一份。

| 文档 | 什么时候读 |
| --- | --- |
| `references/design.md` | 写设计文档、定数值、做平衡、写生成脚本 |
| `references/package.md` | 写 `pack.dc`、附带第三方模组、弄清安装和卸载会做什么 |
| `references/scripts.md` | 写 KubeJS 脚本、注册物品、改主包已有的内容 |
| `references/tetra.md` | 加 Tetra 材料、模块、改造、原理图或模块化物品 |
| `references/text-and-art.md` | 写文案、语言文件、任务章节，画贴图 |
| `references/forge-mod.md` | 判断要不要写模组、建子工程、写事件处理和 Mixin |
| `references/release.md` | 检查、安装测试、测试清单、发布 |

## 协作

- 提交和推送由作者决定，没有要求就不做。
- 工程和实例里常有作者或其他会话没提交的改动。写文件前重新读一遍，只改任务涉及的部分。
- 不在仓库里留测试代码、探针、备份和临时文件。排查用的脚本用完就删。
- 设计文档按体系组织，简短，不用第二人称。
- 每次改完说明三件事：改了哪些文件，要重启还是 `/reload`，客户端和服务端是否都要更新。

## 常见故障

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 主包脚本里明明有的变量报 `is not defined` | 内容包与主包脚本的作用域分开 | 把这段代码移到 `kubejs/server_scripts/<id>/` |
| `"SDBF" is not defined` | 内容包先于主包加载，或写在启动、客户端脚本里，或主包早于 2026-12-25 | `contentpack.json` 声明 `dependencies`，只在 `server_scripts/` 里用，更新主包 |
| 内容包脚本有时先于主包执行 | 没有声明顺序 | `contentpack.json` 的 `dependencies` 写 `kubejs`、`after` |
| 日志有 `Apply mixin for …`，但没有效果 | KLM 只能注入 `function 名称()` 声明 | 见 `references/scripts.md` 的「改主包已有的内容」 |
| `SDBF.removeRecipes` 没有效果 | 写在脚本顶层，名单在配方事件开始前被清空 | 写进 `ServerEvents.recipes` 的回调 |
| 覆盖数据没有生效 | 主包 `kubejs/data/` 盖过内容包 `data/` | 改用 `ServerEvents.highPriorityData` |
| 模块化物品在创造栏和 JEI 里没有名称和贴图 | 默认实例没有装模块 | 注册时写默认模块，见 `references/tetra.md` |
| 任务 ID 每次启动都变，前置丢失 | ID 首位是 8–F，或与别处重复 | 换成首位 0–7 的新 ID |
| 重启后扩展包自己消失 | `pack.dc` 的兼容条件与实例不符，被自动卸载 | 核对 `[basic]` 与 `[modpack]` |
| 重装后还是旧内容 | 同一版本不会替换 | 先卸载，再装新的 ZIP，按提示重启 |
| 构建后进游戏报 Mixin 找不到目标 | 映射表缺失 | 重新完整构建，见 `references/forge-mod.md` |
| 改了启动脚本或模组，`/reload` 没反应 | 只在启动时加载 | 重启 |
