# SenDims-BanForges 整合包 AI 精准问答系统设计文档

> **当前落地版本**  详见 [工具说明](../tools/ai_builder/README.md) 和 [统一入口](../../AGENTS.md)。下文保留原设计和验收目标，示意目录以本节为准。
>
> - 本机实例为 r_261231，Minecraft 1.20.1，Forge 47.4.28。特供工作树为 1.2.6，开发依赖 Forge 47.4.0。构建会重新读取实例和源码版本。
> - 工具按整合包约定放在 `docs/tools/ai_builder/`，配置使用 Python 3.11 内置支持的 TOML。热层覆盖 KubeJS、FTB Quests、选定配置、特供 main 和 pack 源集。索引只作导航，原文件用于最终核实。
> - 网页端优先合成、任务和阶段推进，容量上限 400 KiB。脚本保留有条件的原始调用，不执行 JavaScript。长尾内容通过私有离线检索页补充。仓库中的 AGENTS.md 提供规则，随版本变化的数据由生成器附加到聊天包。
> - 自动化采用本机一键构建和现有发版命令的可选开关。第三方代码留在本地。没有配置外部模型蒸馏、远程 CI 或公开托管。

> **文档用途**：作为基础版 `AGENTS.md`（Agent 模式规范）的架构升级与续做蓝图，统一记录完整需求、系统架构、自动化“编译”流水线及分阶段实施计划。
> **关联仓库**：
> - 整合包项目：`https://github.com/Tonywww2/SenDims-BanForges-ModPack`
> - 特供模组项目：`https://github.com/Tonywww2/SlashBlade-SenDims`

---

## 1. 核心需求与约束

### 1.1 用户体验目标（极简入口）
- 玩家只需复制**一个文件或一个固定链接**，丢进任意 AI 工具的聊天框，即可开始精准提问整合包相关问题。
- **双端兼容**：
  - **Agent 模式**：支持具备终端/文件系统能力的客户端（如 dsh、Claude Code、Cursor、Codex、OpenCode 等），能自由检索源码并按需动态反编译。
  - **Chat 模式**：支持无终端权限的普通网页聊天框（如网页版 DeepSeek、ChatGPT、Kimi、Gemini 等）。

### 1.2 准确性要求（源码级真相）
- **彻底弃用外部 Wiki**：本整合包包含大量深度魔改，第三方 Mod 的 Wiki 时效性差且与魔改后逻辑严重不符，禁止作为依据。
- **反编译源码为最高基准**：涉及模组底层机制与数值公式时，最精确的信息来源必须是真实源码（自研源码 / 开源对应版本源码 / 第三方 JAR 反编译源码），并与整合包魔改覆写层联合校验。

### 1.3 维护成本要求（适配高频更新）
- 整合包更新频率极高，**不接受每次更新后手工反编译或手动整理文档**。
- **可接受自动“编译”**：允许在每次整合包/特供模组更新后，通过自动化脚本或 CI 流水线重新生成 AI 知识资产，但流水线必须具备增量缓存能力以控制耗时。
- 合理利用开源 Mod 的仓库信息作为辅助索引，同时以本地/缓存反编译结果兜底闭源 Mod 与精确版本一致性。

---

## 2. 现有基础（续做起点）

目前已完成 **Phase 0：基础版 `AGENTS.md`**，已定义以下能力：
1. **真相优先级**：魔改覆写层 > 特供模组源码层 > 第三方模组逻辑层。
2. **工作区自动拉取**：无本地文件时自动浅克隆（`--depth 1`）两个官方仓库至 `.ai_cache/`，不执行 Gradle 构建。
3. **四步调查漏斗**：
   - 搜魔改脚本与特供源码（排除贴图/模型/音效噪音）；
   - 直接用 Python 读取第三方 JAR 内的纯文本 JSON（配方、标签、`zh_cn.json`）；
   - 查阅开源第三方 Mod 对应版本仓库；
   - 按需调用 **CFR** 对单个 `.class` 实时反编译输出至 stdout（严禁全量反编译污染上下文）。
4. **回答规范**：先结论后机制，必须附带文件/类名/方法名出处，查不到时诚实声明。

