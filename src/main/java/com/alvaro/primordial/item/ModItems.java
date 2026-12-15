package com.alvaro.primordial.item;

import com.alvaro.primordial.PrimordialMod;
import com.alvaro.primordial.item.custom.HeatTotemStoneItem;
import com.alvaro.primordial.item.custom.MoonTotemStoneItem;
import com.alvaro.primordial.item.custom.SunTotemStoneItem;
import com.alvaro.primordial.item.custom.ThunderTotemStoneItem;
import com.alvaro.primordial.item.sword.InvisibleSword;

import net.minecraft.world.item.Item;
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

    public static final RegistryObject<Item> SWORD_INVISIBLE =
            ITEMS.register("sword_invisible",
                    () -> new InvisibleSword(
                            Tiers.NETHERITE,
                            10,
                            -1.4F,
                            new Item.Properties().stacksTo(1)
                    ));
}
