# SDBF 服务端打包规范

在整合包根目录运行 [Build-Pack.cmd](../../Build-Pack.cmd)。选 1 打包同版本双端，选 3 单独生成服务端附件，选 4 生成本地完整服务端。原有服务端入口仍可用。[双端打包指南](../tools/server_pack/README.md)列出了版本规则、配置方法和启动验证步骤。

## CurseForge 服务端附件

- 使用 [Build-CurseForge-Server.cmd](../../Build-CurseForge-Server.cmd)，输出到 `docs/releases/server/curseforge/`。只提交与客户端主文件配套的 ZIP，按[官方教程](https://blog.curseforge.com/server-packs-tutorial/)作为 Additional File 上传。
- 发布版在通用筛选规则上叠加 [curseforge.json](../tools/server_pack/curseforge.json)。排除 YSM 模组、专属配置、HotAI 补丁及 Jade 对应选项。排除 DLC3 Tetra 压缩包和专用脚本，从 `config/dlc_manager/order.dc` 移除对应记录。保留 DLC Manager 和其他整合包内容。客户端和本地完整版继续使用原设置。
- 用 packwiz 在隔离副本查询文件指纹，复核摘要后锁定 CurseForge 项目 ID、文件 ID 和本地 SHA-256。发布附件默认不内附模组 JAR。只有 [curseforge.json](../tools/server_pack/curseforge.json) 中经确认的文件名与 SHA-256 均一致的例外可以内附。其他未匹配项必须列明，含待处理项的 ZIP 只能作为预览。
- 对限制第三方下载的版本，提供对应文件页，支持从配套客户端核验复制。首次安装由 `start.bat` 或 `start.sh` 使用 JDK 21 运行 `InstallMods.java`，调用锁定版本的 packwiz-installer 安装自动项。任何必需文件缺失或摘要不符都停止启动。附件不携带游戏代码和运行库，Forge 安装器从官方 Maven 获取并校验。

## 模组和身份验证

- 从当前 Prism 实例读取 Minecraft 和 Forge 版本，使用同版本的专用服务端运行库。以客户端已启用的 JAR 为输入，按 [mods.json](../tools/server_pack/mods.json) 的模组 ID、文件名规则及 JAR 的客户端声明筛选。额外模组只进入新包。
- 新增模组若没有明确的客户端限定，先保留并做专用服务器启动验证。排除某一版才有的故障时，采用精确文件名，便于更新后复测。每份 ZIP 配套生成包含实际文件名及原因的排除清单。
- 新包默认使用 OfflinePassForge 混合登录，开启正版验证和白名单，允许离线玩家发送未签名聊天。禁止打包账号缓存、强制离线用户名单、白名单成员、管理员和旧存档。
- 自定义内容和过滤条件见 [files.json](../tools/server_pack/files.json)。更新服务端时先核对变更清单，避免旧模组或补丁残留。

## 配置目录中的 YSM 文件夹

- 服务端打包时，不包含 `config/` 或 `configs/` 内属于 YSM（Yes Steve Model）的文件夹及其全部内容。
- 当前整合包明确排除 `config/yes_steve_model/`，包括其中的自定义模型、资源、缓存和其他子目录。
- 按目录实际归属识别 YSM 文件夹，不使用文件夹名称包含 `ysm` 的简单子串匹配，以免误排 `config/cataclysm/`。归属不确定时向用户确认。
- 打包完成后检查输出目录，确认上述 YSM 文件夹未被复制。

此规则适用于后续服务端打包，优先于历史制作报告中保留 YSM 自定义模型的旧记录。

## HotAI 补丁文件

- 同一目标类不得同时包含 `.class` 和 `.badiff`。HotAI 1.0 会分别注册两种转换器，可能把已替换的类再次应用差分，生成损坏字节码。
- 新发布或更新补丁时，若有已验证的替换 `.class`，使用该文件分发；目标服务端应先将同目标类的旧 `.class` / `.badiff` 备份到整个 `hotai/` 目录之外，再放入新文件。不要只覆盖 `.class` 而留下旧 `.badiff`。
- HotAI 首次加载通常把 `.class` 转为 `.badiff` 并移除 `.class`。维护中保留其他仍需使用的差分补丁，不要清空整个 `hotai/`。
- 打包与更新完成后，递归检查 `hotai/`，同一相对路径去掉扩展名后必须唯一；所有目标类都应只有一种补丁形式。

2026-10-24 的 `TetraFEStore` 故障已在本地重现：正常替换类为 3765 字节，再次套用旧差分得到 3754 字节，并触发 `Index 23925 out of bounds for length 3754`。详见 [HotAI 重复补丁故障记录](SDBF-FluxOfTetra-HotAI重复补丁-2026-10-24.md)。
