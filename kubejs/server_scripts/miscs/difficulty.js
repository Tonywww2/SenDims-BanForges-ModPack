// priority: 80

let $DifficultyRules = Java.loadClass('com.tonywww.slashblade_sendims.kubejs.DifficultyRules');
let difficultyRules = new $DifficultyRules();
let DIFFICULTY_SUB_STAGE_PREFIX = 'sdbf_difficulty_sub_';
let DIFFICULTY_LOCK_STAGE = 'sdbf_difficulty_locked';
let DIFFICULTY_DATA_CHANNEL = 'sdbf_difficulty_data';
let DEFAULT_DIFFICULTY_ID = 'n_0';
let DEFAULT_X_PAGE = 1;
let DEFAULT_Y_PAGE = 0;
let SUB_ROWS_PER_PAGE = 6;
let GRID_CELL_WIDTH = 6;
let UNIFORM_FONT = ResourceLocation.parse('minecraft:uniform');

let AXIS_WINDOW_SIZE = 11;
let AXIS_WINDOW_STEP = 5;
let axisWindows = [];
let lastAxisWindowStart = Math.max(0, axisDefinitions.length - AXIS_WINDOW_SIZE);
for (let start = 0; start <= lastAxisWindowStart; start += AXIS_WINDOW_STEP) {
    axisWindows.push(axisDefinitions.slice(start, start + AXIS_WINDOW_SIZE));
}
if (axisWindows.length == 0 || axisWindows[axisWindows.length - 1][0] != axisDefinitions[lastAxisWindowStart]) {
    axisWindows.push(axisDefinitions.slice(lastAxisWindowStart));
}
let axisById = {};
let axisByLevel = {};
axisDefinitions.forEach(axis => {
    axis.items = axis.items || [];
    difficultyRules.axis(axis.id, axis.level, axis.multipliers.health, axis.multipliers.armor, axis.multipliers.damageTaken);
    axisById[axis.id] = axis;
    axisByLevel[axis.level] = axis;
});

let subCategoryById = {};
subCategories.forEach(category => subCategoryById[category.id] = category);

let subModifierById = {};
let indexSubModifier = modifier => {
    let effect = modifier.effect;
    difficultyRules.modifier(modifier.id, effect.type, String(effect.modifierKey || effect.stat || ''), Number(effect.bonus || 0), modifier.requiredLevel);
    subModifierById[modifier.id] = modifier;
};

let buildSubRows = () => {
    let rows = [];
    subCategories.slice().sort((left, right) => left.order - right.order).forEach(category => {
        let modifiersByLevel = {};
        let maxRows = 0;
        subModifierDefinitions.forEach(modifier => {
            if (modifier.category != category.id) return;
            let levelKey = String(modifier.requiredLevel);
            if (!modifiersByLevel[levelKey]) modifiersByLevel[levelKey] = [];
            modifiersByLevel[levelKey].push(modifier);
            maxRows = Math.max(maxRows, modifiersByLevel[levelKey].length);
        });

        for (let lane = 0; lane < maxRows; lane++) {
            let cells = {};
            Object.keys(modifiersByLevel).forEach(levelKey => {
                let modifier = modifiersByLevel[levelKey][lane];
                if (modifier) cells[levelKey] = modifier;
            });
            rows.push({ category: category.id, lane: lane, cells: cells });
        }
    });
    return rows;
};

let compiledSubRows = [];
let visibleSubRowsByPage = [];
let rebuildSubRows = () => {
    compiledSubRows = buildSubRows();
    visibleSubRowsByPage = axisWindows.map(window => {
        let levels = {};
        window.forEach(axis => levels[String(axis.level)] = true);
        return compiledSubRows.filter(row => {
            for (let levelKey in row.cells) {
                if (levels[levelKey]) return true;
            }
            return false;
        });
    });
};
rebuildSubRows();

