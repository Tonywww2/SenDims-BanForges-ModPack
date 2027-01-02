# 千界万锻 · 浏览器玩家助手

方案 A 的静态网页实现。使用 Vue 3、TypeScript、Vite。浏览器在 Web Worker 里检索发行版原文件或玩家主动选择的实例，调用 OpenRouter 时使用玩家自己授权的账号。没有常驻 Agent 服务、共享 API 密钥、向量库或服务器数据库。

## 直接使用

- Windows 双击同目录的 [启动助手.cmd](启动助手.cmd)，安装了 Node.js 22.12+ 且已有 `dist/` 时无须下载依赖。启动器只在本机回环地址提供静态文件。默认端口为 4173，可用环境变量 `PORT` 改动。关闭终端即可停止该次预览。
- 选择「查资料」后输入中文名、注册 ID 或类名，不登录也能搜索。结果中可查看原始路径、行号，部分简单的 KubeJS 有序合成会显示摆放图。点击材料继续查。
- 选「连接 OpenRouter」，在官方授权页登录并核对授权。返回后使用「AI 问答」。允许本站打开弹窗，保持原页打开。关闭授权窗口时可在原页取消。查看依据后可继续追问“中间那个呢”。
- 选「资料工作区 → 关联本机实例」，选择有 `config/sdbf_version.txt` 和 `kubejs` 的游戏根目录。推荐新版桌面 Chrome 或 Edge。不支持只读目录选择器时可使用兼容文件夹选择器。后者会列举整个目录，游戏目录很大时请优先用只读目录选择器。
- 选「对话设置」指定运行环境、是否只给提示以及公开资料是否逐次确认。公开版历史默认只放内存，主动开启后用本地 IndexedDB 保存。本机实例对话不写入历史库。刷新后需要重新授权并重新选择本机目录。

## 运行和部署

在整合包的 `minecraft` 根目录打开 PowerShell，依次执行以下命令。如果已在 `sendims-player-agent` 目录中，跳过第一行。

```powershell
Set-Location -LiteralPath '.\sendims-player-agent'
npm.cmd ci --ignore-scripts
npm.cmd run package
npm.cmd start
```

开发调试可运行 `npm.cmd run dev`。生产部署只需 `dist/` 下的文件，或 `sendims-static.zip`。压缩包根层是 `index.html`，可用于支持 ZIP 导入的静态托管。不要部署整个游戏目录、仓库、源代码工作目录或 `.check/`。没有部署站点时用本机地址访问，不要双击打开 HTML。若子路径部署，访问包含尾部斜杠的站点目录地址，并允许相同路径携带授权回调参数。预览服务器不需要接收上传或代理模型请求。

### Cloudflare Pages

