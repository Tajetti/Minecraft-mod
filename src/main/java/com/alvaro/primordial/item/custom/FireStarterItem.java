package com.alvaro.primordial.item.custom;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BaseFireBlock;
import net.minecraft.world.level.block.CampfireBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.gameevent.GameEvent;

/**
 * Bow drill: lights a campfire, or starts a fire on a block. Unlike flint and steel it does not
 * always work: every try wears the drill and makes smoke, and only some tries catch fire.
 */
public class FireStarterItem extends Item {

    private static final float CAMPFIRE_CHANCE = 0.5F;
    private static final float FIRE_CHANCE = 0.3F;

    public FireStarterItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResult useOn(UseOnContext context) {
        Level level = context.getLevel();
        Player player = context.getPlayer();
        BlockPos pos = context.getClickedPos();
        BlockState state = level.getBlockState(pos);

        BlockPos target;
        BlockState lit;
        float chance;
        if (CampfireBlock.canLight(state)) {
            target = pos;
            lit = state.setValue(BlockStateProperties.LIT, true);
            chance = CAMPFIRE_CHANCE;
        } else {
            target = pos.relative(context.getClickedFace());
            if (!BaseFireBlock.canBePlacedAt(level, target, context.getHorizontalDirection())) {
                return InteractionResult.FAIL;
            }
            lit = BaseFireBlock.getState(level, target);
            chance = FIRE_CHANCE;
        }

        level.playSound(player, target, SoundEvents.FLINTANDSTEEL_USE, SoundSource.BLOCKS, 0.6F,
                level.getRandom().nextFloat() * 0.4F + 0.6F);
        if (level.isClientSide) {
            return InteractionResult.SUCCESS;
        }
        if (level.getRandom().nextFloat() < chance) {
            level.setBlock(target, lit, 11);
            level.gameEvent(player, GameEvent.BLOCK_CHANGE, target);
        } else {
            ((ServerLevel) level).sendParticles(ParticleTypes.SMOKE, target.getX() + 0.5, target.getY() + 0.3,
                    target.getZ() + 0.5, 6, 0.15, 0.05, 0.15, 0.01);
        }
        if (player != null) {
            context.getItemInHand().hurtAndBreak(1, player, p -> p.broadcastBreakEvent(context.getHand()));
        }
        return InteractionResult.CONSUME;
    }
}