let compileModifierCatalogEntry = (key, definition) => {
    difficultyRules.attribute(key, definition.attribute, definition.uuid, definition.operation, definition.amount);
};
Object.keys(modifierCatalog).forEach(key => compileModifierCatalogEntry(key, modifierCatalog[key]));
subModifierDefinitions.forEach(indexSubModifier);

let DIFFICULTY_SUB_MODIFIER_ID = /^[a-z0-9_]+$/;
let DIFFICULTY_SUB_EFFECT_TYPES = ['item', 'attribute', 'drop', 'enemy', 'damage_taken', 'custom'];
let addDifficultySubModifier = definition => {
    let id = definition && definition.id != undefined ? String(definition.id) : '';
    if (!DIFFICULTY_SUB_MODIFIER_ID.test(id)) throw new Error(`[SDBF Difficulty] 子修正 ID 只能使用小写字母、数字和下划线：${id}`);
    if (subModifierById[id]) throw new Error(`[SDBF Difficulty] 子修正 ID 已存在：${id}`);
    if (!subCategoryById[definition.category]) throw new Error(`[SDBF Difficulty] ${id}：未知分类 ${definition.category}`);
    let requiredLevel = Number(definition.requiredLevel);
    if (!axisByLevel[requiredLevel]) throw new Error(`[SDBF Difficulty] ${id}：不存在难度 N${definition.requiredLevel}`);
    let effect = Object.assign({}, definition.effect);
    if (DIFFICULTY_SUB_EFFECT_TYPES.indexOf(effect.type) < 0) throw new Error(`[SDBF Difficulty] ${id}：未知效果类型 ${effect.type}`);
    if (difficultyExtremeModifiersDisabled && requiredLevel <= DIFFICULTY_EXTREME_LEVEL) {
        console.info(`[SDBF Difficulty] ${id}：N${DIFFICULTY_EXTREME_LEVEL} 及以下的子修正已在 configs.js 中关闭，跳过`);
        return false;
    }
    if (effect.type == 'attribute' && !effect.modifierKey) {
        if (!effect.attribute || !isFinite(Number(effect.amount))) throw new Error(`[SDBF Difficulty] ${id}：属性类效果需要 attribute 和 amount`);
        let key = `sub_${id}`;
        let catalogEntry = {
            uuid: String(effect.uuid || difficultyRules.stableUuid(`sdbf.difficulty.sub.${id}`)),
            attribute: String(effect.attribute),
            translationKey: String(effect.translationKey || ''),
            operation: String(effect.operation || 'addition'),
            amount: Number(effect.amount)
        };
        compileModifierCatalogEntry(key, catalogEntry);
        modifierCatalog[key] = catalogEntry;
        effect.modifierKey = key;
    }
    if (effect.type == 'attribute' && !modifierCatalog[effect.modifierKey]) throw new Error(`[SDBF Difficulty] ${id}：modifierCatalog 中没有 ${effect.modifierKey}`);
    let data = {
        id: id,
        category: String(definition.category),
        requiredLevel: requiredLevel,
        short: String(definition.short || definition.name || id),
        score: Number(definition.score || 0),
        name: String(definition.name || id),
        description: String(definition.description || ''),
        icon: String(definition.icon || 'minecraft:barrier'),
        effect: effect
    };
    let compiled = compileSubModifierDefinition(data);
    difficultyData.modifiers.push(data);
    subModifierDefinitions.push(compiled);
    indexSubModifier(compiled);
    rebuildSubRows();
    difficultyDataJson = JSON.stringify(difficultyData);
    return true;
};

let isRealPlayer = player => !!player && $DifficultyRules.real(player);

let getDifficultyById = id => {
    return axisById[String(id)] || axisById[DEFAULT_DIFFICULTY_ID];
};

