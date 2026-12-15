package com.alvaro.primordial.event;

import com.alvaro.primordial.PrimordialMod;
import com.alvaro.primordial.item.ModItems;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraftforge.event.level.BlockEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * Breaking any leaves block (by hand or with a tool) sometimes drops a leaf and sometimes a stick:
 * with logs needing an axe, leaves are where the first broom comes from.
 */
@Mod.EventBusSubscriber(modid = PrimordialMod.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE)
public class LeafDropEvents {

    private static final float LEAF_CHANCE = 0.25F;
    private static final float STICK_CHANCE = 0.20F;

    @SubscribeEvent
    public static void onBlockBroken(BlockEvent.BreakEvent event) {
        if (!(event.getLevel() instanceof Level level) || level.isClientSide) {
            return;
        }
        if (event.getPlayer().isCreative() || !event.getState().is(BlockTags.LEAVES)) {
            return;
        }
        if (level.random.nextFloat() < LEAF_CHANCE) {
            Block.popResource(level, event.getPos(), new ItemStack(ModItems.LEAF.get()));
        }
        if (level.random.nextFloat() < STICK_CHANCE) {
            Block.popResource(level, event.getPos(), new ItemStack(Items.STICK));
        }
    }
}