**现有基础的缺口（本设计文档要解决的问题）**：
- 普通网页 Chat（如网页版 DeepSeek）没有终端能力，无法执行 `AGENTS.md` 中的命令。
- 缺少前置的自动化增量“编译”流水线（去混淆、脱水压缩、中英映射、Mixin 注入索引）。
- 原文档尚未写死“禁外部 Wiki”与“自顶向下覆盖链强校验”规则。

---

## 3. 系统总体架构：同源双形态 + 增量自动编译

系统采用**「一份统一规则源 + 一条哈希增量编译流水线 + 两套适配不同端的能力产物」**架构：

```text
[输入源]
  ├── SenDims-BanForges-ModPack（魔改脚本 / 配置 / 数据包 / 任务线 / mods 清单）
  ├── SlashBlade-SenDims（特供模组 Java 源码 / Mixin / data）
  └── 本地或私库 mods/*.jar（精确安装版本的第三方 Mod）
            │
            ▼
[自动“编译”流水线（按热/冷分层 + SHA-256 增量缓存）]
  ├── 热层编译（每次更新必跑，通常 5~15 秒）
  │     ├── 提取魔改覆写层 & 拍平单行配方 DSL
  │     ├── 合并全局中英词典（zh_cn.json <-> 注册 ID）
  │     ├── 脱水特供模组源码（剔除 client/render/gui/datagen）
  │     └── 扫描生成 Mixin 注入索引表（目标第三方类 -> SenDims Mixin）
  └── 冷层编译（按 JAR 的 SHA-256 缓存，未更换 Mod 耗时约 0 秒）
        ├── 自动提取 mods.toml / fabric.mod.json 版本与开源仓库元数据
        ├── Tiny Remapper 套用官方 Mojmap 还原混淆名（m_xxxx_ / f_xxxx_）
        ├── Vineflower / CFR 反编译并剔除客户端渲染与网络样板类
        └── （可选）LLM 增量蒸馏为高密度精确逻辑规格（保留公式/NBT/类名）
            │
            ├──► [产物 A：Agent 模式]
            │      双模式 AGENTS.md + 预去混淆/反编译源码缓存索引（支持 rg 秒搜与按需单类反编译）
            │
            └──► [产物 B：Chat 模式（适配网页 DeepSeek 等）]
                   ├── 形态 B1（主力单文件）：SENDIMS_CHAT_PACK.md（约 200~400 KB，拖进聊天框即用）
                   └── 形态 B2（进阶大容量）：极简静态切片网页（搜关键词 -> 一键复制原始反编译代码上下文）
```

---

## 4. 核心设计细节

### 4.1 绝对真相与覆盖链规则（重度魔改防错核心）
为防止 AI 仅读取第三方 Mod 原始代码就得出错误结论，双端必须强制执行**自顶向下三层覆盖链核查**，且**彻底禁止引用任何外部 Wiki**：

1. **第 1 层（最终裁决）**：检查整合包 `kubejs/`、`scripts/`、`datapacks/`、`config/`、`defaultconfigs/`、`ftbquests/` 是否修改、禁用了对应配方、属性、战利品或拦截了事件。
2. **第 2 层（特供覆写）**：查阅 **Mixin 注入索引表** 与 `SlashBlade-SenDims` 源码，确认是否通过 `@Inject` / `@Redirect` / `@ModifyVariable` 或事件监听器覆写了原模组行为。
3. **第 3 层（基础实现）**：读取对应版本的第三方模组反编译源码（去混淆后）获取底层公式与触发条件。
4. **输出要求**：若某机制被整合包魔改过，回答需明确指出“原模组逻辑 -> 被哪个文件/Mixin 改成了什么”，并标注来源路径。

### 4.2 三层增量编译的脱水与压缩策略
面向普通网页 Chat（如网页版 DeepSeek）时，单文件上下文窗口有限，必须通过“编译期脱水”避免截断：

