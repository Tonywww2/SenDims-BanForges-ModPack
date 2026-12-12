# 连续刀光修复包

适用于当前 SDBF 实例的 SlashBlade SenDims 1.1.10。此目录只存放待安装的文件，游戏不会自动加载这里的模组。

## 安装

保存并退出游戏，将原有的同名 JAR 备份到 `mods` 目录以外，再用 [slashblade_sendims-1.1.10.jar](slashblade_sendims-1.1.10.jar) 覆盖实例 `mods` 下的文件。保留现有的 [逐刀采样配置](../../../../config/sdbf_blade_trails.json)，完整重启客户端。不要同时加载两个版本。

## 画面变化

上一版同时挖空主体和亮芯，还在镂空边缘加亮，容易沿着挥动方向出现两条细线。修复版让主体与亮芯共用网格，增强中段覆盖，把长槽改成间断的浅纹。19 种轮廓、185 把刀的采样配置和所有战斗数值不变。

178 把刀保持一条连续的主刀光。其余 7 把也保留连续外刃，仅在内侧局部降低亮度和不透明度。

| 刀 | 局部效果 | 原刀 ID |
| --- | --- | --- |
| 两版阎魔刀、次元之刃「伪」 | 两端合拢的细窄裂隙 | `slashblade:yamato`、`last_smith:yamato_neo`、`pseudoedge_break_dawn:dimension` |
| 黑刀、赫刀「魂灵影」 | 内侧柔和的弧形残影 | `sjap_adder:black_soul`、`slashblade:red_blade_black_soul` |
| 虹月、晶光刃 | 两段斜向折光 | `sjap_adder:rainbow_slash`、`slashblade_sendims:cf_phasesaber` |

## 复核与构建

游戏内尚未验证。可用胁差和毁灭刃比较两种采样密度，再用阎魔刀和虹月检查局部分层。随刀轨迹和离体新月都应保留完整主刃。

[SenDims-continuous-trails.patch](SenDims-continuous-trails.patch) 已包含上轮采样和轮廓改动。请在保留现有特效源码的 SlashBlade-SenDims 原始工作区直接应用这份完整补丁，无需再叠加上一版补丁。已在原工作区通过 `git apply --check --whitespace=error`。

修复包相对当前实例只更新 5 个客户端类。两个 JAR 同名，可用 SHA-256 区分。

| 版本 | SHA-256 |
| --- | --- |
| 修复版 | `40340328c82e9eddbad1654023240b1c8840cbb80d77267b9c13c6c1bcba6e9d` |
| 上一版 | `bc48ec7449c44e80747a8708f27146c3bdff7fb5482eb9ad51aa827542e0f7d8` |
