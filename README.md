Myriad Dimensional Forge / SenDimsBanForges

开发文档与辅助工具：[docs 索引](docs/README.md)。

## 用 Agent 查整合包

用能读取文件、运行终端命令的 Agent 打开整合包根目录，让它先读 [AGENTS.md](AGENTS.md)，再直接提问。Agent 会按问题查当前实例的脚本、配置、源码和 JAR，无需预先构建。

```text
请按 AGENTS.md 核对当前版本。第一块埃忒恩板材怎么获得？请给出游戏内操作和文件依据。
```

也可以只把 `AGENTS.md` 交给 Agent。没有本地项目时，Agent 可按需浅克隆官方仓库。排查特定存档或专服时，优先让它读取实际实例。更多例子见[调查指南](SDBF-AI-Investigation-and-QA-Guide.md)。

## 整合包打包

双击 [Build-Pack.cmd](Build-Pack.cmd) 打开打包菜单。选 1 同时生成客户端及配套服务端，输入 `pr_1212` 表示预发布版，输入 `1212` 表示正式版。详见[双端打包指南](docs/tools/server_pack/README.md)和[服务端打包规范](docs/development/SDBF-服务端打包规范.md)。

