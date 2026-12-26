# 包结构与 DLC Manager

规则按 DLC Manager 4.0.3 的代码核对。

## 目录

```
<工程>/
├── pack/                                打进 ZIP，结构与实例根目录相同
│   ├── metadata/pack.dc                 标识、版本、名称、兼容范围（不会装进实例）
│   ├── metadata/icon.png                图标，可选
│   ├── kubejs/contentpacks/<id>/        内容包
│   ├── kubejs/server_scripts/<id>/      要用主包脚本变量的代码，可选
│   ├── config/ftbquests/quests/chapters/<id>.snbt   任务章节，可选
│   └── mods/                            附带的第三方模组，可选
├── mod/                                 Forge 子工程，可选
├── tools/                               生成数据的脚本，可选
├── docs/                                设计文档、测试清单
└── dist/                                打包结果，不进版本库
```

工程放在实例根目录下最方便，工具能自动找到实例。主包仓库里用 `.git/info/exclude` 忽略它，不要改主包的 `.gitignore`。

ZIP 里 `metadata/`、`kubejs/` 等直接放在最外层。多包一层文件夹也能识别，但没有必要。

## pack.dc

写法和 TOML 相同，下表没有列出的字段会被忽略。

| 段 | 字段 | 规则 |
| --- | --- | --- |
| `[basic]` | `identifier` | 必填，唯一。安装记录和卸载都靠它，发布后不改。与内容包 id、模组 id、命名空间用同一个 |
| | `version` | 必填。数字用点分开，后面可接 `-` 或 `+` 加后缀，如 `1.2.0`、`1.2.0-beta1`。写成 `v1.0` 整个包都读不出来 |
| | `author` | 字符串或数组 |
| | `platform` | `universal`（默认）、`client`、`server` |
| | `gameVersion`、`modLoader` | 各写一个带引号的值，要与实例完全一致。不写就不检查 |
| `[modpack]` | `modpack` | 允许的整合包标识，写 `["sdbf"]` |
| | `base`、`dlc` | 允许的整合包版本，与 `SDBF_DLC/info/version.dc` 比较，可写 `1.2.0`、`1.2.x`、`1.0~2.0`。主包没有随版本更新那个文件时不要写 |
| `[DisplayName]`、`[description]` | `zh_cn`、`en_us` | 没有当前语言时显示 `en_us`。简介按 Markdown 显示 |
| `[links]` | `homepage`、`issue`、`sponsor` | 管理器里的按钮 |
| `[dependencies]` | 任意键 = 数组 | 实例根目录下的路径，可用 `*`。找不到就不让安装 |
| `[conflicts]` | 任意键 = 数组 | 实例根目录下的路径，可用 `*`。安装时移走匹配的文件，卸载时放回 |

- `[modpack]` 的数组写在一行里。换行书写会被读成「不限制」，不报错。
- 依赖另一个扩展包时，在 `[dependencies]` 写它一定会装进去的文件，例如 `need = ["kubejs/contentpacks/other_id/contentpack.json"]`。

版本号同时写在 `pack.dc`、`contentpack.json` 和 `mod/gradle.properties`，作者也是。`check_dlc.py` 会比对。

## 安装时发生什么

- 可选列表来自 `SDBF_DLC/pack/*.zip`。`config/dlc_manager/order.dc` 只记录顺序，不决定是否启用。
- 安装就是把 `metadata/` 以外的文件复制进实例，之后要重启。
- 实例里已有同名文件时，旧文件先移到 `SDBF_DLC/tmp/pack/<id>/`，卸载时放回。
- 安装清单在 `SDBF_DLC/tmp/pack/<id>/meta.dc`。卸载按清单里的文件名删除，玩家改过的配置也会一起删掉。
- 每次启动按 `pack.dc` 核对整合包、平台、游戏版本、加载器和版本范围，任何一项不符就自动卸载。
- 同一版本已装上时界面只有「卸载」，没有「替换」。重装同版本要先卸载。
- 不允许安装的路径：`config/dlc_manager/`、`SDBF_DLC/tmp/`、`SDBF_DLC/update/`、`SDBF_DLC/info/version.dc`、`SDBF_DLC/info/notice.dc`。
- 会跳过的 jar：文件名以 `DLC-Manager-`、`architectury-`、`kotlinforforge-`、`fabric-language-kotlin-`、`malilib-`、`mafglib-` 开头的。
- 装好以后不要给 `mods/` 里的 jar 改名，否则卸载时删不掉。

由此得出两条做法：

- 会被玩家修改的设置不要放进 `config/` 整份安装，默认值写在代码里，由模组首次启动时生成。
- 不要靠同名文件替换主包的脚本和配置。主包更新后，扩展包里的旧副本会把新内容盖回去。

## 附带第三方模组

1. 只附带主包没有、又确实需要的模组。先在 `mods/` 里按模组 ID 查一遍。
2. 不附带主包已有模组的其他版本，两个版本同时存在时游戏无法启动。
3. 确认许可证允许再分发。LGPL、AGPL 等要求同时给出源码或获取方式，在 README 和发布页写明每个模组的作者、许可证和来源页面。没有许可的先取得作者同意，或改用下面的 CurseForge 格式。
4. `check_dlc.py` 会报告重复的模组 ID 和缺少的强制依赖。

### CurseForge 格式

不想把第三方 jar 放进 ZIP 时，在 `pack/` 里加 `manifest.json`，写出项目与文件 ID：

```json
{ "files": [{ "projectID": 123456, "fileID": 7654321 }] }
```

`build_dlc.py` 会把清单放在 ZIP 根目录，其余文件放进 `overrides/`。DLC Manager 安装时按 ID 下载到 `mods/`，玩家需要联网。这条按代码核对过，还没有在游戏里装过，首次使用先单独试一遍。
