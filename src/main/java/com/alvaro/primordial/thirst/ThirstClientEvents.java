package com.alvaro.primordial.thirst;

import com.alvaro.primordial.PrimordialMod;
import com.alvaro.primordial.network.DrinkWaterPacket;
import com.alvaro.primordial.network.ModNetwork;
import net.minecraft.client.Minecraft;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.InteractionHand;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.RegisterGuiOverlaysEvent;
import net.minecraftforge.client.gui.overlay.IGuiOverlay;
import net.minecraftforge.client.gui.overlay.VanillaGuiOverlay;
import net.minecraftforge.event.entity.player.PlayerInteractEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** Player's side of thirst: the row of water drops above the food bar, and clicking on water to drink. */
public class ThirstClientEvents {

    private static final ResourceLocation ICONS = new ResourceLocation(PrimordialMod.MODID, "textures/gui/thirst.png");

    /** 10 drops, right to left like the food bar: full (2 points), half (1) or empty. */
    static final IGuiOverlay THIRST_BAR = (gui, graphics, partialTick, width, height) -> {
        Minecraft mc = Minecraft.getInstance();
        if (mc.options.hideGui || !gui.shouldDrawSurvivalElements()) {
            return;
        }
        gui.setupOverlayRenderState(true, false);
        int top = height - gui.rightHeight;
        gui.rightHeight += 10;
        int right = width / 2 + 91;
        int thirst = ClientThirst.value;
        for (int i = 0; i < 10; i++) {
            int x = right - i * 8 - 9;
            int u = thirst >= i * 2 + 2 ? 0 : thirst == i * 2 + 1 ? 9 : 18;
            graphics.blit(ICONS, x, top, u, 0, 9, 9, 27, 9);
        }
    };

    @Mod.EventBusSubscriber(modid = PrimordialMod.MODID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
    public static class ModBus {
        @SubscribeEvent
        public static void registerOverlays(RegisterGuiOverlaysEvent event) {
            event.registerAbove(VanillaGuiOverlay.FOOD_LEVEL.id(), "thirst", THIRST_BAR);
        }
    }

    @Mod.EventBusSubscriber(modid = PrimordialMod.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE, value = Dist.CLIENT)
    public static class ForgeBus {
        /** Right click at nothing with an empty hand: maybe the player is looking at water. */
        @SubscribeEvent
        public static void onRightClickEmpty(PlayerInteractEvent.RightClickEmpty event) {
            if (event.getHand() == InteractionHand.MAIN_HAND && event.getEntity().getMainHandItem().isEmpty()) {
                ModNetwork.CHANNEL.sendToServer(new DrinkWaterPacket());
            }
        }
    }
}
