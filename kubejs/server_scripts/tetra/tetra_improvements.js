let someArgs = {
    path: "slashblade/blade",
    texturePath: "slashbladetetra:textures/gui/texture.png"
}

let improvement = scrollKey => {
    let builder = {};
    builder.key = scrollKey;
    builder.attributes = null;
    builder.effects = null;
    builder.improvementName = scrollKey;
    builder.isHone = false;
    builder.textureX = 16;
    builder.textureY = 0;
    builder.textureLocation = someArgs.texturePath;
    builder.antiImprovement = [];
    builder.requiredTools = null;
    builder.experienceCost = null;
    builder.material = null;
    builder.group = null;
    builder.build = (event) => {
        builder.buildImprovement(event);
        builder.buildSchematics(event);
    }
    builder.buildImprovement = (event) => {
        let result = {
            "key": builder.improvementName,
            "level": 0
        }
        if (builder.group != null) {
            result.group = builder.group;
        }
        if (builder.effects != null) {
            result.effects = builder.effects;
        }
        if (builder.attributes != null) {
            result.attributes = builder.attributes;
        }
        event.addJson(`tetra:improvements/${someArgs.path}/${builder.key.replace(":", "_")}.json`, [result])
    }
    builder.buildSchematics = (event) => {
        let requirements = []
        requirements.push({
            "type": "tetra:locked",
            "key": builder.key
        });
        builder.antiImprovement.push(builder.improvementName);
        builder.antiImprovement.forEach((improvement) => {
            requirements.push(
                {
                    "type": "tetra:not",
                    "requirement": {
                        "type": "tetra:improvement",
                        "improvement": improvement
                    }
                });
        })
        let result = {
            "replace": true,
            "slots": [
                someArgs.path
            ],
            "hone": builder.isHone,
            "rarity": "hone",
            "displayType": "major",
            "glyph": {
                "textureX": builder.textureX,
                "textureY": builder.textureY,
                "textureLocation": builder.textureLocation
            },
            "requirement": {
                "type": "tetra:and",
                "requirements": requirements
            }
        }
        let outcome = {};
        outcome.improvements = {}
        outcome.improvements[builder.improvementName] = 0;
        if (builder.material != null) {
            outcome.material = builder.material;
            result.materialSlotCount = 1;
        }
        if (builder.requiredTools != null) {
            outcome.requiredTools = builder.requiredTools;
        }
        if (builder.experienceCost != null) {
            outcome.experienceCost = builder.experienceCost;
        }
        result.outcomes = [outcome]
        // Client.tell(outcome)
        event.addJson(`tetra:schematics/${someArgs.path}/${builder.key.replace(":", "_")}.json`, result)
    }
    builder.addAttribute = (attributeName, prefix, value) => {
        if (builder.attributes == null) {
            builder.attributes = {};
        }
        attributeName = prefix + attributeName;
        builder.attributes[attributeName] = value;
        return builder;
    }
    builder.addAntiImprovement = (antiImprovement) => {
        if (builder.antiImprovement == null) {
            builder.antiImprovement = [];
        }
        builder.antiImprovement.push(antiImprovement);
        return builder;
    }
    builder.addGroup = (group) => {
        builder.group = group;
        return builder;
    }
    builder.setHone = () => {
        builder.isHone = true;
        return builder;
    }
    builder.setGlyph = (location, x, y) => {
        builder.textureLocation = location;
        builder.textureX = x;
        builder.textureY = y;
        return builder;
    }
    builder.addRequireTool = (tool, level, efficiency) => {
        if (builder.requiredTools != null) {
            builder.requiredTools = {};
        }
        if (efficiency != null) {
            builder.requiredTools[tool] = [level, efficiency];
        } else {
            builder.requiredTools[tool] = level;
        }
        return builder;
    }
    builder.addEffect = (effect, level, efficiency) => {
        if (builder.effects == null) {
            builder.effects = {};
        }
        if (efficiency != null) {
            builder.effects[effect] = [level, efficiency];
        } else {
            builder.effects[effect] = level;
        }
        return builder;
    }
    builder.setImprovementName = (improvementName) => {
        builder.improvementName = improvementName;
        return builder;
    }
    builder.setExperienceCost = (experienceCost) => {
        builder.experienceCost = experienceCost;
        return builder;
    }
    builder.setMaterial = (item, count) => {
        builder.material = {
            "items": [item],
            "count": count
        }
        return builder;
    }
    builder.setMaterialList = (items, count) => {
        builder.material = {
            "items": items,
            "count": count
        }
        return builder;
    }
    builder.setMaterialTag = (tag, count) => {
        if (tag.startsWith("#")) {
            tag = tag.substring(1);
        }
        builder.material = {
            "tag": tag,
            "count": count
        }
        return builder;
    }
    return builder;
};

