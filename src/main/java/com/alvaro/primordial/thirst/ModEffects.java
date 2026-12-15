package com.alvaro.primordial.thirst;

import com.alvaro.primordial.PrimordialMod;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectCategory;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

public class ModEffects {

    public static final DeferredRegister<MobEffect> EFFECTS =
            DeferredRegister.create(ForgeRegistries.MOB_EFFECTS, PrimordialMod.MODID);

    /** From drinking water that wasn't boiled: thirst drains several times faster while it lasts. */
    public static final RegistryObject<MobEffect> THIRST = EFFECTS.register("thirst", ThirstEffect::new);

    /** Ochre war paint: hits harder and moves faster for a while. */
    public static final RegistryObject<MobEffect> WAR_PAINT = EFFECTS.register("war_paint", () ->
            new WarPaintEffect()
                    .addAttributeModifier(Attributes.ATTACK_DAMAGE, "6f0e8b6a-4b7e-4c0a-9a8e-0c1d2e3f4a51", 2.0,
                            AttributeModifier.Operation.ADDITION)
                    .addAttributeModifier(Attributes.MOVEMENT_SPEED, "6f0e8b6a-4b7e-4c0a-9a8e-0c1d2e3f4a52", 0.1,
                            AttributeModifier.Operation.MULTIPLY_TOTAL));

    public static void register(IEventBus eventBus) {
        EFFECTS.register(eventBus);
    }

    public static class WarPaintEffect extends MobEffect {
        public WarPaintEffect() {
            super(MobEffectCategory.BENEFICIAL, 0xC75B1F);
        }
    }

    public static class ThirstEffect extends MobEffect {
        public ThirstEffect() {
            super(MobEffectCategory.HARMFUL, 0xB08A4A);
        }
    }
}
