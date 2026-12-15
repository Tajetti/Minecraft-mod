package com.alvaro.primordial.item;

import com.alvaro.primordial.PrimordialMod;
import com.alvaro.primordial.block.ModBlocks;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.RegistryObject;

public class ModCreativeModeTabs {
    public static final DeferredRegister<CreativeModeTab> CREATIVE_MODE_TABS =
            DeferredRegister.create(Registries.CREATIVE_MODE_TAB, PrimordialMod.MODID);

    public static final RegistryObject<CreativeModeTab> PRIMORDIAL_TAB = CREATIVE_MODE_TABS.register("primordial_tab",
            () -> CreativeModeTab.builder()
                    .title(Component.translatable("creativetab.primordial"))
                    .icon(() -> ModItems.SWORD_INVISIBLE.get().getDefaultInstance())
                    .displayItems((parameters, output) -> {
                        output.accept(ModItems.SWORD_INVISIBLE.get());
                        output.accept(ModItems.LEAF.get());
                        output.accept(ModItems.BROOM.get());
                        output.accept(ModItems.FLINT_SHARD.get());
                        output.accept(ModItems.PLANT_FIBER.get());
                        output.accept(ModItems.PLANT_CORD.get());
                        output.accept(ModItems.FLINT_KNIFE.get());
                        output.accept(ModItems.FLINT_AXE.get());
                        output.accept(ModItems.FLINT_PICKAXE.get());
                        output.accept(ModItems.FLINT_SHOVEL.get());
                        output.accept(ModItems.FLINT_SPEAR.get());
                        output.accept(ModItems.FIRE_STARTER.get());
                        output.accept(ModItems.BOILED_WATER.get());
                        output.accept(ModItems.OCHRE_POWDER.get());
                        output.accept(ModItems.TOTEM_STONE_SHARD.get());
                        output.accept(ModItems.TOTEM_STONE_SUN.get());
                        output.accept(ModItems.TOTEM_STONE_MOON.get());
                        output.accept(ModItems.TOTEM_STONE_HEAT.get());
                        output.accept(ModItems.TOTEM_STONE_THUNDER.get());
                        ModBlocks.ALL.forEach(block -> output.accept(block.get()));
                    })
                    .build());

    public static void register(IEventBus eventBus) {
        CREATIVE_MODE_TABS.register(eventBus);
    }
}
