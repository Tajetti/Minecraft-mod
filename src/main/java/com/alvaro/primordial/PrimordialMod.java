package com.alvaro.primordial;

import com.alvaro.primordial.block.ModBlocks;
import com.alvaro.primordial.entity.ModEntities;
import com.alvaro.primordial.item.ModCreativeModeTabs;
import com.alvaro.primordial.item.ModItems;
import com.alvaro.primordial.network.ModNetwork;
import com.alvaro.primordial.thirst.ModEffects;
import com.alvaro.primordial.worldgen.ModStructures;
import com.mojang.logging.LogUtils;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import org.slf4j.Logger;

@Mod(PrimordialMod.MODID)
public class PrimordialMod {

    public static final String MODID = "primordial";
    private static final Logger LOGGER = LogUtils.getLogger();

    public PrimordialMod() {

        IEventBus modEventBus = FMLJavaModLoadingContext.get().getModEventBus();

        ModItems.register(modEventBus);
        ModBlocks.register(modEventBus);
        ModEntities.register(modEventBus);
        ModCreativeModeTabs.register(modEventBus);
        ModStructures.register(modEventBus);
        ModEffects.register(modEventBus);
        ModNetwork.register();

        MinecraftForge.EVENT_BUS.register(this);

    }
}