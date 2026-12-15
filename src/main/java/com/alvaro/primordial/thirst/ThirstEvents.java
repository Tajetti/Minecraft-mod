package com.alvaro.primordial.thirst;

import com.alvaro.primordial.PrimordialMod;
import net.minecraft.world.Difficulty;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.alchemy.PotionUtils;
import net.minecraft.world.item.alchemy.Potions;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.living.LivingEntityUseItemEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.event.entity.player.PlayerInteractEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.LogicalSide;
import net.minecraftforge.fml.common.Mod;

/** Thirst drains over time (faster when sprinting or in hot places), punishes and is restored by drinking. */
@Mod.EventBusSubscriber(modid = PrimordialMod.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE)
public class ThirstEvents {

    @SubscribeEvent
    public static void onPlayerTick(TickEvent.PlayerTickEvent event) {
        if (event.phase == TickEvent.Phase.END && event.side == LogicalSide.SERVER) {
            tick(event.player);
        }
    }

    /** One server tick of thirst for this player (public so tests can drive it). */
    public static void tick(Player player) {
        if (player.isCreative() || player.isSpectator() || !player.isAlive()) {
            return;
        }
        float rate = 1.0F;
        if (player.isSprinting()) {
            rate += 1.0F;
        }
        if (player.level().getBiome(player.blockPosition()).value().getBaseTemperature() > 1.0F) {
            rate += 0.5F;
        }
        MobEffectInstance sick = player.getEffect(ModEffects.THIRST.get());
        if (sick != null) {
            rate += 3.0F * (sick.getAmplifier() + 1);  // dirty water: about 4x faster
        }
        float drain = Thirst.getDrain(player) + rate;
        if (drain >= Thirst.DRAIN_PER_POINT) {
            drain -= Thirst.DRAIN_PER_POINT;
            Thirst.add(player, -1);
        }
        Thirst.setDrain(player, drain);

        int thirst = Thirst.get(player);
        if (thirst <= Thirst.THIRSTY) {
            player.setSprinting(false);
            player.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 40, 0, true, false));
        }
        if (thirst == 0 && player.tickCount % Thirst.DAMAGE_INTERVAL == 0) {
            // like starving: stops at half a heart on easy and normal, can kill on hard
            Difficulty difficulty = player.level().getDifficulty();
            if (player.getHealth() > 10.0F || difficulty == Difficulty.HARD
                    || (player.getHealth() > 1.0F && difficulty == Difficulty.NORMAL)) {
                player.hurt(player.damageSources().dryOut(), 1.0F);
            }
        }
    }

    /** Right click on water with an empty hand, when a block behind it was hit. */
    @SubscribeEvent
    public static void onRightClickBlock(PlayerInteractEvent.RightClickBlock event) {
        if (event.getHand() == InteractionHand.MAIN_HAND && Thirst.tryDrinkWater(event.getEntity())) {
            event.setCanceled(true);
            event.setCancellationResult(InteractionResult.SUCCESS);
        }
    }

    /** Drinks and foods that quench thirst (boiled water quenches by itself, BoiledWaterItem). */
    @SubscribeEvent
    public static void onFinishUsing(LivingEntityUseItemEvent.Finish event) {
        if (!(event.getEntity() instanceof Player player) || player.level().isClientSide) {
            return;
        }
        ItemStack stack = event.getItem();
        int amount = quench(stack);
        if (amount > 0) {
            Thirst.add(player, amount);
        }
        if (stack.is(Items.POTION) && PotionUtils.getPotion(stack) == Potions.WATER
                && player.getRandom().nextFloat() < Thirst.BOTTLE_SICK_CHANCE) {
            player.addEffect(new MobEffectInstance(ModEffects.THIRST.get(), Thirst.BOTTLE_SICK_TICKS, 0));
        }
    }

    public static int quench(ItemStack stack) {
        if (stack.is(Items.POTION) && PotionUtils.getPotion(stack) == Potions.WATER) return 6;
        if (stack.is(Items.MILK_BUCKET)) return 4;
        if (stack.is(Items.MELON_SLICE) || stack.is(Items.MUSHROOM_STEW) || stack.is(Items.BEETROOT_SOUP)
                || stack.is(Items.RABBIT_STEW) || stack.is(Items.SUSPICIOUS_STEW)) return 2;
        if (stack.is(Items.SWEET_BERRIES) || stack.is(Items.GLOW_BERRIES) || stack.is(Items.APPLE)) return 1;
        return 0;
    }

    @SubscribeEvent
    public static void onLogin(PlayerEvent.PlayerLoggedInEvent event) {
        Thirst.sync(event.getEntity());
    }

    @SubscribeEvent
    public static void onRespawn(PlayerEvent.PlayerRespawnEvent event) {
        Thirst.sync(event.getEntity());
    }

    @SubscribeEvent
    public static void onChangeDimension(PlayerEvent.PlayerChangedDimensionEvent event) {
        Thirst.sync(event.getEntity());
    }

    @SubscribeEvent
    public static void onClone(PlayerEvent.Clone event) {
        if (!event.isWasDeath()) {
            Thirst.copy(event.getOriginal(), event.getEntity());
        }
    }
}
