package com.alvaro.primordial.event;

import com.alvaro.primordial.PrimordialMod;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraftforge.common.ToolActions;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * Stone Age rule: logs can't be cut without an axe. By hand (or with anything that isn't an axe)
 * a log doesn't break at all and the player is told they need an axe.
 */
@Mod.EventBusSubscriber(modid = PrimordialMod.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE)
public class WoodRules {

    public static boolean needsAxe(BlockState state, Player player) {
        return state.is(BlockTags.LOGS) && !player.getMainHandItem().canPerformAction(ToolActions.AXE_DIG);
    }

    @SubscribeEvent
    public static void onBreakSpeed(PlayerEvent.BreakSpeed event) {
        Player player = event.getEntity();
        if (!needsAxe(event.getState(), player)) {
            return;
        }
        event.setNewSpeed(0.0F);
        if (player.level().isClientSide && player.tickCount % 20 == 0) {
            player.displayClientMessage(Component.translatable("message.primordial.needs_axe")
                    .withStyle(ChatFormatting.GRAY), true);
        }
    }

    @SubscribeEvent
    public static void onHarvestCheck(PlayerEvent.HarvestCheck event) {
        if (needsAxe(event.getTargetBlock(), event.getEntity())) {
            event.setCanHarvest(false);
        }
    }
}
