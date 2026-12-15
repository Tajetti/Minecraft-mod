package com.alvaro.primordial.network;

import com.alvaro.primordial.thirst.Thirst;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.network.NetworkEvent;

import java.util.function.Supplier;

/**
 * Player -> server: "I right-clicked with an empty hand at nothing". The game only tells the player's
 * side about that click (water is not a block to click on), so the server checks for water itself.
 */
public class DrinkWaterPacket {

    public DrinkWaterPacket() {
    }

    public DrinkWaterPacket(FriendlyByteBuf buf) {
    }

    public void encode(FriendlyByteBuf buf) {
    }

    public void handle(Supplier<NetworkEvent.Context> context) {
        ServerPlayer player = context.get().getSender();
        if (player != null) {
            Thirst.tryDrinkWater(player);
        }
        context.get().setPacketHandled(true);
    }
}
