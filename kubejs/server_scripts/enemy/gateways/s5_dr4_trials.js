// 深境四层 · 四境遗响。波次、基础属性与战利品在这里调整，机制按传送门实例由 SenDims 维护。
ServerEvents.highPriorityData(event => {
    let boss = (branch, entity) => `sdbf:deep_realm_4/${branch}/${entity.replace(':', '_')}`;
    let mummy = boss('arid', 'confluence:mummy');
    let ember = boss('infernal', 'confluence:lava_slime');
    let wolf = boss('woodland', 'confluence:werewolf');
    let merman = boss('oceanic', 'confluence:zombie_merman');
    let captain = boss('oceanic', 'confluence:pirate_captain');
    let branches = {
        arid: {
            color: 0xe2b45e, tool: 'shaper',
            waves: [
                { mobs: [['minecraft:husk', 4], ['minecraft:skeleton', 3]] },
                { mobs: [['cataclysm:koboleton', 2], ['confluence:mummy', 3]] },
                { bosses: [boss('arid', 'cataclysm:koboleton')], mobs: [['minecraft:skeleton', 4]] },
                // 守陵者 +100%，木乃伊的生命由 SenDims 单独调到 +200%。
                { bosses: [mummy], mobs: [['minecraft:husk', 3]], stats: [1, 0.35, 0.15] }
            ]
        },
        infernal: {
            color: 0xff6138, tool: 'purifier',
            waves: [
                { mobs: [['minecraft:wither_skeleton', 4], ['confluence:lava_slime', 3]] },
                { mobs: [['thermal:basalz', 3], ['minecraft:blaze', 3]] },
                { bosses: [boss('infernal', 'minecraft:wither_skeleton')], mobs: [['thermal:basalz', 2]] },
                { bosses: [ember], stats: [2.5, 0.35, 0.15] }
            ]
        },
        woodland: {
            color: 0x63e6b2, tool: 'polisher',
            waves: [
                { mobs: [['twilightforest:hostile_wolf', 6], ['twilightforest:redcap', 3]] },
                { mobs: [['minecraft:vindicator', 4], ['confluence:werewolf', 2]] },
                { bosses: [boss('woodland', 'twilightforest:redcap_sapper')], mobs: [['twilightforest:hostile_wolf', 4]] },
                { bosses: [wolf], mobs: [['twilightforest:hostile_wolf', 3]], stats: [1.75, 0.35, 0.25] }
            ]
        },
        oceanic: {
            color: 0x428deb, tool: 'cleanser',
            waves: [
                { mobs: [['confluence:pirate_deckhand', 4], ['confluence:pirate_crossbower', 3]] },
                { mobs: [['cataclysm:deepling', 3], ['confluence:pirate_deadeye', 2], ['cataclysm:deepling_priest', 1]] },
                { bosses: [boss('oceanic', 'cataclysm:deepling')], mobs: [['confluence:pirate_corsair', 3]] },
                // 船长用本波属性。人鱼的差额由 SenDims 在生成时补齐。
                { bosses: [captain, merman], stats: [1.25, 0.35, 0.10], seconds: 300 }
            ]
        }
    };
    let finalWaves = [
        { bosses: [mummy, ember], stats: [1.5, 0.35, 0.15], seconds: 300 },
        { bosses: [wolf, merman], stats: [2, 0.40, 0.15], seconds: 300 },
        // 由前两波最后阵亡者决定本波的额外随从。随从在原生 spawnWave 前并入同一波。
        { bosses: [captain], stats: [3, 0.50, 0.20], seconds: 480 }
    ];
    let crystal = 'slashblade:proudsoul_crystal';
    let agent = 'kubejs:astral_gem_agent_mid';
    let enhancer = branch => 'kubejs:astral_gem_' + branches[branch].tool;
    // 每行最后一项是通关追加。星印、星图碎片和专属奖励单独结算。
    let rewards = [
        ['slashblade:proudsoul_ingot', [4, 4, 4, 0, 0], [8, 8, 8, 0]],
        ['slashblade:proudsoul_sphere', [0, 4, 8, 10, 10], [12, 16, 20, 16]],
        [crystal, [0, 0, 0, 1, 1], [1, 1, 2, 2]],
        ['apotheosis:mythic_material', [0, 0, 1, 2, 3], [2, 2, 4, 4]],
        ['apotheosis:epic_material', [1, 2, 2, 3, 4], [4, 6, 6, 8]],
        ['apotheosis:gem_dust', [0, 1, 1, 2, 2], [2, 2, 4, 4]],
        [agent, [0, 0, 0, 0, 2], [0, 0, 0, 5]]
    ];
    let addTrial = (branch, color, waves) => {
        let final = branch === 'convergence';
        let gate = Gateway.customBuilder(`gateways:sdbf_dr4_${branch}_trial`)
            .size('large').color(color).spawnRange(12).leashRange(48)
            .allowDiscarding(false).allowDimChange(false).playerDamageOnly(false)
            .removeMobsOnFailure(true).failOnOutOfBounds(false)
            .spacing(16).followRangeBoost(32).defaultDropChance(0)
            .addAttribute('minecraft:generic.knockback_resistance', 0.5);
        let payout = (builder, index) => {
            rewards.forEach(([item, normal, last]) => {
                let n = (final ? last : normal)[index];
                if (n > 0) builder.addReward(item, n);
            });
        };
        let base = [[0.50, 0.15, 0.05], [0.75, 0.20, 0.10], [1, 0.25, 0.10]];
        waves.forEach((entry, index) => {
            let stats = entry.stats || base[index];
            gate.addWave(wave => {
                (entry.mobs || []).forEach(([type, n]) => wave.addEntity(type, n));
                (entry.bosses || []).forEach(id => wave.addApotheosisBoss(id));
                wave.addAttribute('minecraft:generic.max_health', stats[0], 'multiply_total');
                wave.addAttribute('minecraft:generic.attack_damage', stats[1], 'multiply_base');
                wave.addAttribute('minecraft:generic.movement_speed', stats[2], 'multiply_total');
                wave.maxTime(20 * (entry.seconds || [120, 150, 180, 240][index]));
                wave.setupTime(entry.bosses ? 120 : 80);
                wave.addExperienceReward(entry.bosses ? 300 : 120, 10);
                payout(wave, index);
            });
        });
        payout(gate, waves.length);
        gate.addLootTableReward('kubejs:rewards/star_chart_fragment', final ? 2 : 1, 'item.kubejs.star_chart_fragment');
        let bonus = [];
        if (final) {
            bonus.push([crystal, 4], ['apotheosis:mythic_material', 3], [agent, 2]);
            Object.keys(branches).forEach(key => {
                gate.addReward(enhancer(key), 2);
                bonus.push([enhancer(key), 1]);
            });
        } else {
            gate.addReward(`slashblade_sendims:${branch}_star_seal`, 1);
            gate.addReward(enhancer(branch), 1);
            bonus.push([enhancer(branch), 2]);
        }
        // 每门最多掉落一次额外战利品，勋章按参与者单独授予。
        event.addJson(`kubejs:loot_tables/rewards/dr4_${branch}_bonus`, {
            type: 'minecraft:chest',
            pools: bonus.map(([item, count]) => ({
                rolls: 1,
                entries: [{ type: 'minecraft:item', name: item, functions: [{ function: 'minecraft:set_count', count: count }] }]
            }))
        });
        gate.register();
    };
    Object.keys(branches).forEach(key => addTrial(key, branches[key].color, branches[key].waves));
    addTrial('convergence', 0xb389ff, finalWaves);
});