let getSubModifierStage = id => DIFFICULTY_SUB_STAGE_PREFIX + id;
let syncDifficultyStages = player => player.stages.sync();
let refreshDifficultyDisplayName = player => difficultyRules.refresh(player);
let setPlayerDifficultyStage = (player, target) => difficultyRules.select(player, target.id);
let getPlayerDifficulty = player => getDifficultyById(difficultyRules.currentId(player));
let getAxisState = (player, target, current) =>
    String(difficultyRules.axisState(player, target.level, (current || getPlayerDifficulty(player)).level));
let getSubModifierState = (player, modifier, current) =>
    String(difficultyRules.modifierState(player, modifier.id, modifier.requiredLevel, (current || getPlayerDifficulty(player)).level));

let giveDifficultySupplies = (player, modifier) => {
    modifier.effect.supplies.forEach(supply => {
        let stack = supply.stack;
        if (supply.blade) {
            // getBladeItemStack 在刀ID不存在时抛错；一件出错不影响其他补给。
            try { stack = getBladeStack(player.server.registryAccess(), supply.blade); } catch (error) { stack = null; }
        }
        if (!stack || stack.isEmpty()) {
            console.error(`[SDBF Difficulty] ${modifier.id}: 无法生成补给 ${supply.blade || supply.stack}`);
            return;
        }
        player.give(stack.copy());
    });
};

let applySubModifier = (player, modifier) => {
    player.stages.add(getSubModifierStage(modifier.id));
    if (modifier.effect.type == 'item') giveDifficultySupplies(player, modifier);
    if (modifier.effect.type == 'attribute') syncDifficultyModifiers(player);
};

let syncDifficultyModifiers = player => difficultyRules.syncModifiers(player);
let resetPlayerDifficulty = player => difficultyRules.reset(player);
let initializePlayerDifficulty = player => difficultyRules.initialize(player);

let formatDifficultyAdjustment = multiplier => {
    let percentage = Math.round((multiplier - 1) * 100);
    if (percentage > 0) return `+${percentage}%`;
    return `${percentage}%`;
};

let appendAdjustment = (text, labelKey, multiplier) => {
    text.append(Text.translatable(labelKey).color(Color.GRAY))
        .append(Text.of(' ').color(Color.DARK_GRAY))
        .append(Text.of(formatDifficultyAdjustment(multiplier)).color(Color.WHITE));
};

let getStateColor = state => {
    if (state == 'selected') return Color.WHITE;
    if (state == 'available') return Color.AQUA;
    if (state == 'locked') return Color.RED;
    return Color.DARK_GRAY;
};

let getDifficultyNameColor = level => {
    if (level <= -6) return Color.LIGHT_PURPLE;
    if (level <= -2) return Color.GREEN;
    if (level <= 1) return Color.WHITE;
    if (level <= 5) return Color.AQUA;
    if (level <= 9) return Color.YELLOW;
    if (level <= 15) return Color.RED;
    return Color.DARK_RED;
};

global.getDifficultyById = getDifficultyById;
global.getPlayerDifficulty = getPlayerDifficulty;
global.syncDifficultyModifiers = syncDifficultyModifiers;
global.getPlayerDropMultiplier = player => difficultyRules.drop(player);
global.getPlayerDamageTakenMultiplier = player => difficultyRules.damage(player);
global.isRealDifficultyPlayer = isRealPlayer;
let difficultyBonuses = state => ({ health: state.health(), armor: state.armor() });
global.getPlayerEnemyBonuses = player => difficultyBonuses(difficultyRules.individual(player));
global.getNearbyDifficultyContext = entity => {
    let state = difficultyRules.nearby(entity);
    return { difficulty: getDifficultyById(state.axis().id()), bonuses: difficultyBonuses(state), foundPlayer: state.found() };
};
global.getHighestNearbyDifficulty = entity => global.getNearbyDifficultyContext(entity).difficulty;
global.getHighestNearbyEnemyBonuses = entity => global.getNearbyDifficultyContext(entity).bonuses;
global.getNearestDifficultyPlayer = (entity, range) => difficultyRules.nearest(entity, range);

