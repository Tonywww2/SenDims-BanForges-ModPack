# 内容包与 KubeJS

作用域、加载顺序、数据覆盖和 KLM 的结论都在独立服务端里实测过（Forge 47.4.0、KubeJS 2001.6.5-build.26、KubeLoader 0.1.0-Alpha）。这些模组更新后要重新验证。

## 目录

`pack/kubejs/contentpacks/<id>/` 下：

| 目录或文件 | 作用 |
| --- | --- |
| `contentpack.json` | 元数据 |
| `startup_scripts/` | 启动时加载一次：注册物品、方块、流体 |
| `server_scripts/` | 服务端资源加载时执行：配方、标签、战利品、事件 |
| `client_scripts/` | 客户端资源加载时执行：JEI、提示 |
| `common_scripts/` | 双端都执行。没有内容也保留目录，放一个只有注释的 js，否则每次加载日志里都有一段 `NoSuchFileException` |
| `mixin_scripts/` | KLM 脚本，见下文 |
| `data/`、`assets/` | 数据包、资源包 |

```json
{
  "id": "my_pack",
  "name": "千界万锻：示例",
  "version": "0.1.0",
  "authors": ["作者"],
  "dependencies": [
    { "type": "required", "source": "pack", "id": "kubejs", "ordering": "after" }
  ]
}
```

`dependencies` 这一条让内容包在主包脚本之后加载。不写时先后不固定，同一份内容有时先执行、有时后执行。

## 作用域

| 在内容包脚本里 | 结果 |
| --- | --- |
| `SDBF.*` 接口 | 能直接用，只限 `server_scripts/`。写在脚本顶层要先声明上面的 `dependencies`，写在事件回调里不用 |
| 主包脚本用 `let` 声明的其他变量和函数 | 看不到，报 `is not defined` |
| `global.名称` | 能看到，前提是主包脚本已经执行过 |
| 同一内容包其他文件的顶层变量 | 能看到，所以顶层名称不能重复 |

```js
// 内容包 server_scripts/，contentpack.json 已声明 dependencies
SDBF.setSaApCost('my_pack:some_sa', 300, 0.15)

ServerEvents.recipes(event => {
    SDBF.removeRecipes(['sdbf:some_recipe'])
})
```

`removeRecipes` 只能写在 `ServerEvents.recipes` 里。配方事件开始前移除名单会清空，写在脚本顶层不报错，也不起作用。

内容包能看到 `SDBF`，是因为主包 `kubejs/server_scripts/api/api.js` 把它放进了所有脚本包共用的顶层作用域。主包 2026-12-25 起才有这一步，要兼容更早的主包就照下面的办法放。

要读写主包脚本里的其他变量，把代码放到 `pack/kubejs/server_scripts/<id>/`。DLC Manager 会把它复制到主包脚本旁边，与主包脚本同一个作用域，卸载时删除。写法：

```js
// priority: -100
// 在主包脚本之后执行。mainTable 代表主包脚本里声明的表
mainTable['my_pack:thing'] = 3
```

- `priority` 大的先执行，主包脚本不写时是 0。
- 顶层名称加扩展包前缀，避免和主包重名。
- 内容包也要用到结果时，在这里写进 `global.<id>…`，内容包从 `global` 读。

## 改主包已有的内容

按顺序选第一个行得通的：

1. **`SDBF.*` 接口。** 移除配方、SA 消耗、难度子修正、限制物品使用等，用法见 `SDBF_DLC/DLC_README.md`。改配方就是移除旧的，再用扩展包自己的 ID 加新的。
2. **数据文件。** 同一路径的文件，下面的盖过上面的：

   | 层级 | 来源 |
   | --- | --- |
   | 1 | 原版与模组 jar |
   | 2 | 内容包 `data/` |
   | 3 | 主包 `kubejs/data/` |
   | 4 | 脚本 `ServerEvents.highPriorityData` 里的 `event.addJson` |

   所以改模组自带的数据用内容包 `data/`，改主包已经覆盖过的数据用第 4 层：

   ```js
   ServerEvents.highPriorityData(event => {
       event.addJson('minecraft:recipes/torch', { /* 完整的 JSON */ })
   })
   ```

   覆盖是整份替换。主包更新后要对照新文件检查一遍。能加新文件就不要覆盖。
