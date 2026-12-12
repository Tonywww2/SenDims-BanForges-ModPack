# 单人新区和预生成复测

[实测结果](../../../development/SDBF-worldgen-speed-2026-12-11.md) · [汇总数据](../../../development/worldgen-speed-2026-12-11/summary.csv)

## 采集条件

只在隔离、离线、可丢弃的测试副本中使用示例。服务端探针会更改第一位玩家的阶段、切换指定测试玩家的模式、传送和生成区块。客户端探针会关闭界面及按指令退出客户端。正式实例不加载这两个文件。分析器只读取采集结果，不启动客户端。

1. 从同一备份分别还原三次，确认测试区及周围相邻区域文件在备份中不存在。固定所有模组、光影、选项、缓存、JVM、工作线程等输入。按开、关、开设置密度编译。若要排除初始化读写竞争，各组应使用相同处理。每次单独启动，测试账号为 `SDBFMemory`。
2. 将两个 `*_probe.js.example` 分别复制为副本中 `kubejs/server_scripts/zz_speed.js` 和 `kubejs/client_scripts/zz_speed.js`。以原子替换方式写入副本根目录的 `mem-ctl.json`，如 `{"action":"home","x":2062,"y":308,"z":16}`。在加载世界前设好 home。待 JEI 启动完成、玩家到达、客户端已有 50 个以上区块后，再等 18 秒。
3. 按表依次发出指令。每个阶段读取的数据必须带有相同 action。探索到位后额外观察 5 秒，随后按表等待。预生成检查计划数和完成数。若缺失 `flags.done`、存档失败、区块数量不符，丢弃该轮。退出前导出 JFR，再向副本发送 stop 并等待保存完成。

| action | x, y, z | 结束条件 | 结束后额外等待 |
| --- | --- | --- | --- |
| far | 4128, 210, 1024 | 客户端中心 17 × 17 满，flags.done | 5 + 10 秒 |
| route | 5152, 210, 1024 | 32 步均完成且终点 flags.done | 5 + 8 秒 |
| far2 | -4096, 210, 4096 | 同 far | 5 + 15 秒 |
| batch | -4096, 210, 4096 | Chunky 在 16384, 16384 完成 1,089 个区块 | 10 秒 |

## 离线分析

从本目录运行。Python 3.11+，地形核对使用项目中 `analyze_worlds.py` 的依赖。Java 工具使用 JDK 21。每个采集目录需要下列输入。

- `data.jsonl` 每行对应一次轮询，间隔约 230 ms。键 now 为 Unix 秒，procsec 为游戏 Java 进程累计用户态和内核态 CPU 秒，cpu 为全机使用百分比，free 为可用物理内存字节数。server、client 分别保存 `mem-server.json`、`mem-client.json` 的对象，尚未写出时用空对象。相同探针数据可跨多次轮询。
- `gc.log` 同时带绝对时间和 JVM uptime，`game.log` 是退出后的 latest.log，`vm.csv` 至少包含 millis、used 两列，分别为 Unix 毫秒与堆已用字节数。
- 可选的 `all.tsv` 来自 JFR 的分配样本，必须覆盖测量窗口。下列命令中 `$run` 指向一轮原始采集目录，`$out` 是新建的空白编译目录。窗口 CSV 无表头，每行依次为阶段、开始毫秒、结束毫秒，按左闭右开处理。分配类别可以重叠。

```powershell
javac -encoding UTF-8 -d $out ../ReadSamples.java SpeedCpu.java BallSample.java
java -cp $out ReadSamples "$run/jfrend.jfr" "$run/all.tsv"
python -B -X utf8 speed.py $run --windows "$run/windows.csv"
java -cp $out SpeedCpu "$run/jfrend.jfr" "$run/windows.csv" "$run/cpu.csv"
java -cp $out BallSample "$run/jfrend.jfr" "$run/windows.csv"
python -B -X utf8 worlds.py $onSave $offSave $repeatSave --logs $onLog $offLog $repeatLog
```

`worlds.py` 需要三份已关闭的世界目录和可选的三个 game.log。对齐每个区段同一坐标的实际状态，忽略调色板顺序。以 `_off_only` 结尾的计数指两次开启结果相同、关闭组与之不同的坐标，无法凭此断定因果。每种基础材料分别比较占位，同一位置从石头变成水会同时计入两种材料。结构按起始区块及有效 ID 集合比较，未校验全部模板内容。

## 洞穴局部基准

`MarbleReplay.java` 从本机 ConfluenceOtherworld 1.2.13+1.20.1-261123 的内嵌库提取两个方法并验证输入类 SHA-256。通过 ASM 重定向到精简坐标类，不加载游戏或改写模组。仅覆盖半径 9.5、值恒为 1 的一段。局部去重范围为 128³，超出范围保留直接写入。每次校验结果映射的大小、键、值和迭代顺序。合成中心不能代表完整结构。

```powershell
$lib = "$env:APPDATA/PrismLauncher/libraries"
$cp = (('asm','asm-tree','asm-commons') | ForEach-Object {
    Join-Path $lib "org/ow2/asm/$_/9.9.1/$_-9.9.1.jar"
}) -join ';'
$cp += ";$lib/it/unimi/dsi/fastutil/8.5.9/fastutil-8.5.9.jar;$out"
$jar = "../../../../mods/ConfluenceOtherworld-forge-1.2.13+1.20.1-261123.jar"
javac -encoding UTF-8 -cp $cp -d $out MarbleReplay.java
java -Xmx384m -XX:-UseCompressedOops -cp $cp MarbleReplay $jar
```

最后一个命令只设置离线微基准的 JVM，不会修改启动器或客户端的堆配置。
