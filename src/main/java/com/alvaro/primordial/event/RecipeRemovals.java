package com.alvaro.primordial.event;

import com.alvaro.primordial.PrimordialMod;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.server.packs.resources.SimplePreparableReloadListener;
import net.minecraft.util.profiling.ProfilerFiller;
import net.minecraft.world.item.crafting.RecipeManager;
import net.minecraftforge.event.AddReloadListenerEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

import java.util.Set;

/**
 * Removes vanilla recipes the Stone Age progression replaces: the wooden tools (the first tools are
 * flint). Forge ships its own version of these recipe files and loads it after mods, so they can't
 * be turned off with a data file; they are taken out right after all recipes are loaded instead.
 */
@Mod.EventBusSubscriber(modid = PrimordialMod.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE)
public class RecipeRemovals {

    private static final Set<ResourceLocation> REMOVED = Set.of(
            new ResourceLocation("wooden_pickaxe"), new ResourceLocation("wooden_axe"),
            new ResourceLocation("wooden_shovel"), new ResourceLocation("wooden_hoe"),
            new ResourceLocation("wooden_sword"));

    @SubscribeEvent
    public static void onAddReloadListeners(AddReloadListenerEvent event) {
        RecipeManager recipes = event.getServerResources().getRecipeManager();
        // added listeners run after the vanilla ones, so the recipes are already loaded here
        event.addListener(new SimplePreparableReloadListener<Void>() {
            @Override
            protected Void prepare(ResourceManager resourceManager, ProfilerFiller profiler) {
                return null;
            }

            @Override
            protected void apply(Void nothing, ResourceManager resourceManager, ProfilerFiller profiler) {
                recipes.replaceRecipes(recipes.getRecipes().stream()
                        .filter(recipe -> !REMOVED.contains(recipe.getId()))
                        .toList());
            }
        });
    }
}
