package com.alvaro.primordial.worldgen;

import com.alvaro.primordial.PrimordialMod;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.level.levelgen.structure.StructureType;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.RegistryObject;

public class ModStructures {

    public static final DeferredRegister<StructureType<?>> STRUCTURE_TYPES =
            DeferredRegister.create(Registries.STRUCTURE_TYPE, PrimordialMod.MODID);

    /** Used in data/primordial/worldgen/structure/*.json as "type": "primordial:dry_land". */
    public static final RegistryObject<StructureType<DryLandStructure>> DRY_LAND =
            STRUCTURE_TYPES.register("dry_land", () -> () -> DryLandStructure.CODEC);

    public static void register(IEventBus eventBus) {
        STRUCTURE_TYPES.register(eventBus);
    }
}
