package com.aetheria.entity;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.ai.goal.ActiveTargetGoal;
import net.minecraft.entity.ai.goal.LookAroundGoal;
import net.minecraft.entity.ai.goal.LookAtEntityGoal;
import net.minecraft.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.entity.ai.goal.RevengeGoal;
import net.minecraft.entity.ai.goal.SwimGoal;
import net.minecraft.entity.ai.goal.WanderAroundFarGoal;
import net.minecraft.entity.boss.BossBar;
import net.minecraft.entity.boss.ServerBossBar;
import net.minecraft.entity.damage.DamageSource;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.particle.ParticleEffect;
import net.minecraft.registry.Registries;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvent;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.Box;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.World;

/**
 * Base class for all 4 monumental Aetheria RPG 3D bosses:
 * provides ServerBossBar tracking, telegraphed 2-skill special-power state machine,
 * particle/sound helpers, and safe mythic loot drops via Registries.ITEM.
 */
public abstract class AetheriaBossEntity extends HostileEntity {
    protected final ServerBossBar bossBar;
    protected int powerCooldownTicks = 90;
    protected int pendingTelegraphTicks = 0;
    protected int pendingPowerIndex = -1;
    protected int nextSkillToggle = 0;
    protected final List<Vec3d> markedPositions = new ArrayList<>();
    protected double aimedAngle = 0.0;

    protected AetheriaBossEntity(EntityType<? extends HostileEntity> entityType, World world,
                                 Text bossTitle, BossBar.Color barColor) {
        super(entityType, world);
        this.bossBar = new ServerBossBar(bossTitle, barColor, BossBar.Style.NOTCHED_10);
        this.experiencePoints = 120;
    }

    @Override
    protected void initGoals() {
        this.goalSelector.add(0, new SwimGoal(this));
        this.goalSelector.add(2, new MeleeAttackGoal(this, 1.05, true));
        this.goalSelector.add(5, new WanderAroundFarGoal(this, 0.8));
        this.goalSelector.add(6, new LookAtEntityGoal(this, PlayerEntity.class, 24.0F));
        this.goalSelector.add(7, new LookAroundGoal(this));

        this.targetSelector.add(1, new RevengeGoal(this));
        this.targetSelector.add(2, new ActiveTargetGoal<>(this, PlayerEntity.class, true));
    }

    @Override
    public boolean cannotDespawn() {
        return true;
    }

    @Override
    public void onStartedTrackingBy(ServerPlayerEntity player) {
        super.onStartedTrackingBy(player);
        this.bossBar.addPlayer(player);
    }

    @Override
    public void onStoppedTrackingBy(ServerPlayerEntity player) {
        super.onStoppedTrackingBy(player);
        this.bossBar.removePlayer(player);
    }

    @Override
    public void tick() {
        super.tick();
        if (this.getWorld() instanceof ServerWorld serverWorld) {
            this.bossBar.setPercent(Math.max(0.0F, Math.min(1.0F, this.getHealth() / this.getMaxHealth())));
            if (this.isAlive()) {
                this.tickBossSpecialPowers(serverWorld);
            }
        }
    }

    private void tickBossSpecialPowers(ServerWorld world) {
        if (this.pendingTelegraphTicks > 0) {
            this.pendingTelegraphTicks--;
            this.tickTelegraphVisuals(world, this.pendingPowerIndex, this.pendingTelegraphTicks);
            if (this.pendingTelegraphTicks == 0) {
                int idx = this.pendingPowerIndex;
                this.pendingPowerIndex = -1;
                this.executeSpecialPower(world, idx);
                this.markedPositions.clear();
            }
            return;
        }

        if (this.powerCooldownTicks > 0) {
            this.powerCooldownTicks--;
            return;
        }

        List<ServerPlayerEntity> nearby = this.getNearbyPlayers(world, 22.0);
        if (nearby.isEmpty()) {
            this.powerCooldownTicks = 30;
            return;
        }

        int powerIndex = this.nextSkillToggle % 2;
        this.nextSkillToggle++;
        int telegraphTicks = this.beginTelegraphPower(world, powerIndex, nearby);
        if (telegraphTicks > 0) {
            this.pendingPowerIndex = powerIndex;
            this.pendingTelegraphTicks = telegraphTicks;
            this.powerCooldownTicks = this.getPowerCooldown(powerIndex);
        } else {
            this.powerCooldownTicks = 60;
        }
    }

