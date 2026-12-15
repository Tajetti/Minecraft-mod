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
                        output.accept(ModItems.STORM_AMULET.get());
                        output.accept(ModItems.SUMMER_AMULET.get());
                        output.accept(ModItems.NIGHT_AMULET.get());
                        output.accept(ModItems.DAY_AMULET.get());
                        ModBlocks.ALL.forEach(block -> output.accept(block.get()));
                    })
                    .build());

    public static void register(IEventBus eventBus) {
        CREATIVE_MODE_TABS.register(eventBus);
    }
}