let makeSpaces = count => {
    let spaces = '';
    for (let i = 0; i < count; i++) spaces += ' ';
    return spaces;
};

let centerCell = (label, clickable) => {
    let value = clickable ? `[${label}]` : String(label);
    let padding = Math.max(0, GRID_CELL_WIDTH - value.length);
    let left = Math.floor(padding / 2);
    return makeSpaces(left) + value + makeSpaces(padding - left);
};

let withUniformFont = component => {
    return component.font(UNIFORM_FONT);
};

let getAxisLabel = level => {
    return Text.translatable(axisByLevel[level].translationKey);
};

let clamp = (value, min, max) => {
    return Math.max(min, Math.min(max, value));
};

let getVisibleSubRows = xPage => {
    return visibleSubRowsByPage[xPage];
};

let normalizeView = (xPage, yPage) => {
    let normalizedX = clamp(xPage, 0, axisWindows.length - 1);
    let rows = getVisibleSubRows(normalizedX);
    let maxY = Math.max(0, Math.ceil(rows.length / SUB_ROWS_PER_PAGE) - 1);
    return {
        xPage: normalizedX,
        yPage: clamp(yPage, 0, maxY),
        rows: rows,
        maxY: maxY
    };
};

let getDefaultXPage = player => {
    let level = getPlayerDifficulty(player).level;
    let selectedPage = 0;
    let selectedDistance = Number.MAX_VALUE;
    axisWindows.forEach((window, page) => {
        if (!window.some(axis => axis.level == level)) return;
        let centerLevel = window[Math.floor(window.length / 2)].level;
        let distance = Math.abs(centerLevel - level);
        if (distance < selectedDistance) {
            selectedPage = page;
            selectedDistance = distance;
        }
    });
    return selectedPage;
};

let openDifficultyScreen = player => {
    syncDifficultyStages(player);
    let configPacket = new $CompoundTag();
    configPacket.putString('json', difficultyDataJson);
    configPacket.putInt('level', getPlayerDifficulty(player).level);
    configPacket.putBoolean('locked', player.stages.has(DIFFICULTY_LOCK_STAGE));
    configPacket.putString('active', subModifierDefinitions
        .filter(modifier => player.stages.has(DIFFICULTY_SUB_STAGE_PREFIX + modifier.id))
        .map(modifier => modifier.id).join(' '));
    player.sendData(DIFFICULTY_DATA_CHANNEL, configPacket);
};
global.openDifficultyScreen = openDifficultyScreen;

let buildAxisHover = (player, axis, current) => {
    let hover = getAxisLabel(axis.level).color(Color.AQUA)
        .append('\n')
        .append(Text.translatable(axis.descriptionKey).color(Color.GRAY))
        .append('\n')
        .append(Text.translatable('kubejs.difficulty.adjustments').color(Color.WHITE))
        .append(Text.of('：').color(Color.DARK_GRAY));

    appendAdjustment(hover, 'kubejs.difficulty.hp_adjustment', axis.multipliers.health);
    hover.append(Text.of('  |  ').color(Color.DARK_GRAY));
    appendAdjustment(hover, 'kubejs.difficulty.damage_taken_adjustment', axis.multipliers.damageTaken);
    hover.append(Text.of('  |  ').color(Color.DARK_GRAY));
    appendAdjustment(hover, 'kubejs.difficulty.armor_adjustment', axis.multipliers.armor);

    if (axis.items.length > 0) {
        hover.append('\n').append(Text.translatable('kubejs.difficulty.axis_items').color(Color.WHITE));
        axis.items.forEach(stack => {
            hover.append('\n')
                .append(Text.of(`  · ${stack.getCount()}x `).color(Color.DARK_GRAY))
                .append(stack.displayName.copy().color(Color.GRAY));
        });
    }

    let state = getAxisState(player, axis, current);
    hover.append('\n').append(Text.translatable(`kubejs.difficulty.state.${state}`).color(getStateColor(state)));
    return hover;
};

