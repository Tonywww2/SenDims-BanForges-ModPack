# SDBF 服务端打包

双击整合包根目录的 [Build-Server.cmd](../../../Build-Server.cmd)。生成物在 [docs/releases/server/](../../releases/server/) 中。每次构建单独命名，不修改客户端、旧服务器或存档。

| 输出文件 | 用途 |
| --- | --- |
| `.zip` | 解压到独立目录，根目录已有启动脚本和 Forge 运行库 |
| `.md` | 审核这次实际排除的模组、理由和服务端额外模组 |
| `.json` | 比对版本、完整 JAR 清单、各文件与 ZIP 的 SHA-256，以及可选的启动测试结果 |

## 生成 CurseForge Server Pack

双击 [Build-CurseForge-Server.cmd](../../../Build-CurseForge-Server.cmd)，或在根目录运行 `.\Build-Server.cmd --curseforge`。在 [curseforge 输出目录](../../releases/server/curseforge/) 中选择 `SDBF-ServerPack-*.zip`。同名的 Markdown、JSON 清单留作本地核对。

1. 使用当前 Prism 实例的 Minecraft 和 Forge 版本。确认 Forge 安装器来自[官方发布页](https://files.minecraftforge.net/net/minecraftforge/forge/index_1.20.1.html)。构建时读取本机安装器的 SHA-256，将校验值和官方 Maven 下载地址写入两个启动脚本。
2. 发布版沿用通用模组规则，额外应用 [curseforge.json](curseforge.json)。YSM 不进入附件，DLC3 Tetra 的内容和对应启用记录也会被过滤。新主包应与这些选择和服务端模组版本一致。构建过程不修改客户端。
3. ZIP 包含服务端配置、启动脚本和 `server-pack/` 下的 packwiz 索引。安装时需要完整的 JDK 21、curl 和网络，Windows 还需 PowerShell，Linux 需 sha256sum 或 shasum。Windows 运行 `start.bat`，Linux 运行 `sh start.sh`。追加 `--mods-only` 只安装并校验模组，`--install-only` 还安装 Forge。启动或安装阶段均不需要服主填写 CurseForge API 密钥。
4. 按[官方服务端打包教程](https://blog.curseforge.com/server-packs-tutorial/)在 Authors Console 的 Files 页打开匹配的主包版本，选择 **Upload Additional File** 并上传这份 ZIP。注意核对平台收录情况和模组分发条件，详见[审核规则](https://support.curseforge.com/support/solutions/articles/9000197279)。脚本不接触发布账号，也不会上传文件。

### 自动匹配及安装

1. 从当前启用的文件和服务端额外模组计算 SHA-256。命中缓存就复用已验证的项目和文件 ID。其余文件复制到隔离目录，经 [packwiz curseforge detect](https://github.com/packwiz/packwiz/blob/main/curseforge/detect.go) 按指纹识别，再核对文件摘要。**请勿直接在实例中执行 detect，它会删除匹配的 JAR。** 构建机默认获取已锁定的 Windows x64 工具。若 GitHub 构建产物到期，可通过环境变量 `SDBF_PACKWIZ` 指定本机可信的 [packwiz](https://packwiz.infra.link/installation/) 可执行文件。
2. 首次匹配时用 [packwiz-installer](https://packwiz.infra.link/tutorials/installing/packwiz-installer/) 试下载并校验，识别不允许自动分发的文件。首次构建会下载约一整套模组，下载的测试副本用完即清理。匹配结果缓存在 `.cache/server-pack/curseforge-lock.json`。常规构建只重查未匹配和内容变化的文件。发布前可用 `--refresh` 联网重新验证所有非内附文件。网络错误会中止验证。
3. 仅允许 [curseforge.json](curseforge.json) 的 `approved_jars` 中文件名与 SHA-256 均匹配的例外原样进入 ZIP。更新例外版本需重新确认。其他无匹配文件列入同名报告，输出仅在 `curseforge/pending/`，文件名以 `PREVIEW-` 开头，退出码非零。等文件发布或主包中已移除对应内容后，重新联网打包。请勿上传预览包。
4. 解压到空目录。安装脚本按锁定的项目和文件 ID 获取自动项，并对全部模组执行 SHA-256 校验。手动项见 `MANUAL-MODS.txt`，从对应官方文件页下载到 `mods/` 或设置 `SDBF_CLIENT_MODS` 指向配套客户端的 mods 目录。这个目录也可以在本地测试时补齐预览包中的待处理文件。脚本仅复制指定文件，校验失败或缺件将停止启动。已齐全的后续启动会跳过模组下载。迁移版本时请使用新的空目录，避免混入旧模组。
5. `server-pack/mods.lock` 每行依次记录 SHA-256、安装方式、目标文件名、项目 ID、文件 ID 和手动下载地址，使用竖线分隔。`server-pack/pack.toml` 和索引只包含可自动安装的文件。服主的安装器版本与摘要固定在 `InstallMods.java`。请保留这些文件。

可先运行 `.\Build-CurseForge-Server.cmd --offline --plan` 离线预览。未缓存的文件会列为待处理。添加 `--test` 时需要已接受的 EULA 文件和本地同版本 Forge 运行库。测试会从本机源文件补齐临时目录中的模组，运行启动脚本的校验步骤并启动临时服。新机器首次下载可在空目录使用 `--install-only` 检查。

## 维护模组

编辑 [mods.json](mods.json)。保存为 UTF-8，JSON 最后一项后不加逗号。

- `exclude_ids` 用 Forge 模组 ID 作为键，原因作为值。适合长期排除。一个 JAR 提供多个 ID 时，命中任一 ID 就排除整个 JAR。
- `exclude_files` 按文件名匹配，支持 `*` 和 `?`。只针对特定版本的故障就写完整文件名。例如当前 Lightspeed 2.0.16 在专用端触发 `BitSetVoxelStorageAccess` 非法加载，升级后会再次进入测试范围。
- `extra_mods` 中的下载项需要提供 ID、文件名、适用的 Minecraft 版本、HTTPS 直链、SHA-256 和来源页。更新时一起改动文件名、链接和校验值。下载缓存在 `.cache/server-pack/downloads/`。缓存校验失败时会停止打包。
- 本地额外模组直接放入 [extra-mods/](extra-mods/) 第一层。请勿同时配置相同的下载项。要替换同 ID 的客户端版本，使用精确文件名排除旧版，再加入不同文件名的服务端版本。
- 只读取客户端 `mods/` 第一层的 `.jar`。JAR 声明 `clientSideOnly=true` 时自动排除。没有明确依据的模组默认保留，未提供顶层 `mods.toml` 的加载组件单独列出。重复 ID、重复文件路径、显式排除了其他模组的强制服务端依赖都会中止构建。嵌套模组和完整版本依赖以 Forge 启动验证为准。

## 维护配置与补丁

[files.json](files.json) 中的 `required` 和 `optional` 指定从当前整合包根目录读取的内容。需要新增根目录时只添加实际用于运行服务端的项目。`exclude_paths` 用正斜杠书写相对路径，通配符可以跨越目录层级。`exclude_dirs` 和 `exclude_names` 按单个目录名和文件名过滤。

保留任务、配方、DLC、默认配置和适用的 HotAI 补丁。排除 Probe、备份、临时目录、客户端地图数据、OfflinePass 身份缓存及模型目录。YSM 目录名在 `config` 和 `configs` 下按整段匹配，保留 `cataclysm`。同一目标的 `.class` 与 `.badiff` 重复时构建失败。详见[服务端打包规范](../../development/SDBF-服务端打包规范.md)。

发布前检查自定义脚本和配置里的私有内容。过滤器不能识别任意字段中的密钥。不要把服务器运行时生成的配置整个反向复制进打包模板。

## 本地构建和验证

依赖 Python 3.11 及以上和 Java 21。可用环境变量 `SDBF_JAVA` 指向 Java 可执行文件。工具从上一级的 `mmc-pack.json` 读取版本。当前支持 Minecraft 1.20.1、Forge 47 系列。更换 Forge 后请先使用 Prism 启动对应版本，确保本机已有安装器。首次构建需要联网安装运行库并获取额外模组，以后可复用 `.cache/server-pack/`。旧服务端目录不参与日常构建。

在整合包根目录的 PowerShell 中执行以下命令。只预览时不生成 ZIP，首次运行仍可能准备缓存。

```powershell
.\Build-Server.cmd --plan
.\Build-Server.cmd --offline
.\Build-Server.cmd --offline --test 'C:\Users\Tony\Documents\EX\#MC\SDBF_Server\eula.txt'
```

普通打包会重新读取 ZIP，逐文件核对 SHA-256。更新模组后建议加 `--test`，并提供自己已经接受的 `eula.txt`。测试从该 ZIP 解压到临时目录，只监听 127.0.0.1 的随机游戏端口，关闭查询和 RCON，等待就绪后发送 `list`、`stop`。最长等待启动 12 分钟，关服 5 分钟。启动测试失败不发布此次 ZIP。日志在 `.cache/server-pack/`，测试世界会清理。`--offline` 只控制打包阶段的下载，测试服及模组仍按自身设置运行。

## 部署和混合登录

1. 新包解压到空目录。使用 Java 21，默认内存 2–8 GiB，见 [user_jvm_args.txt](user_jvm_args.txt)。本地完整版使用 `run.bat` 或 `sh run.sh`，CurseForge 版使用 `start.bat` 或 `sh start.sh`。首次启动按 Minecraft 提示阅读并接受 EULA。发行包不携带 EULA 或旧玩家名单。
2. [server.properties](server.properties) 保留困难、空岛世界、端口 25565 和白名单。首次部署需在控制台维护白名单。升级已有服务器前，先备份存档、名单和配置，核查 UUID。使用原离线身份游玩的正版玩家改用正版 UUID 后，背包、进度和权限可能需要迁移。不要直接用新包覆盖正在运行的目录。
3. 本包额外安装 [OfflinePassForge 0.1.0](https://www.curseforge.com/minecraft/mc-mods/offlinepassforge/files/8274553)，只需服务端安装。`online-mode=true` 保留正版验证，`enforce-secure-profile=false` 允许未签名聊天。默认不添加强制离线名。请分别用正版账号、允许加入的离线名验证进服、聊天和任务同步。
4. [作者说明](https://www.curseforge.com/minecraft/mc-mods/offlinepassforge)指出，离线用户名没有密码或所有权验证。知道某个允许登录的离线名的人可能冒用该身份。请仅在可信环境使用，避免给离线身份授予管理权限。
