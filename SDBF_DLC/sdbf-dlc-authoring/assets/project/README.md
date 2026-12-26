# {{NAME_ZH}}

《千界万锻》的扩展包，标识 `{{ID}}`，作者 {{AUTHORS}}，面向 Minecraft 1.20.1 Forge。

## 目录

| 路径 | 内容 |
| --- | --- |
| `pack/` | 打进 ZIP 的内容，目录结构与实例根目录相同 |
| `pack/metadata/pack.dc` | DLC Manager 的标识、版本、名称和兼容范围 |
| `pack/kubejs/contentpacks/{{ID}}/` | KubeLoader 内容包：脚本、数据、贴图、语言 |
| `pack/kubejs/server_scripts/{{ID}}/` | 要读写主包脚本变量的服务端脚本 |
| `docs/` | 设计、决定记录、测试清单 |

## 随包模组

没有附带第三方模组时删掉本节。

| 文件 | 模组 ID | 作者 | 许可证 | 用途 | 来源页面 |
| --- | --- | --- | --- | --- | --- |

## 检查与打包

工具在主包仓库的 `SDBF_DLC/sdbf-dlc-authoring/scripts/`，需要 Python 3.11+。

```
python <工具目录>/check_dlc.py .
python <工具目录>/build_dlc.py .
python <工具目录>/build_dlc.py . --test
```

版本号写在 `pack/metadata/pack.dc` 和 `contentpack.json`，有模组时还有 `mod/gradle.properties`，要一起改，不一致时不能打包。