let buildSubModifierHover = (player, modifier, current) => {
    let state = getSubModifierState(player, modifier, current);
    return Text.of(modifier.name).color(Color.AQUA)
        .append('\n')
        .append(Text.of(modifier.description).color(Color.GRAY))
        .append('\n')
        .append(Text.translatable(
            'kubejs.difficulty.sub.requirement',
            getAxisLabel(modifier.requiredLevel)
        ).color(Color.WHITE))
        .append('\n')
        .append(Text.translatable(`kubejs.difficulty.state.${state}`).color(getStateColor(state)));
};

let renderAxisRow = (player, view) => {
    let line = withUniformFont(Text.of('轴│').color(Color.GRAY));
    axisWindows[view.xPage].forEach(axis => {
        let state = getAxisState(player, axis, view.current);
        let clickable = state == 'available';
        let labelWidth = axis.label.length + (clickable ? 2 : 0);
        let padding = Math.max(0, GRID_CELL_WIDTH - labelWidth);
        let leftPadding = Math.floor(padding / 2);
        let cell = withUniformFont(Text.of(makeSpaces(leftPadding) + (clickable ? '[' : '')))
            .append(getAxisLabel(axis.level))
            .append(Text.of((clickable ? ']' : '') + makeSpaces(padding - leftPadding)))
            .color(getStateColor(state))
            .hover(buildAxisHover(player, axis, view.current));
        if (clickable) {
            cell.click(new $ClickEvent(
                $ClickEventAction.RUN_COMMAND,
                `/sdbf_difficulty_menu axis ${axis.level} ${view.xPage} ${view.yPage}`
            ));
        }
        line.append(cell);
    });
    player.tell(line);
};

let renderSubModifierRow = (player, row, view) => {
    let categoryLabel = subCategoryById[row.category].short;
    let line = withUniformFont(Text.of(`${categoryLabel}│`).color(Color.GRAY));
    axisWindows[view.xPage].forEach(axis => {
        let modifier = row.cells[String(axis.level)];
        if (!modifier) {
            line.append(withUniformFont(Text.of(makeSpaces(GRID_CELL_WIDTH))));
            return;
        }

        let state = getSubModifierState(player, modifier, view.current);
        let clickable = state == 'available';
        let cell = withUniformFont(Text.of(centerCell(modifier.short, clickable)))
            .color(getStateColor(state))
            .hover(buildSubModifierHover(player, modifier, view.current));
        if (clickable) {
            cell.click(new $ClickEvent(
                $ClickEventAction.RUN_COMMAND,
                `/sdbf_difficulty_menu sub ${modifier.id} ${view.xPage} ${view.yPage}`
            ));
        }
        line.append(cell);
    });
    player.tell(line);
};

let makeNavigationButton = (label, enabled, command) => {
    let button = Text.of(`[${label}]`).color(enabled ? Color.AQUA : Color.DARK_GRAY);
    if (enabled) {
        button.click(new $ClickEvent($ClickEventAction.RUN_COMMAND, command));
    }
    return button;
};

let renderNavigation = (player, view) => {
    let left = view.xPage > 0;
    let right = view.xPage < axisWindows.length - 1;
    let up = view.yPage > 0;
    let down = view.yPage < view.maxY;
    let line = Text.of('  ')
        .append(makeNavigationButton('←', left, `/sdbf_difficulty_menu view ${view.xPage - 1} ${view.yPage}`))
        .append(Text.of(' '))
        .append(makeNavigationButton('↑', up, `/sdbf_difficulty_menu view ${view.xPage} ${view.yPage - 1}`))
        .append(Text.of(' '))
        .append(makeNavigationButton('↓', down, `/sdbf_difficulty_menu view ${view.xPage} ${view.yPage + 1}`))
        .append(Text.of(' '))
        .append(makeNavigationButton('→', right, `/sdbf_difficulty_menu view ${view.xPage + 1} ${view.yPage}`));
    player.tell(line);
};

