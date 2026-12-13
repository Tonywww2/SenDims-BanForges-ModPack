# SDBF 服务端打包

双击整合包根目录的 [Build-Server.cmd](../../../Build-Server.cmd)。生成物在 [docs/releases/server/](../../releases/server/) 中。每次构建单独命名，不修改客户端、旧服务器或存档。

| 输出文件 | 用途 |
| --- | --- |
| `.zip` | 解压到独立目录，根目录已有启动脚本和 Forge 运行库 |
| `.md` | 审核这次实际排除的模组、理由和服务端额外模组 |
| `.json` | 比对版本、完整 JAR 清单、各文件与 ZIP 的 SHA-256，以及可选的启动测试结果 |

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

普通打包会重新读取 ZIP，逐文件核对 SHA-256。更新模组后建议加 `--test`，并提供自己已经接受的 `eula.txt`。测试从该 ZIP 解压到临时目录，只监听 127.0.0.1 的随机游戏端口，关闭查询和 RCON，等待就绪后发送 `list`、`stop`。最长等待启动 12 分钟，关服 3 分钟。启动测试失败不发布此次 ZIP。日志在 `.cache/server-pack/`，测试世界会清理。`--offline` 只控制打包阶段的下载，测试服及模组仍按自身设置运行。

## 部署和混合登录

1. 新包解压到空目录。使用 Java 21，默认内存 2–8 GiB，见 [user_jvm_args.txt](user_jvm_args.txt)。Windows 运行 `run.bat`，Linux 运行 `sh run.sh`。首次启动按 Minecraft 提示阅读并接受 EULA。发行包不携带 EULA 或旧玩家名单。
2. [server.properties](server.properties) 保留困难、空岛世界、端口 25565 和白名单。首次部署需在控制台维护白名单。升级已有服务器前，先备份存档、名单和配置，核查 UUID。使用原离线身份游玩的正版玩家改用正版 UUID 后，背包、进度和权限可能需要迁移。不要直接用新包覆盖正在运行的目录。
3. 本包额外安装 [OfflinePassForge 0.1.0](https://www.curseforge.com/minecraft/mc-mods/offlinepassforge/files/8274553)，只需服务端安装。`online-mode=true` 保留正版验证，`enforce-secure-profile=false` 允许未签名聊天。默认不添加强制离线名。请分别用正版账号、允许加入的离线名验证进服、聊天和任务同步。
4. [作者说明](https://www.curseforge.com/minecraft/mc-mods/offlinepassforge)指出，离线用户名没有密码或所有权验证。知道某个允许登录的离线名的人可能冒用该身份。请仅在可信环境使用，避免给离线身份授予管理权限。
