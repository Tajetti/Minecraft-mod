package com.alvaro.primordial.block;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A see-through decoration with its own 3D model that turns towards the player who places it.
 * The outline is given for the model as built (front facing north) and turned for east/west.
 */
public class DecorBlock extends FacingBlock {

    private final VoxelShape facingNorthSouth;
    private final VoxelShape facingEastWest;

    /** x1..z2 in pixels (0..16), for the block facing north. */
    public DecorBlock(Properties properties, double x1, double y1, double z1, double x2, double y2, double z2) {
        super(properties.noOcclusion());
        this.facingNorthSouth = Block.box(x1, y1, z1, x2, y2, z2);
        this.facingEastWest = Block.box(z1, y1, x1, z2, y2, x2);
    }

    @Override
    public VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return state.getValue(FACING).getAxis() == Direction.Axis.Z ? facingNorthSouth : facingEastWest;
    }
}
