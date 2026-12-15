package com.alvaro.primordial.network;

import com.alvaro.primordial.PrimordialMod;
import net.minecraft.resources.ResourceLocation;
import net.minecraftforge.network.NetworkDirection;
import net.minecraftforge.network.NetworkRegistry;
import net.minecraftforge.network.simple.SimpleChannel;

/** Messages between the server and the player's game (thirst on the screen, drinking from water). */
public class ModNetwork {

    private static final String VERSION = "1";

    public static final SimpleChannel CHANNEL = NetworkRegistry.newSimpleChannel(
            new ResourceLocation(PrimordialMod.MODID, "main"), () -> VERSION, VERSION::equals, VERSION::equals);

    public static void register() {
        int id = 0;
        CHANNEL.messageBuilder(ThirstSyncPacket.class, id++, NetworkDirection.PLAY_TO_CLIENT)
                .encoder(ThirstSyncPacket::encode).decoder(ThirstSyncPacket::new)
                .consumerMainThread(ThirstSyncPacket::handle).add();
        CHANNEL.messageBuilder(DrinkWaterPacket.class, id++, NetworkDirection.PLAY_TO_SERVER)
                .encoder(DrinkWaterPacket::encode).decoder(DrinkWaterPacket::new)
                .consumerMainThread(DrinkWaterPacket::handle).add();
    }
}
