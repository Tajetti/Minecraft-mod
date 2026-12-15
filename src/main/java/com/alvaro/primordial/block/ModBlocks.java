package com.alvaro.primordial.block;

import com.alvaro.primordial.PrimordialMod;
import com.alvaro.primordial.item.ModItems;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Supplier;

public class ModBlocks {
    public static final DeferredRegister<Block> BLOCKS =
            DeferredRegister.create(ForgeRegistries.BLOCKS, PrimordialMod.MODID);

    /** Every block of the mod, in creative tab order. */
    public static final List<RegistryObject<? extends Block>> ALL = new ArrayList<>();

    // cave stone and the cave paintings (painting on the front face)
    public static final RegistryObject<Block> CAVE_STONE = register("cave_stone",
            () -> new Block(stone()));
    public static final RegistryObject<Block> CAVE_PAINTING_MAMMOTH = register("cave_painting_mammoth",
            () -> new FacingBlock(stone()));
    public static final RegistryObject<Block> CAVE_PAINTING_HUNTER = register("cave_painting_hunter",
            () -> new FacingBlock(stone()));
    public static final RegistryObject<Block> CAVE_PAINTING_SUN = register("cave_painting_sun",
            () -> new FacingBlock(stone()));
    public static final RegistryObject<Block> CAVE_PAINTING_MOON = register("cave_painting_moon",
            () -> new FacingBlock(stone()));
    public static final RegistryObject<Block> CAVE_PAINTING_SKAAL = register("cave_painting_skaal",
            () -> new FacingBlock(stone()));

    // carved stone and the four symbols of the Giants (symbol on the front face)
    public static final RegistryObject<Block> CARVED_STONE = register("carved_stone",
            () -> new Block(stone()));
    public static final RegistryObject<Block> CARVED_STONE_SUN = register("carved_stone_sun",
            () -> new FacingBlock(stone()));
    public static final RegistryObject<Block> CARVED_STONE_MOON = register("carved_stone_moon",
            () -> new FacingBlock(stone()));
    public static final RegistryObject<Block> CARVED_STONE_FIRE = register("carved_stone_fire",
            () -> new FacingBlock(stone()));
    public static final RegistryObject<Block> CARVED_STONE_THUNDER = register("carved_stone_thunder",
            () -> new FacingBlock(stone()));

    // thatch roofing
    public static final RegistryObject<Block> THATCH = register("thatch",
            () -> new Block(thatch()));
    public static final RegistryObject<Block> THATCH_STAIRS = register("thatch_stairs",
            () -> new StairBlock(() -> THATCH.get().defaultBlockState(), thatch()));
    public static final RegistryObject<Block> THATCH_SLAB = register("thatch_slab",
            () -> new SlabBlock(thatch()));

    private static BlockBehaviour.Properties stone() {
        return BlockBehaviour.Properties.copy(Blocks.STONE);
    }

    private static BlockBehaviour.Properties thatch() {
        return BlockBehaviour.Properties.copy(Blocks.HAY_BLOCK);
    }

    private static <T extends Block> RegistryObject<T> register(String name, Supplier<T> block) {
        RegistryObject<T> registered = BLOCKS.register(name, block);
        ModItems.ITEMS.register(name, () -> new BlockItem(registered.get(), new Item.Properties()));
        ALL.add(registered);
        return registered;
    }

    public static void register(IEventBus eventBus) {
        BLOCKS.register(eventBus);
    }
}