let renderConfirmation = (player, kind, targetId, targetName, xPage, yPage) => {
    let warning = Text.translatable('kubejs.difficulty.confirm_permanent', targetName).color(Color.RED);
    let button = Text.of('[ ').color(Color.WHITE)
        .append(Text.translatable('kubejs.difficulty.confirm_button', targetName).color(Color.AQUA))
        .append(Text.of(' ]').color(Color.WHITE))
        .hover(warning)
        .click(new $ClickEvent(
            $ClickEventAction.RUN_COMMAND,
            `/sdbf_difficulty_menu confirm ${kind} ${targetId} ${xPage} ${yPage}`
        ));
    player.tell(warning);
    player.tell(button);
};

ServerEvents.commandRegistry(event => {
    let { commands: Commands, arguments: Arguments } = event;
    let intArgument = name => Commands.argument(name, Arguments.INTEGER.create(event));
    let wordArgument = name => Commands.argument(name, $StringArgumentType.word());
    let greedyArgument = name => Commands.argument(name, $StringArgumentType.greedyString());
    event.register(
        Commands.literal('sdbf_difficulty_menu')
            .executes(c => {
                let player = c.source.player;
                if (!isRealPlayer(player)) {
                    c.source.sendFailure(Text.translatable('kubejs.difficulty.player_only'));
                    return 0;
                }
                initializePlayerDifficulty(player);
                openDifficultyScreen(player);
                return 1;
            })
            .then(Commands.literal('view')
                .then(intArgument('xPage')
                    .then(intArgument('yPage')
                        .executes(c => {
                            global.renderDifficulty(
                                c.source.player,
                                Arguments.INTEGER.getResult(c, 'xPage'),
                                Arguments.INTEGER.getResult(c, 'yPage')
                            );
                            return 1;
                        })
                    )
                )
            )
            .then(Commands.literal('axis')
                .then(intArgument('level')
                    .then(intArgument('xPage')
                        .then(intArgument('yPage')
                            .executes(c => global.setAxisFromCmd(c, Arguments, false))
                        )
                    )
                )
            )
            .then(Commands.literal('sub')
                .then(wordArgument('subId')
                    .then(intArgument('xPage')
                        .then(intArgument('yPage')
                            .executes(c => global.setSubModifierFromCmd(c, Arguments, false))
                        )
                    )
                )
            )
            .then(Commands.literal('apply')
                .then(intArgument('level')
                    .then(greedyArgument('subIds')
                        .executes(c => global.applyDifficultySelectionFromCmd(c, Arguments))
                    )
                )
            )
            .then(Commands.literal('confirm')
                .then(Commands.literal('axis')
                    .then(intArgument('level')
                        .then(intArgument('xPage')
                            .then(intArgument('yPage')
                                .executes(c => global.setAxisFromCmd(c, Arguments, true))
                            )
                        )
                    )
                )
                .then(Commands.literal('sub')
                    .then(wordArgument('subId')
                        .then(intArgument('xPage')
                            .then(intArgument('yPage')
                                .executes(c => global.setSubModifierFromCmd(c, Arguments, true))
                            )
                        )
                    )
                )
            )
    );

    if (global.difficultyResetCommandEnabled) {
        event.register(
            Commands.literal('sdbf_difficulty_reset')
                .requires(source => source.hasPermission(2))
                .executes(c => {
                    let player = c.source.player;
                    if (!isRealPlayer(player)) {
                        c.source.sendFailure(Text.translatable('kubejs.difficulty.player_only'));
                        return 0;
                    }
                    resetPlayerDifficulty(player);
                    player.tell(Text.translatable('kubejs.difficulty.reset_success').color(Color.GREEN));
                    openDifficultyScreen(player);
                    return 1;
                })
        );
    }
});

