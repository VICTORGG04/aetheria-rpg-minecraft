package com.aetheria.entity;

import java.util.List;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.attribute.DefaultAttributeContainer;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.boss.BossBar;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.World;

/**
 * Golem Ancestral — Colosso Rúnico (450 HP, 36-cube 3D boss).
 * Special powers: Seismic Slam & Runic Barrier.
 */
public class AncientGolemEntity extends AetheriaBossEntity {
    public AncientGolemEntity(EntityType<? extends HostileEntity> entityType, World world) {
        super(entityType, world, Text.literal("§6Golem Ancestral §7— Colosso Rúnico"), BossBar.Color.YELLOW);
    }

    public static DefaultAttributeContainer.Builder createAttributes() {
        return HostileEntity.createHostileAttributes()
                .add(EntityAttributes.MAX_HEALTH, 450.0)
                .add(EntityAttributes.MOVEMENT_SPEED, 0.22)
                .add(EntityAttributes.ATTACK_DAMAGE, 13.0)
                .add(EntityAttributes.KNOCKBACK_RESISTANCE, 0.90)
                .add(EntityAttributes.ARMOR, 10.0)
                .add(EntityAttributes.FOLLOW_RANGE, 36.0);
    }

    @Override
    protected int beginTelegraphPower(ServerWorld world, int powerIndex, List<ServerPlayerEntity> nearby) {
        Vec3d pos = this.getPos();
        if (powerIndex == 0) {
            this.warnNearbyPlayers(nearby,
                    "§6⚠ [Golem Ancestral] §eErgue o Martelo Sísmico! Afaste-se!",
                    "§6⚠ MARTELO SÍSMICO — AFASTE-SE!");
            this.spawnParticleRing(world, pos, 8.5, 28, ParticleTypes.CRIT, 0.5);
            this.playBossSound(world, SoundEvents.ENTITY_IRON_GOLEM_ATTACK, 1.3F, 0.70F);
            return 30;
        } else {
            this.warnNearbyPlayers(nearby,
                    "§6⚠ [Golem Ancestral] §bAtiva Barreira Rúnica!",
                    "§b⚠ BARREIRA RÚNICA!");
            this.spawnParticleRing(world, pos, 6.0, 24, ParticleTypes.END_ROD, 1.2);
            this.playBossSound(world, SoundEvents.BLOCK_BEACON_ACTIVATE, 1.2F, 1.10F);
            return 22;
        }
    }

    @Override
    protected void tickTelegraphVisuals(ServerWorld world, int powerIndex, int ticksRemaining) {
        if (ticksRemaining % 6 == 0) {
            if (powerIndex == 0) {
                this.spawnParticleRing(world, this.getPos(), 8.5, 16, ParticleTypes.CRIT, 0.35);
            } else {
                this.spawnParticleRing(world, this.getPos(), 5.5, 14, ParticleTypes.END_ROD, 1.2);
            }
        }
    }

    @Override
    protected void executeSpecialPower(ServerWorld world, int powerIndex) {
        Vec3d pos = this.getPos();
        if (powerIndex == 0) {
            // Seismic Slam
            this.spawnParticleRing(world, pos, 8.5, 32, ParticleTypes.EXPLOSION, 0.5);
            this.spawnParticleRing(world, pos, 5.0, 20, ParticleTypes.CAMPFIRE_COSY_SMOKE, 0.4);
            this.playBossSound(world, SoundEvents.ENTITY_DRAGON_FIREBALL_EXPLODE, 1.2F, 0.75F);
            for (ServerPlayerEntity p : this.getNearbyPlayers(world, 9.0)) {
                p.damage(world, this.getDamageSources().mobAttack(this), 11.0F);
                this.applyRadialKnockback(p, pos, 1.45, 0.55);
                p.addStatusEffect(new StatusEffectInstance(StatusEffects.SLOWNESS, 80, 1));
            }
        } else {
            // Runic Barrier
            this.addStatusEffect(new StatusEffectInstance(StatusEffects.RESISTANCE, 100, 2));
            this.spawnParticleRing(world, pos, 6.8, 28, ParticleTypes.END_ROD, 1.2);
            this.playBossSound(world, SoundEvents.ENTITY_EVOKER_CAST_SPELL, 1.2F, 0.90F);
            for (ServerPlayerEntity p : this.getNearbyPlayers(world, 7.2)) {
                p.damage(world, this.getDamageSources().magic(), 6.0F);
                this.applyRadialKnockback(p, pos, 1.60, 0.45);
            }
        }
    }

    @Override
    protected void dropBossLoot(ServerWorld world) {
        this.dropCustomItem(world, "runic_hammer", 1);
        this.dropCustomItem(world, "mithril_ingot", 6);
        this.dropCustomItem(world, "ambar", 6);
        this.dropCustomItem(world, "runestone_block", 8);
    }
}
