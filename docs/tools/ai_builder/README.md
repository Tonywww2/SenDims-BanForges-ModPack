# 千界万锻问答包

给能联网的网页 AI 发送[固定链接](https://raw.githubusercontent.com/Tonywww2/SenDims-BanForges-ModPack/main/SENDIMS_CHAT_PACK.md)和问题即可。无法读取链接时，下载同版问答包并上传。文首有版本和调查规则，文件末尾应能找到单独一行 `## [END SNAPSHOT]`。若平台截断了内容，按[分章目录](../../ai/INDEX.md)核对对应源码。

具备终端的助手使用根目录 [AGENTS.md](../../../AGENTS.md)。规则维护在其中的 `QA:BEGIN` 与 `QA:END` 标记之间。生成器和离线页复用这段规则，修改规则后需重新生成。

## 本机发版

在整合包根目录双击 [Build-AI.cmd](../../../Build-AI.cmd)。Windows 以外使用 Python 3.11+，无需安装 Python 包。下面是各个入口，命令从整合包根目录运行。

| 命令 | 用途 |
| --- | --- |
| `python docs/tools/ai_builder/export_artifacts.py` | 日常一键构建，先检查已启用的冷层，更新热层和聊天包。已生成过的离线页也会更新 |
| `Build-AI.cmd --cold off` | 本次只重建热层和聊天包，仍可使用同哈希的现有源码。适合没有 Java 的电脑 |
| `Build-AI.cmd --cold core --slicer` | 初始化配置中的核心模组和离线页 |
| `Build-AI.cmd --cold all --slicer` | 首次全量构建，后续仅处理新内容 |
| `Build-AI.cmd --rehash` | 忽略文件状态缓存，重算全部顶层 JAR 的 SHA-256 |
| `Build-Pack.cmd both -v r_261231 --ai` | 示例发版命令。将版本换成实际发布版本，打包校验通过后按新版本号构建私有问答包，核对所有 JAR 哈希。省略 `--ai` 保持原流程 |

新工作区首次默认只做热层。`--cold core` 或 `--cold all` 成功后，范围保存在 `.ai_build_cache/mode`。需要加快首次构建时，可先用 `python docs/tools/ai_builder/decompile_mods.py --all --jobs 3`，再运行 `Build-AI.cmd --slicer`。每个并发 Java 进程最多使用约 2.3 GiB 堆。若某个 JAR 失败，检查该哈希目录的 `build.log` 和 `partial.json`，修正后重试。只有 `index.json` 中哈希与当前文件一致的完整条目可用。单独运行 `--all --verify-sources` 可逐文件核对源码是否缺失，耗时高于日常构建。

本地源码查找顺序为 `--sendims 路径`、环境变量 `SENDIMS_SRC`、[config.toml](config.toml) 中的 `sendims`、整合包同级目录、用户文档下的开发目录及 `.ai_cache/SlashBlade-SenDims`。无本地副本时自动浅克隆特供仓库。不会切换已有工作树或自动拉取远端修改。发版机应检出匹配版本。整合包本身由脚本所在仓库提供，缺少时 Agent 按根目录说明获取。无需构建 Gradle。

## 冷层依赖

当前使用本机 Forge 1.20.1 工具缓存。Java 优先使用 `JAVA_HOME/bin`，也可配置到具体的 Java 17+ 可执行文件。映射与工具必须来自可信来源。脚本不加载模组代码，不运行游戏。

| 配置项 | 留空时的查找方式 |
| --- | --- |
| `tiny_classpath` | Gradle 模块缓存中的 Tiny Remapper 0.12.3、mapping-io 0.8.0 和 ASM 9.9 的 asm、commons、tree、util、analysis。也可指定完整 classpath，Windows 用分号连接各个 JAR，Linux 用冒号 |
| `mappings` | Gradle 的 `caches/fabric-loom/1.20.1/*/mappings-srg.tiny`。使用含 `srg` 和 Mojmap `named` 命名空间的 Tiny v2 文件。切换 MC 或映射方案时请显式指定匹配的文件 |
| `game_srg` | PrismLauncher 的 `libraries/net/minecraft/client/1.20.1-*/client-*-srg.jar`，用于解析继承关系 |
| `vineflower` | Gradle 模块缓存中的 Vineflower 1.11.2。错误类可用校验过的本机 `.ai_build_cache/cfr-0.152.jar` 回退。仍失败时尝试关闭泛型推断，并优先使用缓存中的 Vineflower 1.12.0 |

日常用文件大小、纳秒修改时间、创建或状态时间和文件标识复用 SHA-256。JAR 内容变化时按新哈希构建，工具和映射版本变化也会使旧缓存失效。若换包时保留了相同大小和时间戳，用 `--rehash`。顶层 JAR 中的嵌套依赖仅记入清单，批量反编译排除表现层、网络样板、部分内嵌引擎和音频库。10 个不含保留类的 JAR 也能正常命中缓存。反射和 Mixin 字符串里的 SRG 名称保留原值。只将可唯一确定的剩余代码标识符映射到 Mojmap。

单类复核可用以下命令，跳过批量裁剪。反编译结果是静态近似，关键分支还可用 `javap -p -c` 核实。

```sh
python -X utf8 docs/tools/ai_builder/decompile_mods.py --mod confluence --class org.confluence.mod.common.entity.animal.PrismaticLacewing
```

## 查证和容量

- `.ai_build_cache/snapshot.json` 记录实例版本、两份工作树的基准提交、统计与警告。提交号不含未提交改动。非标准数据 JSON 按原文保留，不假设已加载。
- `dictionary.tsv` 保留中英文、候选 ID、翻译键、来源。翻译键未必对应注册对象。`mods.json` 和 `repositories.tsv` 可查 JAR 名、版本、哈希、嵌套包与源码线索。项目问题页仅作检索提示。
- `mixins.tsv` 关联目标类、特供源码路径、安装清单分组和注入方法。扫描覆盖 `main` 与 `pack`。通配符导入可能只解析到简单类名。运行时启用情况还要看插件、版本、侧别和日志。
- `hot.jsonl` 每行一条记录，包含脚本、配方、任务、数据、选定配置及去除导入和注释的特供逻辑源码。配方保留图案空格、NBT、回调和移除规则。FTB 任务保留前置、检测与条件。原始 SNBT 仍是完整依据。
- 单文件按 UTF-8 字节计量，默认上限 400 KiB，可用 `--max-kib` 调整。优先保留删除与替换、阶段脚本和任务检测。按完整记录取舍。未嵌入的文件和数量见文末及 `.ai_build_cache/omitted.json`。体积预算不能保证某个模型一定读完，需复核结束标记。
- 双击 `dist/slicer/index.html`，搜中文名、ID、任务 ID 或 Java 类名，核对勾选项后复制。大脚本可能只提供匹配行上下文，第三方类展开时从 `src/` 加载全文。离线页的第三方搜索范围是类名和路径，按方法正文搜索请让 Agent 在当前哈希的 `src/` 中用 `rg`。浏览器限制剪贴板时页面会选中待复制文本。

## 分发

每次构建同时生成仓库根目录的 `SENDIMS_CHAT_PACK.md` 和 `docs/ai/INDEX.md`。公开版从热层直接组装，强制排除所有第三方反编译类，不受 `embed_classes` 影响。目录链接指向两个公开仓库的源文件。核实版本后，将这两个文件随整合包更新一起提交、推送到 `main`，固定链接随之更新。构建本身不会自动推送。

`.ai_cache/`、`.ai_build_cache/` 和 `dist/` 已加入 Git 忽略规则，发布脚本不把这些目录写入 ZIP。私有版 `dist/SENDIMS_CHAT_PACK.md` 在命中时包含 `PrismaticLacewing` 反编译类，以核对召唤条件。仅在授权范围内使用，不要用它覆盖根目录公开版。不要公开托管源码缓存、离线页或含第三方代码的聊天包。生成器不调用在线模型。