global.renderDifficulty = (player, xPage, yPage) => {
    if (!isRealPlayer(player)) return;
    initializePlayerDifficulty(player);
    let view = normalizeView(xPage, yPage);
    view.current = getPlayerDifficulty(player);
    player.tell(Text.translatable('kubejs.difficulty.title').color(Color.WHITE));
    renderAxisRow(player, view);
    let rowStart = view.yPage * SUB_ROWS_PER_PAGE;
    view.rows.slice(rowStart, rowStart + SUB_ROWS_PER_PAGE)
        .forEach(row => renderSubModifierRow(player, row, view));
    renderNavigation(player, view);
};

global.setAxisFromCmd = (c, Arguments, confirmed) => {
    let player = c.source.player;
    if (!isRealPlayer(player)) {
        c.source.sendFailure(Text.translatable('kubejs.difficulty.player_only'));
        return 0;
    }
    initializePlayerDifficulty(player);
    let level = Arguments.INTEGER.getResult(c, 'level');
    let xPage = Arguments.INTEGER.getResult(c, 'xPage');
    let yPage = Arguments.INTEGER.getResult(c, 'yPage');
    let target = axisByLevel[level];
    if (!target) {
        player.tell(Text.translatable('kubejs.difficulty.invalid_index').color(Color.RED));
        return 0;
    }

    let state = getAxisState(player, target);
    if (state == 'selected') {
        global.renderDifficulty(player, xPage, yPage);
        return 1;
    }
    if (state != 'available') {
        player.tell(Text.translatable('kubejs.difficulty.cannot_increase').color(Color.RED));
        global.renderDifficulty(player, xPage, yPage);
        return 0;
    }
    if (!confirmed) {
        renderConfirmation(
            player,
            'axis',
            String(target.level),
            getAxisLabel(target.level),
            xPage,
            yPage
        );
        return 1;
    }

    setPlayerDifficultyStage(player, target);
    target.items.forEach(stack => player.give(stack.copy()));
    syncDifficultyModifiers(player);
    player.server.players.forEach(receiver => {
        receiver.tell(Text.translatable(
            'kubejs.difficulty.set_success',
            player.displayName,
            getAxisLabel(target.level)
        ).color(Color.GREEN));
    });
    global.renderDifficulty(player, xPage, yPage);
    return 1;
};

global.setSubModifierFromCmd = (c, Arguments, confirmed) => {
    let player = c.source.player;
    if (!isRealPlayer(player)) {
        c.source.sendFailure(Text.translatable('kubejs.difficulty.player_only'));
        return 0;
    }
    initializePlayerDifficulty(player);
    let subId = $StringArgumentType.getString(c, 'subId');
    let xPage = Arguments.INTEGER.getResult(c, 'xPage');
    let yPage = Arguments.INTEGER.getResult(c, 'yPage');
    let modifier = subModifierById[subId];
    if (!modifier) {
        player.tell(Text.translatable('kubejs.difficulty.invalid_sub').color(Color.RED));
        return 0;
    }

    let state = getSubModifierState(player, modifier);
    if (state == 'selected') {
        player.tell(Text.translatable('kubejs.difficulty.sub_already_selected').color(Color.GRAY));
        global.renderDifficulty(player, xPage, yPage);
        return 1;
    }
    if (state != 'available') {
        player.tell(Text.translatable('kubejs.difficulty.sub_unavailable').color(Color.RED));
        global.renderDifficulty(player, xPage, yPage);
        return 0;
    }
    if (!confirmed) {
        renderConfirmation(
            player,
            'sub',
            modifier.id,
            Text.of(modifier.name),
            xPage,
            yPage
        );
        return 1;
    }

    applySubModifier(player, modifier);
    player.tell(Text.translatable(
        'kubejs.difficulty.sub_selected',
        Text.of(modifier.name)
    ).color(Color.WHITE));
    global.renderDifficulty(player, xPage, yPage);
    return 1;
};