| 处理对象 | 编译期优化动作 | 预期收益 |
| :--- | :--- | :--- |
| **语言文件** | 汇总整合包与全部 JAR 内的 `zh_cn.json`，产出极简 `中文名=注册ID` 索引 | 玩家问中文名时精准锚定英文 ID 与类名 |
| **配方 / 任务** | 将冗长 JSON / SNBT 拍平成单行 DSL（如 `[工作台] A*2 + B -> C`），剔除 UI 坐标排版字段 | 通常可压缩 80%~90% 体积，推理准确度更高 |
| **特供模组源码** | 保留 `src/main/java` 中机制、伤害、实体、Mixin 与配置类；剔除 `client/`、`render/`、`gui/`、`model/`、`datagen/`、`assets/` | 去除 60%~80% 纯视觉噪音，保留 100% 真实服务端逻辑 |
| **Mixin 关联** | 正则/AST 扫描 `@Mixin(...)`，自动生成 `第三方目标类 -> 特供 Mixin 文件` 映射表放在文件顶部 | 避免查原 Mod 源码时漏看暗改逻辑 |
| **第三方 JAR** | 按 `SHA-256` 哈希缓存；新增/升级时执行 `Mojmap Remap -> Vineflower/CFR 反编译 -> 剔除客户端类`；进入单文件包前可选做“Code-to-Spec 精确公式蒸馏” | 高频更新时零重复反编译，兼顾体积与源码级精度 |

### 4.3 Chat 模式两种交付形态对比

| 交付形态 | 玩家操作 | 适用规模与场景 |
| :--- | :--- | :--- |
| **形态 B1：单文件知识包**（`SENDIMS_CHAT_PACK.md`） | 直接拖进网页 DeepSeek / Kimi / ChatGPT 提问 | **MVP 首选**。总大小建议软控在 200~400 KB，内嵌双模式指令 + 魔改全集 + 特供源码 + 核心 Mod 源码/精确规格；文末透明列出未内嵌文件清单防编造 |
| **形态 B2：静态反编译切片器**（单页 HTML） | 打开固定链接 -> 输入中文名/ID -> 自动聚合并一键复制关联的魔改脚本、Mixin 和**原始反编译 `.java` 代码** -> 贴进网页 DeepSeek | **进阶扩展**。当 Mod 数量极多（如 80~100+）或希望网页 Chat 直接阅读未经蒸馏的原始第三方 Java 代码时使用，无视网页端上下文上限 |

---

## 5. 对现有 `AGENTS.md` 的改造要点（续做第一步）

在现有基础版 `AGENTS.md` 上进行以下增量修改，即可升级为双模式统一入口：

1. **新增“运行模式自检路由”**（放在文档靠前位置）：
   - **分支 A（Agent 模式）**：具备终端/文件读写能力 -> 执行本地/缓存检索与按需反编译。
   - **分支 B（Chat 模式）**：处于无终端网页框 -> 严禁假装运行命令或让玩家手敲命令；直接检索本文件底部的 `[EMBEDDED SNAPSHOT]` 区块；若涉及未收录的第三方代码，如实说明边界并指引精确排查文件。
2. **强化规则**：删除对外部 Wiki 的依赖提示，写入第 4.1 节的**“禁 Wiki + 三层覆盖链核查”**铁律。
3. **补充跨平台命令**：为现有 Bash 搜索与反编译命令补充 Windows PowerShell 等效命令（兼容纯 Windows 环境下的 Agent）。
4. **接入预编译产物**：让 Agent 优先检索自动编译好的去混淆源码缓存目录与 Mixin 索引表，仅在缓存缺失时回退到现场 CFR/Vineflower 单类反编译。

---

## 6. 分阶段续做路线图

### 规划目录结构（建议放在整合包仓库或独立私有构建仓库）
```text
SenDims-BanForges-ModPack/
├── AGENTS.md                        # 双模式统一规范入口（核心维护文件）
├── AI_KNOWLEDGE_DESIGN.md           # 本文档（架构与续做蓝图）
├── scripts/ai_builder/
│   ├── config.yaml                  # MC 版本、加载器、核心优先 Mod 列表、体积上限配置
│   ├── build_hot_layer.py           # 热层编译：魔改脱水、配方拍平、中英词典、Mixin 索引
│   ├── decompile_mods.py            # 冷层编译：SHA-256 增量缓存 + Mojmap Remap + Vineflower/CFR
│   ├── distill_specs.py             # （可选）第三方反编译代码到精确逻辑规格的增量蒸馏
│   └── export_artifacts.py          # 组装输出 SENDIMS_CHAT_PACK.md 与（可选）切片器索引 JSON
├── .ai_build_cache/                 # （加入 .gitignore）按 JAR SHA-256 存放的去混淆反编译缓存
└── dist/                            # 编译产物目录（供随整合包分发或内部托管）
    ├── SENDIMS_CHAT_PACK.md         # 网页 DeepSeek 等 Chat 模式单文件包
    └── slicer/                      # （Phase 4 可选）静态反编译切片器网页
```

