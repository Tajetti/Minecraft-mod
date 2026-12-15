package com.alvaro.primordial.worldgen;

import com.mojang.datafixers.util.Either;
import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureType;
import net.minecraft.world.level.levelgen.structure.pieces.StructurePiecesBuilder;
import net.minecraft.world.level.levelgen.structure.pools.JigsawPlacement;
import net.minecraft.world.level.levelgen.structure.pools.StructureTemplatePool;

import java.util.Optional;

/**
 * A single-template structure (the tribal villages) placed like a vanilla village, with two
 * cheap checks at its center point only:
 *  - it is not placed when its center is under water (sea, lake, river);
 *  - its floor is never below sea level, so the space the terrain adaptation clears around
 *    it does not fill up with water.
 * It costs one extra height sample per attempt, so /locate stays about as fast as for vanilla.
 */
public class DryLandStructure extends Structure {

    private static final int MAX_DISTANCE_FROM_CENTER = 80;

    public static final Codec<DryLandStructure> CODEC = RecordCodecBuilder.create(instance -> instance.group(
            settingsCodec(instance),
            StructureTemplatePool.CODEC.fieldOf("start_pool").forGetter(s -> s.startPool)
    ).apply(instance, DryLandStructure::new));

    private final Holder<StructureTemplatePool> startPool;

    public DryLandStructure(StructureSettings settings, Holder<StructureTemplatePool> startPool) {
        super(settings);
        this.startPool = startPool;
    }

    @Override
    protected Optional<GenerationStub> findGenerationPoint(GenerationContext context) {
        ChunkPos chunkPos = context.chunkPos();
        // projected onto the terrain like a vanilla village: the template's bottom layer (its ground)
        // replaces the top block of the terrain at the structure's center
        BlockPos start = new BlockPos(chunkPos.getMinBlockX(), 0, chunkPos.getMinBlockZ());
        Optional<GenerationStub> placed = JigsawPlacement.addPieces(context, startPool, Optional.empty(), 1, start,
                false, Optional.of(Heightmap.Types.WORLD_SURFACE_WG), MAX_DISTANCE_FROM_CENTER);
        if (placed.isEmpty()) {
            return Optional.empty();
        }
        GenerationStub stub = placed.get();
        BlockPos center = stub.position(); // y = first free block above the terrain (water counts as terrain)

        ChunkGenerator generator = context.chunkGenerator();
        int floorWithoutWater = generator.getFirstFreeHeight(center.getX(), center.getZ(),
                Heightmap.Types.OCEAN_FLOOR_WG, context.heightAccessor(), context.randomState());
        if (floorWithoutWater != center.getY()) {
            return Optional.empty(); // the center is under water
        }

        int villageFloor = center.getY() - 1;
        int seaLevel = generator.getSeaLevel();
        if (villageFloor >= seaLevel) {
            return placed;
        }
        int lift = seaLevel - villageFloor;
        StructurePiecesBuilder pieces = stub.getPiecesBuilder();
        pieces.offsetPiecesVertically(lift);
        return Optional.of(new GenerationStub(center.above(lift), Either.right(pieces)));
    }

    @Override
    public StructureType<?> type() {
        return ModStructures.DRY_LAND.get();
    }
}