ServerEvents.highPriorityData(event => {
    improvement("tetra:warforge/axe")
        .addGroup("slashblade_warforge")
        .addAttribute("minecraft:generic.max_health", "**", -0.2)
        .addAttribute("minecraft:generic.attack_damage", "**", 0.25)
        // .addEffect("RefineStrengthening", 1000)
        .setMaterial('slashblade:proudsoul_tiny', 16)
        .setExperienceCost(20)
        .build(event)

    improvement("tetra:warforge/hammer")
        .addGroup("slashblade_warforge")
        .addAttribute("minecraft:generic.attack_damage", "**", -0.1)
        .addAttribute("attributeslib:crit_chance", "", 0.1)
        .setMaterial('slashblade:proudsoul_tiny', 8)
        .setExperienceCost(10)
        .build(event)

    improvement("tetra:warforge/pickaxe")
        .addGroup("slashblade_warforge")
        .addAttribute("minecraft:generic.knockback_resistance", "", 0.05)
        .addAttribute("minecraft:generic.armor", "**", 0.1)
        .addAttribute("minecraft:generic.attack_damage", "**", -0.1)
        .setMaterial('slashblade:proudsoul_tiny', 8)
        .setExperienceCost(10)
        .build(event)

    improvement("tetra:warforge/butt")
        .addGroup("slashblade_warforge")
        .addAttribute("minecraft:generic.knockback_resistance", "", 0.25)
        .addAttribute("attributeslib:crit_damage", "", 0.05)
        .addAttribute("minecraft:generic.attack_damage", "**", -0.05)
        .setMaterial('slashblade:proudsoul_tiny', 8)
        .setExperienceCost(10)
        .build(event)

    improvement("tetra:warforge/claw")
        .addGroup("slashblade_warforge")
        .addAttribute("attributeslib:fire_damage", "**", 0.2)
        .addAttribute("attributeslib:cold_damage", "**", 0.2)
        .setMaterial('slashblade:proudsoul_tiny', 16)
        .setExperienceCost(20)
        .build(event)

    improvement("tetra:warforge/hoe")
        .addGroup("slashblade_warforge")
        .addAttribute("attributeslib:cold_damage", "**", 1.0)
        .addAttribute("minecraft:generic.attack_damage", "**", -0.75)
        .setMaterial('slashblade:proudsoul_tiny', 16)
        .setExperienceCost(20)
        .build(event)

    improvement("tetra:warforge/sickle")
        .addGroup("slashblade_warforge")
        .addAttribute("attributeslib:fire_damage", "**", 1.0)
        .addAttribute("minecraft:generic.attack_damage", "**", -0.75)
        .setMaterial('slashblade:proudsoul_tiny', 16)
        .setExperienceCost(20)
        .build(event)

    improvement("tetra:sword/sturdy_guard")
        .addGroup("slashblade_warforge")
        .addAttribute("slashblade_sendims:knockback_dealt", "**", -0.8)
        .addAttribute("slashblade_sendims:magic_resistance", "", 5)
        .setMaterial('slashblade:proudsoul_tiny', 16)
        .setExperienceCost(20)
        .build(event)

    improvement("tetra:sword/howling")
        .addGroup("slashblade_warforge")
        .addAttribute("attributeslib:armor_shred", "", 0.05)
        .setMaterial('slashblade:proudsoul_tiny', 16)
        .setExperienceCost(20)
        .build(event)

    improvement("tetra:sword/throwing_knife")
        .addGroup("slashblade_warforge")
        .addAttribute("confluence_magic_lib:generic.magic_damage", "", 0.1)
        .addAttribute("minecraft:generic.attack_damage", "**", -0.05)
        .setMaterial('slashblade:proudsoul_tiny', 16)
        .setExperienceCost(20)
        .build(event)

})