package com.alvaro.primordial.network;

import com.alvaro.primordial.thirst.ClientThirst;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraftforge.network.NetworkEvent;

import java.util.function.Supplier;

/** Server -> player: the player's current thirst, for the HUD. */
public class ThirstSyncPacket {

    private final int thirst;

    public ThirstSyncPacket(int thirst) {
        this.thirst = thirst;
    }

    public ThirstSyncPacket(FriendlyByteBuf buf) {
        this.thirst = buf.readVarInt();
    }

    public void encode(FriendlyByteBuf buf) {
        buf.writeVarInt(thirst);
    }

    public void handle(Supplier<NetworkEvent.Context> context) {
        ClientThirst.value = thirst;
        context.get().setPacketHandled(true);
    }
}
