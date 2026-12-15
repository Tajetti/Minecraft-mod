package com.alvaro.primordial.block;

import com.alvaro.primordial.PrimordialMod;
import com.alvaro.primordial.item.ModItems;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.util.valueproviders.UniformInt;
import net.minecraft.world.level.block.CarpetBlock;
import net.minecraft.world.level.block.DropExperienceBlock;
import net.minecraft.world.level.block.RotatedPillarBlock;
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

    // aged stone for ruins
    public static final RegistryObject<Block> CAVE_STONE_MOSSY = register("cave_stone_mossy",
            () -> new Block(stone()));
    public static final RegistryObject<Block> CAVE_STONE_CRACKED = register("cave_stone_cracked",
            () -> new Block(stone()));
    public static final RegistryObject<Block> CARVED_STONE_MOSSY = register("carved_stone_mossy",
            () -> new Block(stone()));
    public static final RegistryObject<Block> CARVED_STONE_CRACKED = register("carved_stone_cracked",
            () -> new Block(stone()));

    // tribal totems: one carved face per tribe (face on the front), and the plain pole
    public static final RegistryObject<Block> TOTEM_POLE = register("totem_pole",
            () -> new RotatedPillarBlock(wood()));
    public static final RegistryObject<Block> TOTEM_SUN = register("totem_sun",
            () -> new TotemFaceBlock(wood()));
    public static final RegistryObject<Block> TOTEM_MOON = register("totem_moon",
            () -> new TotemFaceBlock(wood()));
    public static final RegistryObject<Block> TOTEM_FIRE = register("totem_fire",
            () -> new TotemFaceBlock(wood()));
    public static final RegistryObject<Block> TOTEM_THUNDER = register("totem_thunder",
            () -> new TotemFaceBlock(wood()));
    public static final RegistryObject<Block> TOTEM_HUNTER = register("totem_hunter",
            () -> new TotemFaceBlock(wood()));

    // hut materials
    public static final RegistryObject<Block> FUR_RUG = register("fur_rug",
            () -> new CarpetBlock(BlockBehaviour.Properties.copy(Blocks.BROWN_CARPET)));
    public static final RegistryObject<Block> WATTLE_AND_DAUB = register("wattle_and_daub",
            () -> new Block(BlockBehaviour.Properties.copy(Blocks.PACKED_MUD)));
    public static final RegistryObject<Block> DRYING_RACK = register("drying_rack",
            () -> new RackBlock(wood()));
    public static final RegistryObject<Block> SPEAR_RACK = register("spear_rack",
            () -> new RackBlock(wood()));

    // remains: a skeleton tied to a wooden cross (two blocks tall), a fallen winged totem and loose bones
    public static final RegistryObject<Block> SKELETON_CROSS = register("skeleton_cross",
            () -> new DecorBlock(wood(), 2, 0, 2, 14, 16, 14));
    public static final RegistryObject<Block> FALLEN_WINGED_TOTEM = register("fallen_winged_totem",
            () -> new DecorBlock(wood(), 0, 0, 2, 16, 12, 14));
    public static final RegistryObject<Block> WINGED_TOTEM = register("winged_totem",
            () -> new DecorBlock(wood(), 0, 0, 0, 16, 16, 16));
    public static final RegistryObject<Block> LOOSE_BONE = register("loose_bone",
            () -> new DecorBlock(BlockBehaviour.Properties.copy(Blocks.BONE_BLOCK).noCollission().instabreak(),
                    1, 0, 1, 15, 2, 15));

    // ochre ore (Ochre Powder for war paint): in stone and deepslate, most common in the badlands
    public static final RegistryObject<Block> OCHRE_ORE = register("ochre_ore",
            () -> new DropExperienceBlock(BlockBehaviour.Properties.copy(Blocks.COPPER_ORE), UniformInt.of(1, 3)));
    public static final RegistryObject<Block> DEEPSLATE_OCHRE_ORE = register("deepslate_ochre_ore",
            () -> new DropExperienceBlock(BlockBehaviour.Properties.copy(Blocks.DEEPSLATE_COPPER_ORE), UniformInt.of(1, 3)));

    private static BlockBehaviour.Properties wood() {
        return BlockBehaviour.Properties.copy(Blocks.SPRUCE_PLANKS);
    }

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
