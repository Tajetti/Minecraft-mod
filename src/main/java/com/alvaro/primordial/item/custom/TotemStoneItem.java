package com.alvaro.primordial.item.custom;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import org.jetbrains.annotations.Nullable;

import java.util.List;

/**
 * A Totem Stone: holds the power of one sky Giant. Shimmers like an enchanted item and its
 * tooltip names the Giant (lang key "<item>.giant") and what the stone does ("<item>.power").
 */
public abstract class TotemStoneItem extends Item {

    protected TotemStoneItem(Properties properties) {
        super(properties);
    }

    @Override
    public boolean isFoil(ItemStack stack) {
        return true;
    }

    @Override
    public void appendHoverText(ItemStack stack, @Nullable Level level, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatable(getDescriptionId() + ".giant").withStyle(ChatFormatting.GOLD));
        tooltip.add(Component.translatable(getDescriptionId() + ".power").withStyle(ChatFormatting.GRAY));
    }
}
