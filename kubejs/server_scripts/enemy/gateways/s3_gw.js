ServerEvents.highPriorityData(event => {
	let jade = count => {
		let stack = $BloodJade.withKillCount(128);
		stack.setCount(count);
		return stack;
	};

	createS4MediumMythicGateway("sdbf_dr2_g1", 0x456c67, {
		normalWaves: [
			[["confluence:pixie", 3], ["confluence:spore_zombie", 3]],
			[["confluence:pixie", 4], ["confluence:granite_elemental", 2]],
			[["confluence:spore_skeleton", 4], ["confluence:possessed_armor", 2]],
			[["confluence:pixie", 5], ["confluence:spore_zombie", 5]],
			[["confluence:granite_elemental", 4], ["confluence:spore_skeleton", 5]],
			[["confluence:possessed_armor", 4], ["confluence:pixie", 6]]
		],
		bossIds: [
			"sdbf:deep_realm_2/confluence_luminous_slime",
			"sdbf:deep_realm_2/confluence_possessed_armor",
			"sdbf:deep_realm_2/confluence_armored_skeleton",
			"sdbf:deep_realm_2/confluence_possessed_armor"
		],
		perWave: {
			"slashblade:proudsoul": [2, 2, 3, 3, 3, 3, 4, 3, 4, 4],
			"slashblade:proudsoul_ingot": [0, 0, 0, 0, 1, 0, 0, 1, 0, 1],
			"kubejs:mysterious_alkali_crystal": [0, 1, 1, 1, 1, 1, 1, 1, 1, 2],
			"apotheosis:epic_material": [0, 0, 1, 0, 1, 0, 1, 0, 1, 1],
			"apotheosis:mythic_material": [0, 0, 0, 0, 0, 0, 1, 0, 0, 1]
		},
		jadeRewards: [jade(1), null, null, jade(1), null, null, jade(1), null, jade(1), jade(1)],
		completion: { "slashblade:proudsoul": 4 }
	});

	Gateway.registerJson("gateways:sdbf_dr2_g2", JSON.stringify({
		type: "gateways:endless",
		size: "medium",
		color: "#456C67",
		base_wave: {
			entities: [
				{ entity: "confluence:pixie", count: 2 },
				{ entity: "confluence:granite_elemental", count: 1 },
				{ entity: "confluence:possessed_armor", count: 1 },
				{ entity: "confluence:spore_zombie", count: 2 }
			],
			rewards: [
				{
					type: "gateways:stack",
					stack: { item: "slashblade:proudsoul", count: 1 }
				},
				{
					type: "gateways:experience",
					experience: 18,
					orb_size: 6
				}
			],
			max_wave_time: 1200,
			setup_time: 100
		},
		modifiers: [
			// 战斗修正：增怪和属性强化的累计次数上限翻倍。
			{
				application_mode: {
					type: "gateways:after_every_n_waves",
					waves: 3,
					max: 12
				},
				entities: [
					{ entity: "confluence:pixie", count: 1 },
					{ entity: "confluence:granite_elemental", count: 1 }
				]
			},
			{
				application_mode: {
					type: "gateways:after_every_n_waves",
					waves: 5,
					max: 6
				},
				entities: [
					{ entity: "confluence:possessed_armor", count: 1 }
				],
				modifiers: [
					{
						attribute: "generic.max_health",
						operation: "multiply_total",
						value: 0.1
					}
				]
			},
			// 奖励独立按波次发放，不累计叠加：每 3 波一个耀魂铁，每 5 波一组珍珠和血玉。
			{
				application_mode: {
					type: "gateways:only_on_every_n_waves",
					waves: 3
				},
				rewards: [
					{
						type: "gateways:stack",
						stack: { item: "slashblade:proudsoul_ingot", count: 1 }
					}
				]
			},
			{
				application_mode: {
					type: "gateways:only_on_every_n_waves",
					waves: 5
				},
				rewards: [
					{
						type: "gateways:stack",
						stack: { item: "apotheosis:mythic_material", count: 1 }
					},
					{
						type: "gateways:stack",
						stack: {
							item: "slashblade_sendims:blood_jade",
							count: 1,
							nbt: { "sbsd.bj.kill_count": 128 }
						}
					}
				]
			}
		],
		failures: [],
		boss_event: { mode: "name_plate" },
		spawn_algorithm: "gateways:inward_spiral"
	}));
})