global.applyDifficultySelectionFromCmd = (c, Arguments) => {
    let player = c.source.player;
    if (!isRealPlayer(player)) {
        c.source.sendFailure(Text.translatable('kubejs.difficulty.player_only'));
        return 0;
    }
    return applyDifficultyDraft(player, Arguments.INTEGER.getResult(c, 'level'),
        $StringArgumentType.getString(c, 'subIds'), message => c.source.sendFailure(message));
};

// Use the same atomic validation for the native panel and the command fallback.
NetworkEvents.dataReceived('sdbf_difficulty_apply', event => {
    let player = event.player;
    if (!isRealPlayer(player)) return;
    let data = event.getData();
    let ids = String(data.getString('ids'));
    if (!data.contains('level') || !ids || ids.length > 8192) return;
    applyDifficultyDraft(player, data.getInt('level'), ids, message => player.tell(message.color(Color.RED)));
});

let applyDifficultyDraft = (player, level, ids, failure) => {
    initializePlayerDifficulty(player);
    let target = axisByLevel[level];
    if (!target) {
        failure(Text.translatable('kubejs.difficulty.invalid_index'));
        return 0;
    }

    let result = difficultyRules.applySelection(player, target.id, ids);
    if (result.failure()) {
        failure(Text.translatable(result.failure()));
        return 0;
    }
    if (result.axisChanged()) {
        target.items.forEach(stack => player.give(stack.copy()));
        player.server.players.forEach(receiver => {
            receiver.tell(Text.translatable(
                'kubejs.difficulty.set_success',
                player.displayName,
                getAxisLabel(target.level)
            ).color(Color.GREEN));
        });
    }

    for (let id of result.added()) {
        let modifier = subModifierById[String(id)];
        if (modifier.effect.type == 'item') giveDifficultySupplies(player, modifier);
        player.tell(Text.translatable(
            'kubejs.difficulty.sub_selected',
            Text.of(modifier.name)
        ).color(Color.WHITE));
    }
    return 1;
};

PlayerEvents.loggedIn(event => {
    initializePlayerDifficulty(event.player);
    refreshDifficultyDisplayName(event.player);
});

PlayerEvents.respawned(event => difficultyRules.respawn(event.oldPlayer, event.player));

ItemEvents.rightClicked('kubejs:difficulty_selector', event => {
    let player = event.player;
    if (!isRealPlayer(player)) return;
    initializePlayerDifficulty(player);
    openDifficultyScreen(player);
    player.cooldowns.addCooldown(event.item, 10);
});

ItemEvents.rightClicked('kubejs:difficulty_locker', event => {
    let player = event.player;
    if (!isRealPlayer(player)) return;
    initializePlayerDifficulty(player);
    player.cooldowns.addCooldown(event.item, 10);
    if (player.stages.has(DIFFICULTY_LOCK_STAGE)) {
        player.tell(Text.translatable('kubejs.difficulty.lock_already').color(Color.YELLOW));
        return;
    }

    player.stages.add(DIFFICULTY_LOCK_STAGE);
    if (global.sdbfAchievementDifficultyLocked) {
        global.sdbfAchievementDifficultyLocked(player, getPlayerDifficulty(player).level);
    }
    player.tell(Text.translatable(
        'kubejs.difficulty.lock_success',
        getAxisLabel(getPlayerDifficulty(player).level)
    ).color(Color.RED));
});

NativeEvents.onEvent($PlayerNameFormatEvent, event => {
    let player = event.entity;
    if (!isRealPlayer(player)) return;
    let difficulty = getPlayerDifficulty(player);
    let displayName = Text.of('[').color(Color.GRAY)
        .append(getAxisLabel(difficulty.level).color(getDifficultyNameColor(difficulty.level)))
        .append(Text.of('] ').color(Color.GRAY))
        .append(event.username);
    event.setDisplayname(displayName);
});
