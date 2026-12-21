SDBF @STATUS@ / Minecraft Forge @VERSION@

1. 使用空目录解压全部内容。请安装完整 JDK 21，默认内存 2–8 GiB，可编辑 user_jvm_args.txt。
2. 请确保已安装 curl。Windows 启动 start.bat，Linux 运行 sh start.sh。
   如有多个 Java 版本，请设置 SDBF_JAVA 指向要用的 Java 可执行文件。
3. 首次启动时，脚本通过 packwiz 和 Curse Maven 自动下载缺失模组，逐个校验 SHA-256。无需填写 API 密钥。
   下载失败时可按 MANUAL-MODS.txt 中的链接补齐文件。预览包中标记为 PENDING 的文件需从配套客户端复制。
   如设置 SDBF_CLIENT_MODS，脚本会优先从该目录复制清单中缺失且校验一致的 Curse Maven 项和待处理项。
   Windows 命令提示符示例   set "SDBF_CLIENT_MODS=D:\SDBF\minecraft\mods"
   Linux 终端示例          export SDBF_CLIENT_MODS="/srv/client/mods"
   追加 --mods-only 可只安装并核验模组。追加 --install-only 可继续安装同版本 Forge 和运行库。
   缺件或校验不通过时不会启动。请将版本错误的文件移出 mods/，补齐缺件后重试。
   首次运行 Minecraft 后请阅读 EULA，同意后修改 eula.txt，再用同一个 start 脚本启动。
   控制台依次显示校验、下载、Forge 安装和 Minecraft 启动。下载进度按单文件或批次内文件数显示。
   启动时每 10 秒提示当前阶段和耗时。看到 Done 或 Server ready 表示服务器已就绪。
4. 白名单默认开启。控制台维护白名单后再邀请玩家。开新世界时地形和星门准备可能需要数分钟。
5. 本包启用 OfflinePass 混合登录并允许未签名聊天。离线身份没有密码验证，可能被冒用。
   仅在可信环境使用。迁移前请备份存档，核对原离线玩家的 UUID 和权限。

This pack requires a full JDK 21. Extract to an empty directory and run start.bat or sh start.sh.
The first run installs pinned mods through packwiz and Curse Maven, checks SHA-256, then installs Forge.
For failed downloads or PENDING entries, see MANUAL-MODS.txt or point SDBF_CLIENT_MODS at the matching client mods folder.
Use --mods-only to install and verify mods, or --install-only to include Forge without starting the server.
Follow the file counts and download bars during setup. Wait for Done or Server ready before connecting.
Review the Minecraft EULA before accepting it and restarting.
Whitelist enabled. OfflinePass allows unsigned chat and offline names without password verification.
Use on trusted servers only. Back up existing worlds and check player UUIDs before migration.

Forge installer SHA-256  @SHA256@
packwiz-installer  @PW_URL@
SHA-256  @PW_SHA@
CC: Tweaked is distributed under the ComputerCraft Public License.
Source and license  https://github.com/cc-tweaked/CC-Tweaked/tree/mc-1.20.x
