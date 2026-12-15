package com.alvaro.primordial.thirst;

import com.alvaro.primordial.PrimordialMod;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectCategory;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

public class ModEffects {

    public static final DeferredRegister<MobEffect> EFFECTS =
            DeferredRegister.create(ForgeRegistries.MOB_EFFECTS, PrimordialMod.MODID);

    /** From drinking water that wasn't boiled: thirst drains several times faster while it lasts. */
    public static final RegistryObject<MobEffect> THIRST = EFFECTS.register("thirst", ThirstEffect::new);

    public static void register(IEventBus eventBus) {
        EFFECTS.register(eventBus);
    }

    public static class ThirstEffect extends MobEffect {
        public ThirstEffect() {
            super(MobEffectCategory.HARMFUL, 0xB08A4A);
        }
    }
}
