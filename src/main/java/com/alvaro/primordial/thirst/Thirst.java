package com.alvaro.primordial.thirst;

import com.alvaro.primordial.network.ModNetwork;
import com.alvaro.primordial.network.ThirstSyncPacket;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.network.PacketDistributor;

/**
 * Player thirst, 0..20 like hunger (two points per drop on the HUD). Kept in the player's persistent
 * data, so it is saved with the player; a player without it (new or just respawned) is full.
 */
public final class Thirst {

    public static final int MAX = 20;
    /** At or below this the player can't sprint and is slowed. */
    public static final int THIRSTY = 6;

    /** Ticks of "drain" per point lost (sprinting and heat add more drain per tick). */
    static final float DRAIN_PER_POINT = 900.0F;
    static final int DAMAGE_INTERVAL = 80;
    static final int WILD_WATER = 2;
    /** Water that wasn't boiled may give the Thirst effect (chance, duration in ticks). */
    static final float WILD_WATER_SICK_CHANCE = 0.5F;
    static final int WILD_WATER_SICK_TICKS = 600;
    static final float BOTTLE_SICK_CHANCE = 0.3F;
    static final int BOTTLE_SICK_TICKS = 400;
    static final int DRINK_COOLDOWN = 10;

    private static final String KEY = "PrimordialThirst";
    private static final String DRAIN_KEY = "PrimordialThirstDrain";
    private static final String LAST_DRINK_KEY = "PrimordialLastDrink";

    private Thirst() {
    }

    public static int get(Player player) {
        CompoundTag data = player.getPersistentData();
        return data.contains(KEY) ? data.getInt(KEY) : MAX;
    }

    public static void set(Player player, int value) {
        int clamped = Math.max(0, Math.min(MAX, value));
        boolean changed = clamped != get(player);
        player.getPersistentData().putInt(KEY, clamped);
        if (changed) {
            sync(player);
        }
    }

    public static void add(Player player, int amount) {
        set(player, get(player) + amount);
    }

    static float getDrain(Player player) {
        return player.getPersistentData().getFloat(DRAIN_KEY);
    }

    static void setDrain(Player player, float drain) {
        player.getPersistentData().putFloat(DRAIN_KEY, drain);
    }

    /** Sends the current value to the player's screen. */
    public static void sync(Player player) {
        if (player instanceof ServerPlayer serverPlayer) {
            ModNetwork.CHANNEL.send(PacketDistributor.PLAYER.with(() -> serverPlayer), new ThirstSyncPacket(get(player)));
        }
    }

    /** Copies thirst to the new player entity when it isn't a death (e.g. coming back from the End). */
    public static void copy(Player from, Player to) {
        to.getPersistentData().putInt(KEY, get(from));
        to.getPersistentData().putFloat(DRAIN_KEY, getDrain(from));
    }

    /**
     * Drinks from the water the player is looking at (empty hand). Wild water isn't boiled: it may give
     * the Thirst effect. Returns true if the player drank.
     */
    public static boolean tryDrinkWater(Player player) {
        Level level = player.level();
        if (level.isClientSide || !player.getMainHandItem().isEmpty() || get(player) >= MAX) {
            return false;
        }
        long now = level.getGameTime();
        CompoundTag data = player.getPersistentData();
        if (data.contains(LAST_DRINK_KEY) && now - data.getLong(LAST_DRINK_KEY) < DRINK_COOLDOWN) {
            return false;
        }
        Vec3 eye = player.getEyePosition();
        Vec3 end = eye.add(player.getViewVector(1.0F).scale(4.0));
        BlockHitResult hit = level.clip(new ClipContext(eye, end, ClipContext.Block.OUTLINE,
                ClipContext.Fluid.SOURCE_ONLY, player));
        if (hit.getType() != HitResult.Type.BLOCK || !level.getFluidState(hit.getBlockPos()).is(FluidTags.WATER)) {
            return false;
        }
        data.putLong(LAST_DRINK_KEY, now);
        add(player, WILD_WATER);
        level.playSound(null, player.blockPosition(), SoundEvents.GENERIC_DRINK, SoundSource.PLAYERS, 0.6F,
                0.9F + level.getRandom().nextFloat() * 0.2F);
        player.swing(InteractionHand.MAIN_HAND, true);
        if (level.getRandom().nextFloat() < WILD_WATER_SICK_CHANCE) {
            player.addEffect(new MobEffectInstance(ModEffects.THIRST.get(), WILD_WATER_SICK_TICKS, 0));
        }
        return true;
    }
}
