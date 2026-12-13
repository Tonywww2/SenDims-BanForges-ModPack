SDBF @STATUS@ / Minecraft Forge @VERSION@

1. 使用空目录解压全部内容。请安装完整 JDK 21，默认内存 2–8 GiB，可编辑 user_jvm_args.txt。
2. Windows 启动 start.bat。Linux 安装 curl 和 sha256sum 后运行 sh start.sh。
   如有多个 Java 版本，请设置 SDBF_JAVA 指向要用的 Java 可执行文件。
3. 先查看 MANUAL-MODS.txt。受限文件需按链接下载到 mods/，预览包待处理文件需从配套客户端复制。
   也可以设置 SDBF_CLIENT_MODS 指向该客户端的 mods 目录，脚本只补齐清单中缺失且校验一致的手动项。
   Windows 命令提示符示例   set "SDBF_CLIENT_MODS=D:\SDBF\minecraft\mods"
   Linux 终端示例          export SDBF_CLIENT_MODS="/srv/client/mods"
   其余模组由脚本获取 packwiz-installer 后按 CurseForge 项目和文件 ID 安装。无需填写 API 密钥。
   追加 --mods-only 可只安装并核验模组。追加 --install-only 可继续安装同版本 Forge 和运行库。
   缺件或校验不通过时不会启动。请将版本错误的文件移出 mods/，补齐缺件后重试。
   首次运行 Minecraft 后请阅读 EULA，同意后修改 eula.txt，再用同一个 start 脚本启动。
4. 白名单默认开启。控制台维护白名单后再邀请玩家。开新世界时地形和星门准备可能需要数分钟。
5. 本包启用 OfflinePass 混合登录并允许未签名聊天。离线身份没有密码验证，可能被冒用。
   仅在可信环境使用。迁移前请备份存档，核对原离线玩家的 UUID 和权限。

This pack requires a full JDK 21. Extract to an empty directory and run start.bat or sh start.sh.
See MANUAL-MODS.txt. Supply listed files in mods/ or point SDBF_CLIENT_MODS at the matching client mods folder.
The first run downloads packwiz-installer and installs pinned CurseForge files, then Forge.
Use --mods-only to install and verify mods, or --install-only to include Forge without starting the server.
Review the Minecraft EULA before accepting it and restarting.
Whitelist enabled. OfflinePass allows unsigned chat and offline names without password verification.
Use on trusted servers only. Back up existing worlds and check player UUIDs before migration.

Forge installer SHA-256  @SHA256@
packwiz-installer  @PW_URL@
SHA-256  @PW_SHA@
CC: Tweaked is distributed under the ComputerCraft Public License.
Source and license  https://github.com/cc-tweaked/CC-Tweaked/tree/mc-1.20.x