    protected abstract int beginTelegraphPower(ServerWorld world, int powerIndex, List<ServerPlayerEntity> nearby);

    protected void tickTelegraphVisuals(ServerWorld world, int powerIndex, int ticksRemaining) {
    }

    protected abstract void executeSpecialPower(ServerWorld world, int powerIndex);

    protected int getPowerCooldown(int powerIndex) {
        return powerIndex == 0 ? 150 : 165;
    }

    protected abstract void dropBossLoot(ServerWorld world);

    @Override
    public void onDeath(DamageSource damageSource) {
        super.onDeath(damageSource);
        if (this.getWorld() instanceof ServerWorld serverWorld) {
            this.bossBar.clearPlayers();
            this.dropBossLoot(serverWorld);
        }
    }

    protected List<ServerPlayerEntity> getNearbyPlayers(ServerWorld world, double radius) {
        Box box = this.getBoundingBox().expand(radius);
        List<ServerPlayerEntity> result = new ArrayList<>();
        for (ServerPlayerEntity p : world.getEntitiesByClass(ServerPlayerEntity.class, box,
                player -> player.isAlive() && !player.isSpectator() && !player.isCreative())) {
            if (p.squaredDistanceTo(this) <= radius * radius) {
                result.add(p);
            }
        }
        return result;
    }

    protected void warnNearbyPlayers(List<ServerPlayerEntity> players, String chatText, String actionBarText) {
        Text chat = Text.literal(chatText);
        Text bar = Text.literal(actionBarText);
        for (ServerPlayerEntity p : players) {
            p.sendMessage(chat, false);
            p.sendMessage(bar, true);
        }
    }

    protected void playBossSound(ServerWorld world, SoundEvent sound, float volume, float pitch) {
        world.playSound(null, this.getX(), this.getY(), this.getZ(), sound, SoundCategory.HOSTILE, volume, pitch);
    }

    protected void spawnParticleRing(ServerWorld world, Vec3d center, double radius, int count,
                                     ParticleEffect particle, double yOffset) {
        for (int i = 0; i < count; i++) {
            double angle = (i / (double) count) * Math.PI * 2.0;
            double px = center.x + Math.cos(angle) * radius;
            double py = center.y + yOffset;
            double pz = center.z + Math.sin(angle) * radius;
            world.spawnParticles(particle, px, py, pz, 1, 0.05, 0.05, 0.05, 0.01);
        }
    }

    protected void spawnParticlePillar(ServerWorld world, Vec3d base, double height, int steps,
                                       ParticleEffect particle) {
        for (int i = 0; i <= steps; i++) {
            double y = base.y + (height * i / (double) steps);
            world.spawnParticles(particle, base.x, y, base.z, 3, 0.25, 0.1, 0.25, 0.02);
        }
    }

    protected void applyRadialKnockback(LivingEntity target, Vec3d origin, double horizontal, double vertical) {
        double dx = target.getX() - origin.x;
        double dz = target.getZ() - origin.z;
        double len = Math.max(0.01, Math.hypot(dx, dz));
        target.addVelocity((dx / len) * horizontal, vertical, (dz / len) * horizontal);
        target.velocityModified = true;
    }

    protected void dropCustomItem(ServerWorld world, String itemPath, int count) {
        Item item = Registries.ITEM.get(Identifier.of("aetheria", itemPath));
        if (item != Items.AIR && count > 0) {
            this.dropStack(world, new ItemStack(item, count));
        }
    }
}
