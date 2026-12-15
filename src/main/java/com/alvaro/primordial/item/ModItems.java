package com.alvaro.primordial.item;

import com.alvaro.primordial.PrimordialMod;
import com.alvaro.primordial.item.custom.BoiledWaterItem;
import com.alvaro.primordial.item.custom.BroomItem;
import com.alvaro.primordial.item.custom.FireStarterItem;
import com.alvaro.primordial.item.custom.HeatTotemStoneItem;
import com.alvaro.primordial.item.custom.OchrePowderItem;
import com.alvaro.primordial.item.custom.SpearItem;
import com.alvaro.primordial.item.custom.TotemShardItem;
import com.alvaro.primordial.item.custom.MoonTotemStoneItem;
import com.alvaro.primordial.item.custom.SunTotemStoneItem;
import com.alvaro.primordial.item.custom.ThunderTotemStoneItem;
import com.alvaro.primordial.item.sword.InvisibleSword;

import net.minecraft.world.item.AxeItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.PickaxeItem;
import net.minecraft.world.item.ShovelItem;
import net.minecraft.world.item.SwordItem;
import net.minecraft.world.item.Tiers;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

public class ModItems {
    public static final DeferredRegister<Item> ITEMS =
            DeferredRegister.create(ForgeRegistries.ITEMS, PrimordialMod.MODID);

    public static void register(IEventBus eventBus) {
        ITEMS.register(eventBus);
    }

    // the four Totem Stones, each holding the power of a sky Giant
    public static final RegistryObject<Item> TOTEM_STONE_SUN =
            ITEMS.register("totem_stone_sun",
                    () -> new SunTotemStoneItem(new Item.Properties().stacksTo(1)));

    public static final RegistryObject<Item> TOTEM_STONE_MOON =
            ITEMS.register("totem_stone_moon",
                    () -> new MoonTotemStoneItem(new Item.Properties().stacksTo(1)));

    public static final RegistryObject<Item> TOTEM_STONE_HEAT =
            ITEMS.register("totem_stone_heat",
                    () -> new HeatTotemStoneItem(new Item.Properties().stacksTo(1)));

    public static final RegistryObject<Item> TOTEM_STONE_THUNDER =
            ITEMS.register("totem_stone_thunder",
                    () -> new ThunderTotemStoneItem(new Item.Properties().stacksTo(1)));

    // Stone Age basics: leaves drop leaves, a leaf and a stick make a broom, sweeping gravel uncovers flint
    public static final RegistryObject<Item> LEAF =
            ITEMS.register("leaf", () -> new Item(new Item.Properties()));

    public static final RegistryObject<Item> BROOM =
            ITEMS.register("broom", () -> new BroomItem(new Item.Properties().durability(32)));

    public static final RegistryObject<Item> FLINT_SHARD =
            ITEMS.register("flint_shard", () -> new Item(new Item.Properties()));

    // first tools: knapped flint on a stick, bound with plant cord
    public static final RegistryObject<Item> PLANT_FIBER =
            ITEMS.register("plant_fiber", () -> new Item(new Item.Properties()));

    public static final RegistryObject<Item> PLANT_CORD =
            ITEMS.register("plant_cord", () -> new Item(new Item.Properties()));

    public static final RegistryObject<Item> FLINT_KNIFE =
            ITEMS.register("flint_knife", () -> new SwordItem(ModTiers.FLINT, 1, -1.8F, new Item.Properties()));

    public static final RegistryObject<Item> FLINT_AXE =
            ITEMS.register("flint_axe", () -> new AxeItem(ModTiers.FLINT, 5.0F, -3.2F, new Item.Properties()));

    public static final RegistryObject<Item> FLINT_PICKAXE =
            ITEMS.register("flint_pickaxe", () -> new PickaxeItem(ModTiers.FLINT, 1, -2.8F, new Item.Properties()));

    public static final RegistryObject<Item> FLINT_SHOVEL =
            ITEMS.register("flint_shovel", () -> new ShovelItem(ModTiers.FLINT, 1.5F, -3.0F, new Item.Properties()));

    public static final RegistryObject<Item> FLINT_SPEAR =
            ITEMS.register("flint_spear", () -> new SpearItem(new Item.Properties().durability(80)));

    public static final RegistryObject<Item> FIRE_STARTER =
            ITEMS.register("fire_starter", () -> new FireStarterItem(new Item.Properties().durability(16)));

    public static final RegistryObject<Item> BOILED_WATER =
            ITEMS.register("boiled_water", () -> new BoiledWaterItem(new Item.Properties().stacksTo(1)));

    public static final RegistryObject<Item> OCHRE_POWDER =
            ITEMS.register("ochre_powder", () -> new OchrePowderItem(new Item.Properties()));

    public static final RegistryObject<Item> TOTEM_STONE_SHARD =
            ITEMS.register("totem_stone_shard", () -> new TotemShardItem(new Item.Properties()));

    /** The Shadowless Blade (id kept from the first version of the mod). */
    public static final RegistryObject<Item> SWORD_INVISIBLE =
            ITEMS.register("sword_invisible",
                    () -> new InvisibleSword(
                            Tiers.NETHERITE,
                            10,
                            -1.4F,
                            new Item.Properties().stacksTo(1)
                    ));
}
