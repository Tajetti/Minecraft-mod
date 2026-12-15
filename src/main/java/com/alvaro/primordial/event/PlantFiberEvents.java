package com.alvaro.primordial.event;

import com.alvaro.primordial.PrimordialMod;
import com.alvaro.primordial.item.ModItems;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraftforge.event.level.BlockEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** Cutting grass or ferns with the flint knife gives plant fiber (three of them make a cord). */
@Mod.EventBusSubscriber(modid = PrimordialMod.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE)
public class PlantFiberEvents {

    private static final float FIBER_CHANCE = 0.6F;

    private static boolean isGrass(BlockState state) {
        return state.is(Blocks.GRASS) || state.is(Blocks.TALL_GRASS) || state.is(Blocks.FERN)
                || state.is(Blocks.LARGE_FERN);
    }

    @SubscribeEvent
    public static void onBlockBroken(BlockEvent.BreakEvent event) {
        if (!(event.getLevel() instanceof Level level) || level.isClientSide || !isGrass(event.getState())) {
            return;
        }
        Player player = event.getPlayer();
        ItemStack held = player.getMainHandItem();
        if (!held.is(ModItems.FLINT_KNIFE.get()) || player.isCreative()) {
            return;
        }
        if (level.random.nextFloat() < FIBER_CHANCE) {
            Block.popResource(level, event.getPos(), new ItemStack(ModItems.PLANT_FIBER.get()));
        }
        held.hurtAndBreak(1, player, p -> p.broadcastBreakEvent(p.getUsedItemHand()));
    }
}