### 实施阶段划分

- **Phase 1：升级 `AGENTS.md` 为双模式终稿**
  - 集成双模式自检路由、禁 Wiki 覆盖链铁律、Windows PowerShell 命令兼容。
  - **验收标准**：同一份 `AGENTS.md` 喂给 dsh 等 Agent 能正常走终端流，喂给网页 DeepSeek 不会胡乱伪造命令输出。
- **Phase 2：打通热层自动编译（跑通 Chat 模式 MVP）**
  - 实现 `build_hot_layer.py` 与 `export_artifacts.py`，自动拉取/读取整合包与 `SlashBlade-SenDims`，产出中英词典、Mixin 索引、脱水源码与单文件 `SENDIMS_CHAT_PACK.md`。
  - **验收标准**：每次整合包更新后 30 秒内生成最新单文件；拖进网页 DeepSeek 能准确回答魔改配方与 `SlashBlade-SenDims` 技能伤害公式。
- **Phase 3：接入冷层增量去混淆与反编译**
  - 实现 `decompile_mods.py`（SHA-256 缓存 + Tiny Remapper Mojmap 去混淆 + Vineflower/CFR 反编译 + 客户端类裁剪），并自动扫描 `mods.toml` / `fabric.mod.json` 生成开源仓库元数据表。
  - **验收标准**：首次全量反编译后，日常仅改脚本/特供模组时冷层耗时接近 0 秒；更换单个第三方 JAR 时仅增量重编该 JAR，且产出的源码无 `m_xxxx_` 原版混淆名。
- **Phase 4：自动化触发与大容量扩展（按需推进）**
  - 接入发版脚本或 GitHub Actions（支持 `SlashBlade-SenDims` 推送时联动触发重建）。
  - 若第三方 Mod 体积超出单文件上限，补齐 `distill_specs.py`（增量逻辑蒸馏）或 `dist/slicer/`（零后端静态源码切片器网页）。

---

## 7. 关键风险边界与开工前待确认参数

### 7.1 必须遵守的边界
- **版权与分发隔离**：大量 CurseForge / Modrinth 第三方模组采用 ARR（All Rights Reserved）协议。**切勿将自动反编译出的第三方 Mod 源码推送到公开的 GitHub 仓库或公开 GitHub Pages**。建议在本地发版机或**私有仓库**执行冷层编译，将生成的知识包随整合包客户端分发或在玩家群内部提供。
- **防上下文静默截断**：`export_artifacts.py` 必须监控总文件大小，超出目标阈值时按优先级保留（魔改与特供源码优先，外围配置与冷门 Mod 降级），并在文件末尾附带“未内嵌清单”，避免网页端静默截断导致 AI 幻觉。

### 7.2 本机参数与选择依据

- **版本**　取自 Prism 实例的 `mmc-pack.json`、整合包 `config/sdbf_version.txt` 和特供 `gradle.properties`。
- **覆写目录**　主要是 `kubejs/{server_scripts,startup_scripts,common_scripts,mixin_scripts,client_scripts,data,assets}`、`config/`、`defaultconfigs/` 和 `config/ftbquests/quests/chapters/`。另检查特供 `src/main/java/`、`src/pack/java/`、`src/main/resources/data/`。当前根目录无独立 scripts、datapacks、ftbquests 目录。
- **规模和优先项**　当前 mods 顶层有 375 个 JAR，包含库和多模组文件，不能当作精确加载模组数。根据脚本引用、阶段配方及战斗涉及的对象，优先选取 slashblade、confluence、ad_astra、thermal_expansion、nuclearcraft、twilightforest、apotheosis、cataclysm、tetra。此列表可调，未使用玩家问答频率数据。
- **运行方式**　发版机双击 `Build-AI.cmd`，或给 `Build-Pack.cmd` 追加 `--ai`。冷层与离线页可按需更新。两份仓库都已在本机，无需联网拉取。
