package com.alvaro.primordial.item.custom;

import com.alvaro.primordial.thirst.ModEffects;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import org.joml.Vector3f;
import org.jetbrains.annotations.Nullable;

import java.util.List;

/** Ochre powder: right click to paint your face for war (War Paint effect). Also a dye. */
public class OchrePowderItem extends Item {

    public static final int WAR_PAINT_TICKS = 3 * 60 * 20;
    private static final int COOLDOWN_TICKS = 100;
    private static final DustParticleOptions OCHRE_DUST = new DustParticleOptions(new Vector3f(0.78F, 0.36F, 0.12F), 1.0F);

    public OchrePowderItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (player.getCooldowns().isOnCooldown(this)) {
            return InteractionResultHolder.fail(stack);
        }
        level.playSound(player, player.blockPosition(), SoundEvents.DYE_USE, SoundSource.PLAYERS, 1.0F, 0.8F);
        if (!level.isClientSide) {
            player.addEffect(new MobEffectInstance(ModEffects.WAR_PAINT.get(), WAR_PAINT_TICKS, 0));
            ((ServerLevel) level).sendParticles(OCHRE_DUST, player.getX(), player.getEyeY(), player.getZ(),
                    12, 0.25, 0.15, 0.25, 0.0);
            if (!player.getAbilities().instabuild) {
                stack.shrink(1);
            }
            player.getCooldowns().addCooldown(this, COOLDOWN_TICKS);
        }
        return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
    }

    @Override
    public void appendHoverText(ItemStack stack, @Nullable Level level, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatable(getDescriptionId() + ".hint").withStyle(ChatFormatting.GRAY));
    }
}
