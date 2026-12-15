package com.alvaro.primordial.item;

import net.minecraft.world.item.Tier;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraftforge.common.ForgeTier;
import net.minecraftforge.common.Tags;

public class ModTiers {

    /**
     * Knapped flint: the first tools of the game. Mines what wood tools mine (stone, coal), a bit
     * faster than wood, wears out quickly, repaired with flint shards.
     */
    public static final Tier FLINT = new ForgeTier(0, 64, 3.0F, 1.0F, 5,
            Tags.Blocks.NEEDS_WOOD_TOOL, () -> Ingredient.of(ModItems.FLINT_SHARD.get()));
}