[正式站点](https://sendims-player-agent.pages.dev/)使用 Cloudflare Pages 直接上传，项目名为 `sendims-player-agent`，生产分支为 `main`。当前未关联 GitHub 自动部署。更新时，在本目录中使用已登录的 Wrangler 运行以下命令。

```powershell
npm.cmd run package
if ($LASTEXITCODE -eq 0) {
    npm.cmd exec --yes --package=node@22.24.0 --package=wrangler@4.177.0 -- wrangler pages deploy ./dist --project-name sendims-player-agent --branch main
}
```

线上使用 HTTPS，回调和主窗口必须同源。`public/_headers` 随构建复制到站点根目录，配置禁止嵌入、隐藏来源网址和禁止猜测文件类型的响应头。不要给页面加第三方脚本、统计插件或会记录完整查询参数的访问日志。API 请求直连 OpenRouter，玩家网络需能访问该平台。

## 授权与模型

[OpenRouter OAuth PKCE](https://openrouter.ai/docs/guides/overview/auth/oauth) 使用每次新生成的 S256 challenge、随机 state、同源 BroadcastChannel 回调及 5 分钟超时。页面在回调后清除 URL 中的授权码，主窗口在内存中交换并持有密钥。预填有效期为一小时，以用户最终授权为准。断开连接仅清除当前页密钥。若要撤回远端授权，在 [OpenRouter 密钥页面](https://openrouter.ai/settings/keys) 删除对应密钥。

默认使用 [openrouter/free](https://openrouter.ai/docs/guides/routing/routers/free-router)。模型菜单从官方目录筛选支持工具、价格字段为零的 `:free` 候选。程序不启用付费回退。额度与模型可用性由提供商决定，查看[免费额度说明](https://openrouter.ai/docs/api/reference/limits)。密钥本身可能具备消费权限，切勿分享密钥、授权码或带有回调参数的网址。

每轮调查默认最多发起 7 次模型请求、调用 9 次工具，三分钟超时。只要一项用完且仍需调查，页面就会暂停并展示本轮用量。等待选择不计时。模型已给出完整回答时正常结束。

- 「批准继续调查」沿用原问题、已查资料和证据编号，从暂停处再查一轮。每次批准最多再用 7 次模型请求和 9 次工具调用，未用完的次数不累加。若同批工具尚未执行完，会从下一项继续。发送本机资料前仍需逐批确认。
- 「直接总结」只发起 1 次模型请求，根据已有证据作答，跳过尚未执行的工具。
- 「到此为止」保留调查记录和已有资料，不再发起模型请求。

模型因输出长度限制暂停时，页面保留当前回答和证据。「批准继续」每次只追加一次免费模型请求，沿用已发送的资料和当前回答，不执行被截断的工具调用，也不重新检索。续写的输出上限为 3600 个 token，再次触顶会重新询问。等待批准时暂停计时，每次批准后重新计时三分钟。选择「到此为止」可以保留当前内容，结束本次调查。

## 调查范围与数据流

- 公开资料固定到 `r_261231`。两个原文归档来自 [整合包 f4d3f6bb](https://github.com/Tonywww2/SenDims-BanForges-ModPack/tree/f4d3f6bb0f5ad68b52e1c5f059431962d6c7ea11) 和 [特供工程 6accd639](https://github.com/Tonywww2/SlashBlade-SenDims/tree/6accd6396060d6890f53912b333c297122aea160)。分别只含选定的原始脚本、数据、任务、配置、中文语言文件和自研源码。浏览器加载时核对 SHA-256，不在查询时依赖 GitHub 连通性。公开模式不能读取玩家实际 JAR、存档和服务器设置。
- 本机模式仅访问允许的 KubeJS 脚本和数据、中文语言、FTB 任务、版本文件、特供配置及顶层模组 JAR。版本与公开版不一致时不混入特供工程。相同版本也可能有本地改动，公开特供源码只作参考。工具不会执行 Java、游戏脚本、终端命令，不读取个人存档、日志、服务器列表或账号配置。
- `src/workspace.worker.ts` 与 `src/jars.ts` 负责按需检索和 ZIP 条目读取。只读指定文本类型，不执行或整包解压 JAR。单条解压大小上限 2 MB，ZIP64、加密包和嵌套依赖不处理。尚不提供 Java 反编译。物品别名和图标用于定位，动态配方、NBT、运行时注入及专服差异要另行核实。
- `src/agent.ts` 内置问答规则，向模型提供 `resolve_name`、`search`、`read_lines` 和本机模式下的 `jar_resource`。每次发问携带最多三轮已完成的 AI 对话及当前检索片段。每轮只接受本次工具返回的证据编号。引用有效不能保证模型解释正确。
- 「查资料」不发送问题或文件给模型。「AI 问答」会将问题、必要对话和节选发往 OpenRouter 及其模型提供商，可查看[数据政策](https://openrouter.ai/docs/guides/privacy/provider-logging)。本机模式在发送文件片段前始终要求确认。自动过滤无法识别所有隐私与受限内容，请拒绝不适合外发的片段。停止调查不撤回已发送的请求。
- 更新公开版本时，仅替换 `public/data/` 中可公开的同版原文 ZIP（保留仓库相对路径，无外层文件夹），同步 `src/types.ts` 中的版本、提交和 SHA-256，检查文字别名及来源链接后重新打包。不要把本机 JAR 或第三方反编译源码放入静态目录。

## 核验清单

1. 未登录时查深境证章，确认配方 ID、两个空位和五份破碎的耀魂。点中间材料对应的名称，确认改为花园火石配方。
2. 查七彩草蛉，确认可查看特供 Mixin、任务与语言文件。查第一块埃忒恩板材，确认能查看感应炉输入和提示。
3. 用独立测试账号完成官方授权，检查免费模型、调查步骤、证据跳转、取消、限流和断开。联调时不得把凭据写入代码、截图或日志。
4. 本机关联后查资料，再试用 AI。拒绝确认应停止本次调查。切回公开版应丢弃本机对话，刷新页面不应恢复密钥。
