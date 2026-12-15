package com.alvaro.primordial.entity;

import com.alvaro.primordial.item.ModItems;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.AbstractArrow;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.enchantment.EnchantmentHelper;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

/**
 * A thrown flint spear. Flies like an arrow, hits once, then lies stuck in the ground (or drops from
 * the target) waiting to be picked up again: it never despawns while it can be picked up.
 */
public class ThrownSpear extends AbstractArrow {

    public static final float THROWN_DAMAGE = 6.0F;

    private static final EntityDataAccessor<ItemStack> SPEAR =
            SynchedEntityData.defineId(ThrownSpear.class, EntityDataSerializers.ITEM_STACK);

    private boolean dealtDamage;

    public ThrownSpear(EntityType<? extends ThrownSpear> type, Level level) {
        super(type, level);
    }

    public ThrownSpear(Level level, LivingEntity thrower, ItemStack spear) {
        super(ModEntities.THROWN_SPEAR.get(), thrower, level);
        entityData.set(SPEAR, spear.copy());
    }

    @Override
    protected void defineSynchedData() {
        super.defineSynchedData();
        entityData.define(SPEAR, new ItemStack(ModItems.FLINT_SPEAR.get()));
    }

    /** The spear item as it was thrown (damage, enchantments), also used to draw it. */
    public ItemStack getSpear() {
        return entityData.get(SPEAR);
    }

    @Override
    protected ItemStack getPickupItem() {
        return getSpear().copy();
    }

    @Override
    @Nullable
    protected EntityHitResult findHitEntity(Vec3 from, Vec3 to) {
        return dealtDamage ? null : super.findHitEntity(from, to);
    }

    @Override
    protected void onHitEntity(EntityHitResult result) {
        Entity target = result.getEntity();
        float damage = THROWN_DAMAGE;
        if (target instanceof LivingEntity living) {
            damage += EnchantmentHelper.getDamageBonus(getSpear(), living.getMobType());
        }
        Entity owner = getOwner();
        DamageSource source = damageSources().trident(this, owner == null ? this : owner);
        dealtDamage = true;
        if (target.hurt(source, damage) && target instanceof LivingEntity living && owner instanceof LivingEntity attacker) {
            EnchantmentHelper.doPostHurtEffects(living, attacker);
            EnchantmentHelper.doPostDamageEffects(attacker, living);
            doPostHurtEffects(living);
        }
        setDeltaMovement(getDeltaMovement().multiply(-0.01, -0.1, -0.01));
        playSound(SoundEvents.TRIDENT_HIT, 1.0F, 1.0F);
    }

    @Override
    protected SoundEvent getDefaultHitGroundSoundEvent() {
        return SoundEvents.TRIDENT_HIT_GROUND;
    }

    @Override
    public void playerTouch(Player player) {
        if (ownedBy(player) || getOwner() == null) {
            super.playerTouch(player);
        }
    }

    @Override
    protected void tickDespawn() {
        if (pickup != Pickup.ALLOWED) {
            super.tickDespawn();
        }
    }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        tag.put("Spear", getSpear().save(new CompoundTag()));
        tag.putBoolean("DealtDamage", dealtDamage);
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        if (tag.contains("Spear")) {
            entityData.set(SPEAR, ItemStack.of(tag.getCompound("Spear")));
        }
        dealtDamage = tag.getBoolean("DealtDamage");
    }
}
