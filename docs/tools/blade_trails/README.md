# SDBF 刀轨迹和新月刀光

**后续修复**　[连续刀光修复包](single-ribbon/README.md)已单独构建，尚未覆盖实例。下文描述原先的镂空版。构建修复版时请使用修复包内的完整补丁。

[19 种轮廓对照](TrailContours.png)展示 20 把刀完全展开时的新月几何形状，便于先比较同为钢系的毁灭刃和胁差。图中统一了朝向，省略贴图、渐隐、光影和实际动作。

## 调整一把刀

编辑 [sdbf_blade_trails.json](../../../config/sdbf_blade_trails.json)，按原刀的 `namespace:path` 查找。整数表示连续挥动时每 4 tick 的目标采样间隔数。完整重启客户端后生效。增加到 24 会让轻刀更流畅，降到 6 会让重刀呈现折面。

| 密度 | 当前数量 | 轨迹 | 新月 |
| --- | ---: | --- | --- |
| 6–9 | 25 | 沿实采点走折线，保留折角 | 9–14 段 |
| 10–18 | 100 | 逐渐从折线过渡到平滑曲线 | 15–27 段 |
| 19–24 | 60 | Catmull–Rom 插值 | 29–36 段 |

采样间隔为 `4 / 密度` tick。实际点数受帧率、挥动时间和留存时间影响。两次固定采样之间仍更新最前端，停顿时固定最后一点。短暂停顿可续接，入鞘、切刀和断帧会分段。单条轨迹的所有片段共用 56 个横截面的上限，远处减少补点。新月段数为 `round(9 + 1.5 × (密度 − 6))`。

每个模板同时改变内缘轮廓和贴图镂空，部分模板还会改变离体新月的外缘。贴图在后台生成，生成完成前沿用共用纹理。刀身上的外缘始终跟随刀尖。刀 ID 的固定种子决定轮廓变化的频率和相位。普通 Tetra 刀和电刀按继承的原刀查表。初期刀的范围、原有专属斩击、SA 时间轴和伤害逻辑保持原样。

没有配置的刀按风格、原刀表的 `trail` 刃长覆盖比例和 ID 推算。配置缺失时全部使用推算值，单项越界或类型错误时仅该项回退。新增配置不会自行启用原本未纳入特效表的刀。

## 后续构建

整合包使用已更新的 `mods/slashblade_sendims-1.1.10.jar`，独立源码仓库需要合入 [SenDims-blade-trails.patch](SenDims-blade-trails.patch)。直接用原仓库构建覆盖实例会丢失本次效果。补丁只涉及 `client/bladevfx` 下的 5 个 Java 文件。请先保留仓库里现有的未跟踪特效源文件。在整合包的 `minecraft` 目录打开 PowerShell，给出独立仓库路径后执行以下命令。

```powershell
$repo = 'C:\Users\Tony\Documents\EX\ForgeDev\SlashBlade-SenDims'
$patch = (Resolve-Path -LiteralPath '.\docs\tools\blade_trails\SenDims-blade-trails.patch').Path
git -C $repo apply --check --whitespace=error $patch
if ($LASTEXITCODE -eq 0) { git -C $repo apply $patch }
```

在独立仓库中按原流程运行 `gradlew.bat build`。配置文件随整合包分发。当前安装只更新客户端特效类，保留原有模组版本和网络协议。

## 游戏内复核

- 用同属钢系的毁灭刃（6）和胁差（22）做相同连段，对比折角和刀尖跟随。
- 用速风（24）、月隐（23）、炎龙刀（7）、雷霆（11）观察收尾、内缘和刻线。分别检查第一人称与第三人称，开启 Photon 时检查深色主体和阴影。
- 挥动中短暂停顿、收刀、切刀，确认停顿可续接，入鞘和换刀不跨段。对比继承同名刀的普通 Tetra 刀和电刀。
- 实测前等待贴图生成和 JEI 加载结束。新版本尚未取得游戏内帧时数据。