3. **主包脚本里的表。** 在 `kubejs/server_scripts/<id>/` 里直接改。先看这张表什么时候被读取：有的表在主包脚本加载时就整张传给了 Java，之后再改没有作用，要调用主包重建它的函数。
4. **请主包加接口。** 前三种都不行，或者要依赖主包内部细节时，写清需要什么，由主包加进 `SDBF`，扩展包再依赖对应的 `SDBF.apiVersion`。

**KLM**（`mixin_scripts/`）只在一种情况下可用：目标脚本里是 `function 名称(…) { … }` 这样的声明。

```js
//mixin(value = "server_scripts:some/file.js")
KLM.type('FunctionDeclaration').at('head').in('someFunction').inject(function hook(arg) {
    // 插到 someFunction 开头
})
```

主包约定用 `let 名称 = (…) => {}`，这种写法匹配不到。`EventSubscription` 类型在 0.1.0-Alpha 里不生效，注入结果会被丢弃，日志却照样写 `Apply mixin for …`。判断有没有注入成功，要看注入代码自己打印的日志。

## 注册物品

```js
StartupEvents.registry('item', event => {
    event.create('my_pack:ember_shard').maxStackSize(16).rarity('uncommon')
})
```

- 命名空间用 `<id>`。不写命名空间会注册成 `kubejs:`。
- 名称写在 `assets/<id>/lang/zh_cn.json` 的 `item.<id>.ember_shard`，贴图放 `assets/<id>/textures/item/ember_shard.png`。
- `.setDefaultNbt({...})`（KubeLoader 提供）写进物品的默认实例。`Item.of('id')` 和 `/give` 得到的仍是不带 NBT 的物品，要成品时用 `Item.getItem('id').getDefaultInstance()`。

什么时候注册新物品：找不到能直接用的现有物品，或者同一种加工件要用在三个以上的配方里。加工步骤能用多格配方直接消耗原料，就不做中间物品。

## 配方

```js
ServerEvents.recipes(event => {
    event.shaped('my_pack:ember_shard', ['FBF'], {
        F: 'minecraft:flint',
        B: 'minecraft:blaze_powder'
    }).id('my_pack:ember_shard')
})
```

- 每条配方都写 `.id('<id>:…')`，自动生成的 ID 会随改动变化，别人也没法移除。
- 用料要与产物所处的流程阶段一致，见 `design.md` 的阶段表。
- 物品 ID 到 JEI、jar 或 `check_dlc.py` 里核对。用料写错时配方可能直接消失，日志在 `logs/kubejs/server.log`。

## JEI 说明页

```js
JEIEvents.information(event => {
    let info = { ember_shard: 2 }
    Object.keys(info).forEach(path => {
        let lines = []
        for (let i = 1; i <= info[path]; i++) lines.push(Text.translate(`jei.my_pack.info.${path}.${i}`))
        event.addItem(`my_pack:${path}`, lines)
    })
})
```

文字放语言文件，脚本只列物品和行数。带 NBT 的物品要写 `Item.getItem(id).getDefaultInstance().strongNBT()`，否则 JEI 会丢掉 NBT。

## 传送门

写在 `ServerEvents.highPriorityData` 里，用 `Gateway.customBuilder('<id>:…')` 链式定义，以 `.register()` 结尾。全部方法见 `<实例>/.github/agents/gateway-generator.agent.md`，主包的例子在 `kubejs/server_scripts/enemy/gateways/`。那里的辅助函数属于主包作用域，要用就把脚本放到 `kubejs/server_scripts/<id>/`。

## 写法约定

- 只用 `let`，不用 `const`、`var`。函数写成 `let 名称 = (…) => {}`，回调用箭头函数。KLM 的 `inject` 是例外，必须写 `function`。
- 定义直接写在脚本里，不经 `kubejs/config` 的 JSON 转一手。
- 不反射、不动态执行代码、不读写磁盘文件。要用 Java 类时用固定类名的 `Java.loadClass`，只调用公开方法。
- 事件处理先做最便宜的判断再往下走。每次命中或每刻都要执行、要遍历实体、要跨事件保存状态的逻辑写进模组。
- 不把玩家、世界和脚本回调长期存在 `global` 里，重载后会留下旧对象。

## 日志

| 内容 | 位置 |
| --- | --- |
| 脚本加载与报错 | `logs/kubejs/startup.log`、`server.log`、`client.log` |
| 内容包读取、数据包加载 | `logs/latest.log`，搜 `kubeloader` 和 `<id>` |

每次加载后先确认自己的脚本出现在 `Loaded script <id>:…` 里，再看有没有 ERROR。
