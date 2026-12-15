package com.alvaro.primordial.item.custom;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;

public class HeatTotemStoneItem extends TotemStoneItem {
    public static final int COOLDOWN_TICKS = 60;
    private static final int RADIUS = 10;
    private static final int IGNITE_SECONDS = 4;

    public HeatTotemStoneItem(Properties properties){ super(properties); }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand)
    {
        ItemStack stack = player.getItemInHand(hand);

        if(level.isClientSide) {
            return InteractionResultHolder.success(stack);
        }

        Item item = stack.getItem();

        if(player.getCooldowns().isOnCooldown(item)) {
            return InteractionResultHolder.fail(stack);
        }

        ServerLevel serverLevel = (ServerLevel) level;

        meltAround(serverLevel, player.blockPosition());
        igniteEntitiesAround(serverLevel, player);
        playFeedback(serverLevel, player);

        player.getCooldowns().addCooldown(item, COOLDOWN_TICKS);

        return InteractionResultHolder.success(stack);
    }

    private void playFeedback(ServerLevel level, Player player) {
        level.playSound(null, player.blockPosition(), SoundEvents.FIRECHARGE_USE,
                SoundSource.PLAYERS, 1.0F, 1.0F);

        level.sendParticles(ParticleTypes.FLAME,
                player.getX(), player.getY() + 1.0, player.getZ(),
                40, 1.5, 1.0, 1.5, 0.02);
    }

    private void meltAround(ServerLevel level, BlockPos center) {
        BlockPos.betweenClosed(
                center.offset(-RADIUS, -RADIUS, -RADIUS),
                center.offset(RADIUS, RADIUS, RADIUS)
        ).forEach(pos -> {
            BlockState state = level.getBlockState(pos);
            Block block = state.getBlock();

            if (block == Blocks.SNOW) {
                level.removeBlock(pos, false);
            } else if (block == Blocks.SNOW_BLOCK) {
                level.setBlockAndUpdate(pos, Blocks.AIR.defaultBlockState());
            } else if (block == Blocks.ICE || block == Blocks.FROSTED_ICE
                    || block == Blocks.PACKED_ICE || block == Blocks.BLUE_ICE) {
                level.setBlockAndUpdate(pos, Blocks.WATER.defaultBlockState());
            }
        });
    }

    private void igniteEntitiesAround(ServerLevel level, Player player) {
        AABB area = player.getBoundingBox().inflate(RADIUS);

        level.getEntitiesOfClass(LivingEntity.class, area, entity -> entity != player)
                .forEach(entity -> entity.setSecondsOnFire(IGNITE_SECONDS));
    }
}
