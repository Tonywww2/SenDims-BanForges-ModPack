# KubeJS 脚本规范

- JavaScript 变量声明使用 `let`，不要使用 `const` 或 `var`。
- 函数使用 `let 名称 = (...) => { ... };`，不要使用 `function` 声明或表达式。
- 事件回调使用箭头函数。

## 脚本与 SenDims 的分工

- KubeJS 保留经常调整的配方、标签、战利品、平衡参数、文案、表现配置和简短事件入口。把状态机、跨事件结算、多步物品操作、持久化迁移和高频遍历写入现有的 `SlashBlade-SenDims` 工程。
- 脚本只调用明确的公开 API。不要反射查找类成员、调用 JDK 内部实现、动态执行代码或直接操作 Java 输入输出流。允许用固定类名绑定公开接口，使用公开工厂创建配方构造器。
- 脚本不得改写源文件、模组包、脚本或磁盘上的资源文件。资源别名通过内存中的资源生成接口提供，流的读取和关闭由 SenDims 负责。
- 可重载的规则由当前脚本加载周期创建。Java 全局状态不得持有脚本回调、世界或玩家对象。客户端类仅从客户端入口绑定。
- 引入新的 SenDims 接口时，客户端和服务端必须同时更新对应的脚本及模组包，按照下面的测试约定验证。

## 新增结构羽毛笔

为新结构添加结构羽毛笔时，必须同时完成以下三项，不能只添加配方：

1. **合成配方**：在对应阶段的 `server_scripts/recipes/sN_*.js` 中添加配方，优先调用 `server_scripts/utils.js` 的 `sqRecipe(event, structureId, material, type, stage)`。`type=0` 为地图加材料的无序配方，`type=1` 为八份材料围绕地图的有序配方。辅助函数通过 `$StructureQuill.forStructure(structureId)` 生成带目标结构的物品。
2. **结构名称**：在 `assets/kubejs/lang/zh_cn.json` 添加该结构的名称，翻译键按 `ResourceLocation.toLanguageKey("structure")` 生成，通常为 `structure.<namespace>.<path>`，例如 `structure.minecraft.end_city`。不能只添加羽毛笔物品本身的名称。
3. **JEI 展示配置**：在整合包根目录 `config/slashblade_sendims.toml` 的 `[structureQuill].creativeTabStructures` 中追加完整结构 ID，保留其他已有条目并避免重复。该列表生成预设结构羽毛笔变体，JEI 按 `targetStructure` 区分不同目标；此配置修改后需要客户端重启。

- 配方、翻译和配置必须对应同一个实际注册的结构 ID。
- 嵌套结构路径在翻译键中保留 `/`，不要替换成 `.`；例如 `sgjourney:stargate/milky_way/terra_stargate` 对应 `structure.sgjourney.stargate/milky_way/terra_stargate`。
- 完成后核对三项齐全；远程更新时同步配方脚本、语言文件和配置，语言与展示配置需要发给客户端。

## 文档与离线工具

- 设计文档、调查报告、预览素材和离线辅助脚本统一放在整合包根目录的 `docs/`，入口见 `../docs/README.md`。
- 文档放在 `docs/kubejs/` 或对应专题目录，离线工具放在 `docs/tools/`，调查缓存和临时输出放在 `docs/archive/`。

## 测试

- 不编写 GameTest、自测脚本或离线测试（例如 `docs/tools/test_*.cjs` 这类），也不为改动补测试。
- 改动后检查脚本语法、JSON 有效性和数据包引用是否都能解析，然后进游戏验证。
- 排查具体问题时可以写一次性的调查脚本，放在 `docs/archive/`，用完不接入任何流程。
