package com.aetheria.rpg;

import com.aetheria.network.HitDamagePayload;
import com.aetheria.network.ModNetworking;
import com.aetheria.registry.CustomArmorItem;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.minecraft.entity.Entity;
import net.minecraft.entity.EquipmentSlot;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.damage.DamageSource;
import net.minecraft.entity.damage.DamageTypes;
import net.minecraft.entity.effect.StatusEffect;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.item.ItemStack;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.registry.Registries;
import net.minecraft.registry.entry.RegistryEntry;
import net.minecraft.registry.tag.DamageTypeTags;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.Box;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.World;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Gerencia bônus exclusivos de conjuntos de armadura (8 classes x 3 tiers + 7 conjuntos avulsos),
 * integração com todos os nós de combate/defesa da Árvore de Talentos v4.3 e broadcast de HitDamagePayload.
 */
public final class ArmorSetEffects {

    private static final EquipmentSlot[] ARMOR_SLOTS = {
            EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET
    };

    private static boolean callbacksRegistered = false;
    private static final ThreadLocal<Boolean> IN_EXTRA_DAMAGE = ThreadLocal.withInitial(() -> Boolean.FALSE);
    private static final ThreadLocal<Boolean> IN_REDUCED_DAMAGE = ThreadLocal.withInitial(() -> Boolean.FALSE);
    private static final ThreadLocal<CustomHitContext> CUSTOM_HIT_CTX = new ThreadLocal<>();

    private record CustomHitContext(byte elementKind, boolean crit) {
    }

    private ArmorSetEffects() {
    }

    public static void registerCombatCallbacks() {
        if (callbacksRegistered) {
            return;
        }
        callbacksRegistered = true;

        // 1) ALLOW_DAMAGE: Esquiva (SHADOW_REFLEX) e Redução Elemental (ELEMENTAL_SHIELD)
        ServerLivingEntityEvents.ALLOW_DAMAGE.register((LivingEntity entity, DamageSource source, float amount) -> {
            if (amount <= 0.0f || IN_REDUCED_DAMAGE.get() || IN_EXTRA_DAMAGE.get()) {
                return true;
            }
            if (!(entity instanceof ServerPlayerEntity player) || player.isCreative() || player.isSpectator()) {
                return true;
            }
            if (player.getServer() == null) {
                return true;
            }

            PlayerRpgData data = RpgStateManager.get(player.getServer()).getOrCreatePlayer(player.getUuid());
            ServerWorld sw = player.getServerWorld();

            // Reflexo Sombrio (+5%/r esquiva contra ataques com atacante)
            int dodgeRank = data.getTreeRank(SkillTree.Node.SHADOW_REFLEX);
            if (dodgeRank > 0 && source.getAttacker() != null && !source.isIn(DamageTypeTags.BYPASSES_INVULNERABILITY)) {
                if (player.getRandom().nextDouble() < dodgeRank * 0.05) {
                    sw.spawnParticles(ParticleTypes.CLOUD, player.getX(), player.getY() + 0.9, player.getZ(), 10, 0.35, 0.4, 0.35, 0.05);
                    sw.playSound(null, player.getBlockPos(), SoundEvents.ENTITY_ENDERMAN_TELEPORT, SoundCategory.PLAYERS, 0.65f, 1.65f);
                    player.sendMessage(Text.literal("§a✦ Reflexo Sombrio: Ataque esquivado!"), true);
                    return false;
                }
            }

            // Escudo Elemental (-10%/r fogo, magia, wither e explosões)
            int elemRank = data.getTreeRank(SkillTree.Node.ELEMENTAL_SHIELD);
            if (elemRank > 0 && isElementalDamage(source)) {
                float reduced = amount * Math.max(0.1f, 1.0f - (0.10f * elemRank));
                IN_REDUCED_DAMAGE.set(Boolean.TRUE);
                try {
                    player.damage(sw, source, reduced);
                } finally {
                    IN_REDUCED_DAMAGE.set(Boolean.FALSE);
                }
                return false;
            }

            return true;
        });

        // 2) ALLOW_DEATH: Égide da Fênix (PHOENIX_AEGIS — cheat-death a cada 180s)
        ServerLivingEntityEvents.ALLOW_DEATH.register((LivingEntity entity, DamageSource source, float damageAmount) -> {
            if (!(entity instanceof ServerPlayerEntity player) || player.getServer() == null) {
                return true;
            }
            if (source.isIn(DamageTypeTags.BYPASSES_INVULNERABILITY)) {
                return true;
            }
            RpgStateManager state = RpgStateManager.get(player.getServer());
            PlayerRpgData data = state.getOrCreatePlayer(player.getUuid());
            if (data.getTreeRank(SkillTree.Node.PHOENIX_AEGIS) <= 0 || data.phoenixCooldownTicks > 0) {
                return true;
            }

            data.phoenixCooldownTicks = 180 * 20;
            state.markDirty();

            float restored = Math.max(2.0f, player.getMaxHealth() * 0.40f);
            player.setHealth(restored);
            player.addStatusEffect(new StatusEffectInstance(StatusEffects.ABSORPTION, 240, 3, false, true, true));
            player.addStatusEffect(new StatusEffectInstance(StatusEffects.FIRE_RESISTANCE, 240, 0, false, true, true));
            player.addStatusEffect(new StatusEffectInstance(StatusEffects.REGENERATION, 120, 1, false, true, true));

            ServerWorld sw = player.getServerWorld();
            Vec3d pos = player.getPos();
            sw.playSound(null, player.getBlockPos(), SoundEvents.ITEM_TOTEM_USE, SoundCategory.PLAYERS, 1.0f, 1.0f);
            sw.spawnParticles(ParticleTypes.TOTEM_OF_UNDYING, pos.x, pos.y + 1.1, pos.z, 48, 0.9, 1.0, 0.9, 0.18);
            sw.spawnParticles(ParticleTypes.FLAME, pos.x, pos.y + 1.0, pos.z, 28, 1.4, 0.7, 1.4, 0.08);

            // Explosão dourada repelindo inimigos ao redor
            Box box = new Box(pos.x - 6.0, pos.y - 3.0, pos.z - 6.0, pos.x + 6.0, pos.y + 4.0, pos.z + 6.0);
            List<LivingEntity> nearby = sw.getEntitiesByClass(LivingEntity.class, box, target -> {
                if (!target.isAlive() || target == player || target instanceof ServerPlayerEntity) {
                    return false;
                }
                Identifier id = Registries.ENTITY_TYPE.getId(target.getType());
                return !id.getPath().startsWith("npc_");
            });
            for (LivingEntity host : nearby) {
                applyExtraDamageSafe(host, sw, sw.getDamageSources().indirectMagic(player, player), 12.0f);
                ModNetworking.broadcastHitDamage(host, player, 12.0f, HitDamagePayload.ELEMENT_HOLY, true);
                Vec3d diff = host.getPos().subtract(pos);
                double len = Math.max(0.15, Math.hypot(diff.x, diff.z));
                host.addVelocity((diff.x / len) * 1.1, 0.45, (diff.z / len) * 1.1);
                host.velocityModified = true;
            }

            player.sendMessage(Text.literal("§6§l🔥 ÉGIDE DA FÊNIX ATIVADA! §e(+40% HP, Absorção IV e Explosão Dourada · CD 180s)"), false);
            RpgEvents.syncPlayer(player);
            return false;
        });

        // 3) AFTER_DAMAGE: Dano da Árvore, Críticos, Roubo de Vida, Espinhos, Bônus de Armadura e HitDamagePayload
        ServerLivingEntityEvents.AFTER_DAMAGE.register((LivingEntity victim, DamageSource source, float baseDamageTaken, float damageTaken, boolean blocked) -> {
            if (blocked || damageTaken <= 0.0f || IN_EXTRA_DAMAGE.get()) {
                return;
            }
            if (!(victim.getWorld() instanceof ServerWorld sw)) {
                return;
            }

            Entity attacker = source.getAttacker();

            // 1) Ações ofensivas quando o atacante é um jogador
            if (attacker instanceof ServerPlayerEntity playerAttacker && victim != playerAttacker && playerAttacker.getServer() != null) {
                PlayerRpgData atkData = RpgStateManager.get(playerAttacker.getServer()).getOrCreatePlayer(playerAttacker.getUuid());
                ActiveArmorState atkState = inspectArmor(playerAttacker, atkData);
                CustomHitContext customCtx = CUSTOM_HIT_CTX.get();

                float finalShownDamage = damageTaken;
                byte elementKind;
                boolean isCrit;

                if (customCtx != null) {
                    // Dano de habilidade ou arma mágica já escalado via dealManagedMagicDamage
                    elementKind = customCtx.elementKind();
                    isCrit = customCtx.crit();
                } else {
                    // Dano físico corpo-a-corpo ou projétil (arcos/flechas/etc.)
                    boolean isProjectile = source.isIn(DamageTypeTags.IS_PROJECTILE);
                    elementKind = HitDamagePayload.ELEMENT_PHYSICAL;

                    boolean vanillaCrit = !isProjectile
                            && !playerAttacker.isOnGround()
                            && playerAttacker.fallDistance > 0.0f
                            && !playerAttacker.isClimbing()
                            && !playerAttacker.isTouchingWater()
                            && !playerAttacker.hasVehicle();

                    int sharpRank = atkData.getTreeRank(SkillTree.Node.SHARP_BLADE);
                    int critRank = atkData.getTreeRank(SkillTree.Node.CRIT_CHANCE);
                    int devRank = atkData.getTreeRank(SkillTree.Node.DEVASTATING_BLOW);
                    int ultRank = atkData.getTreeRank(SkillTree.Node.CLASS_ULTIMATE);

                    boolean rpgCrit = critRank > 0 && playerAttacker.getRandom().nextDouble() < (critRank * 0.05);
                    isCrit = vanillaCrit || rpgCrit;

                    float multBonus = (sharpRank * 0.04f) + (ultRank > 0 ? 0.10f : 0.0f);
                    if (rpgCrit && !vanillaCrit) {
                        multBonus += 0.35f;
                    }
                    if (isCrit && devRank > 0) {
                        multBonus += devRank * 0.15f;
                    }

                    float extraDmg = damageTaken * multBonus;

                    // Arqueiro: Bônus de dano à distância em projéteis
                    if ("arqueiro".equals(atkState.classFamily) && atkState.classTier > 0 && isProjectile) {
                        extraDmg += atkState.classTier * 2.0f;
                    }

                    if (extraDmg >= 0.25f && victim.isAlive()) {
                        applyExtraDamageSafe(victim, sw, sw.getDamageSources().indirectMagic(playerAttacker, playerAttacker), extraDmg);
                        finalShownDamage += extraDmg;
                    }

                    if (isCrit) {
                        sw.spawnParticles(ParticleTypes.CRIT, victim.getX(), victim.getY() + victim.getHeight() * 0.65, victim.getZ(), 10, 0.35, 0.35, 0.35, 0.12);
                    }
                }

                // Broadcast do número flutuante de dano (HitDamageOverlay + DamageTintCompat)
                ModNetworking.broadcastHitDamage(victim, playerAttacker, finalShownDamage, elementKind, isCrit);

                // Sede de Sangue (BLOODLUST: +3%/r roubo de vida)
                int bloodlustRank = atkData.getTreeRank(SkillTree.Node.BLOODLUST);
                if (bloodlustRank > 0) {
                    float lifeSteal = Math.min(10.0f, Math.max(0.25f, finalShownDamage * (bloodlustRank * 0.03f)));
                    playerAttacker.heal(lifeSteal);
                    sw.spawnParticles(ParticleTypes.CRIMSON_SPORE, victim.getX(), victim.getY() + 1.0, victim.getZ(), 4, 0.25, 0.35, 0.25, 0.02);
                }

                // Vampiro: Roubo de Vida passivo em ataques (15% / 22% / 30%)
                if ("vampiro".equals(atkState.classFamily) && atkState.classTier > 0) {
                    float pct = switch (atkState.classTier) {
                        case 1 -> 0.15f;
                        case 2 -> 0.22f;
                        default -> 0.30f;
                    };
                    float maxHeal = switch (atkState.classTier) {
                        case 1 -> 3.0f;
                        case 2 -> 5.0f;
                        default -> 7.0f;
                    };
                    float heal = Math.min(maxHeal, Math.max(0.5f, finalShownDamage * pct));
                    playerAttacker.heal(heal);
                    sw.spawnParticles(ParticleTypes.CRIMSON_SPORE, victim.getX(), victim.getY() + 1.0, victim.getZ(), 5, 0.3, 0.4, 0.3, 0.02);
                }

                // Bruxo: Toque de decomposição T2+ em ataques mágicos/cajados
                if ("bruxo".equals(atkState.classFamily) && atkState.classTier > 0 && !source.isIn(DamageTypeTags.IS_PLAYER_ATTACK)) {
                    if (atkState.classTier >= 2) {
                        victim.addStatusEffect(new StatusEffectInstance(StatusEffects.WITHER, 40 * atkState.classTier, 0, false, true, true));
                    }
                }
            }

            // 2) Reações defensivas quando o jogador sofre ataque corpo-a-corpo
            if (victim instanceof ServerPlayerEntity playerVictim && !playerVictim.isCreative() && playerVictim.getServer() != null) {
                boolean isMeleeHit = attacker instanceof LivingEntity
                        && !source.isIn(DamageTypeTags.IS_PROJECTILE)
                        && source.getSource() == attacker;
                if (isMeleeHit) {
                    PlayerRpgData defData = RpgStateManager.get(playerVictim.getServer()).getOrCreatePlayer(playerVictim.getUuid());
                    ActiveArmorState defState = inspectArmor(playerVictim, defData);

                    // Espinhos Rúnicos (RUNIC_THORNS: reflete 12%/r dano melee)
                    int thornsRank = defData.getTreeRank(SkillTree.Node.RUNIC_THORNS);
                    if (thornsRank > 0 && attacker instanceof LivingEntity livingAttacker && livingAttacker != playerVictim && livingAttacker.isAlive()) {
                        float reflected = Math.max(0.5f, damageTaken * (thornsRank * 0.12f));
                        applyExtraDamageSafe(livingAttacker, sw, sw.getDamageSources().thorns(playerVictim), reflected);
                        ModNetworking.broadcastHitDamage(livingAttacker, playerVictim, reflected, HitDamagePayload.ELEMENT_HOLY, false);
                        sw.spawnParticles(ParticleTypes.ENCHANT, livingAttacker.getX(), livingAttacker.getY() + 1.0, livingAttacker.getZ(), 8, 0.3, 0.4, 0.3, 0.05);
                    }

                    // Desvantagens defensivas de conjuntos de conjuradores/ágeis
                    float fragilityPct = 0.0f;
                    if ("mago".equals(defState.classFamily) && defState.classTier > 0) {
                        fragilityPct = 0.15f;
                    } else if ("arqueiro".equals(defState.classFamily) && defState.classTier > 0) {
                        fragilityPct = 0.12f;
                    } else if ("bardo".equals(defState.classFamily) && defState.classTier > 0) {
                        fragilityPct = 0.10f;
                    }
                    if (fragilityPct > 0.0f) {
                        float extra = Math.min(4.0f, Math.max(0.5f, damageTaken * fragilityPct));
                        applyExtraDamageSafe(playerVictim, sw, sw.getDamageSources().generic(), extra);
                    }
                }
            }
        });
    }

    private static boolean isElementalDamage(DamageSource source) {
        return source.isIn(DamageTypeTags.IS_FIRE)
                || source.isIn(DamageTypeTags.IS_EXPLOSION)
                || source.isIn(DamageTypeTags.WITCH_RESISTANT_TO)
                || source.isOf(DamageTypes.WITHER)
                || source.isOf(DamageTypes.WITHER_SKULL)
                || source.isOf(DamageTypes.MAGIC)
                || source.isOf(DamageTypes.INDIRECT_MAGIC);
    }

    /**
     * Aplica dano mágico/habilidade já escalado por MYSTIC_POWER, CLASS_ULTIMATE, CRIT_CHANCE e DEVASTATING_BLOW,
     * propagando elementKind + crit para o HitDamagePayload no AFTER_DAMAGE sem duplicidade.
     */
    public static boolean dealManagedMagicDamage(
            ServerWorld world,
            ServerPlayerEntity caster,
            LivingEntity target,
            float baseDamage,
            byte elementKind
    ) {
        if (target == null || !target.isAlive() || baseDamage <= 0.0f) {
            return false;
        }
        float scaled = baseDamage;
        boolean crit = false;

        if (caster != null && caster.getServer() != null) {
            PlayerRpgData data = RpgStateManager.get(caster.getServer()).getOrCreatePlayer(caster.getUuid());
            int mysticRank = data.getTreeRank(SkillTree.Node.MYSTIC_POWER);
            int ultRank = data.getTreeRank(SkillTree.Node.CLASS_ULTIMATE);
            int critRank = data.getTreeRank(SkillTree.Node.CRIT_CHANCE);
            int devRank = data.getTreeRank(SkillTree.Node.DEVASTATING_BLOW);

            float mult = 1.0f + (mysticRank * 0.06f) + (ultRank > 0 ? 0.10f : 0.0f);
            if (critRank > 0 && caster.getRandom().nextDouble() < (critRank * 0.05)) {
                crit = true;
                mult *= (1.35f + devRank * 0.15f);
            }
            scaled = baseDamage * mult;
        }

        CUSTOM_HIT_CTX.set(new CustomHitContext(elementKind, crit));
        try {
            DamageSource src = (caster != null)
                    ? world.getDamageSources().indirectMagic(caster, caster)
                    : world.getDamageSources().magic();
            boolean hit = target.damage(world, src, scaled);
            if (hit && crit) {
                world.spawnParticles(ParticleTypes.CRIT, target.getX(), target.getY() + target.getHeight() * 0.7, target.getZ(), 10, 0.35, 0.35, 0.35, 0.12);
            }
            return hit;
        } finally {
            CUSTOM_HIT_CTX.remove();
        }
    }

    private static void applyExtraDamageSafe(LivingEntity target, ServerWorld world, DamageSource source, float amount) {
        if (amount <= 0.0f || !target.isAlive()) {
            return;
        }
        IN_EXTRA_DAMAGE.set(Boolean.TRUE);
        try {
            target.damage(world, source, amount);
        } finally {
            IN_EXTRA_DAMAGE.set(Boolean.FALSE);
        }
    }

    /**
     * Chamado a cada segundo (20 ticks) pelo RpgEvents.
     * Aplica bônus de conjunto completo (classe + avulsos), REALM_SOVEREIGN e ajuste dinâmico de Max Mana.
     */
    public static void applyTickEffects(ServerPlayerEntity player, PlayerRpgData data) {
        ActiveArmorState state = inspectArmor(player, data);
        ServerWorld world = player.getServerWorld();

        // Sincroniza Max Mana dinâmico (base do nível + Reservatório Astral + bônus do conjunto Mago)
        int baseMaxMana = 100 + Math.max(0, data.level - 1) * 5 + data.getAstralManaBonus();
        int targetMaxMana = baseMaxMana + getBonusMaxManaFromState(state);
        if (data.maxMana != targetMaxMana) {
            data.maxMana = targetMaxMana;
            if (data.mana > data.maxMana) {
                data.mana = data.maxMana;
            }
        }

        // Soberano dos Reinos (REALM_SOVEREIGN): Visão Noturna permanente (passivo -> showParticles = false)
        if (data != null && data.getTreeRank(SkillTree.Node.REALM_SOVEREIGN) > 0) {
            applyNightVision(player);
        }

        // 1) Efeitos exclusivos de conjuntos de classe (4 peças, ou 3 com REALM_SOVEREIGN)
        if (state.classFamily != null && state.classTier > 0) {
            applyClassFullSet(player, world, state.classFamily, state.classTier);
        }

        // 2) Efeitos exclusivos de conjuntos avulsos (3 peças, ou 2 com REALM_SOVEREIGN)
        if (state.hasFullAco) {
            applySteady(player, StatusEffects.RESISTANCE, 60, 0);
            if (player.isSprinting()) {
                player.addExhaustion(0.06f);
            }
        }
        if (state.hasFullMithril) {
            applySteady(player, StatusEffects.RESISTANCE, 60, 0);
            applyNightVision(player);
        }
        if (state.hasFullRunica) {
            applySteady(player, StatusEffects.STRENGTH, 60, 0);
            applyRegeneration(player, 0);
        }
        if (state.hasFullAdamantita) {
            applySteady(player, StatusEffects.RESISTANCE, 60, 1);
            applySteady(player, StatusEffects.FIRE_RESISTANCE, 60, 0);
            applySteady(player, StatusEffects.SLOWNESS, 60, 0);
        }

        // 3) Peças únicas especiais (aether_wings, elmo_do_abismo, manto_sombrio)
        if (state.hasAetherWings) {
            applySteady(player, StatusEffects.SLOW_FALLING, 60, 0);
            applySteady(player, StatusEffects.JUMP_BOOST, 60, 1);
            if (player.isSneaking() || !player.isOnGround()) {
                world.spawnParticles(ParticleTypes.END_ROD, player.getX(), player.getY() + 0.8, player.getZ(), 2, 0.3, 0.2, 0.3, 0.01);
            }
        }
        if (state.hasAbismo) {
            applyNightVision(player);
            applySteady(player, StatusEffects.SPEED, 60, 0);
            world.spawnParticles(ParticleTypes.PORTAL, player.getX(), player.getY() + 1.4, player.getZ(), 2, 0.3, 0.2, 0.3, 0.02);
            if (isUnderHarshSun(player, world)) {
                applySteady(player, StatusEffects.HUNGER, 60, 0);
            }
        }
        if (state.hasMantoSombrio) {
            applyNightVision(player);
            applySteady(player, StatusEffects.SPEED, 60, 0);
            world.spawnParticles(ParticleTypes.SMOKE, player.getX(), player.getY() + 0.9, player.getZ(), 2, 0.35, 0.4, 0.35, 0.01);
            if (player.isSneaking()) {
                applySteady(player, StatusEffects.INVISIBILITY, 45, 0);
            }
        }
    }

    private static void applyClassFullSet(ServerPlayerEntity player, ServerWorld world, String family, int tier) {
        switch (family) {
            case "guerreiro" -> {
                int strAmp = (tier >= 2) ? 1 : 0;
                int resAmp = (tier >= 3) ? 1 : 0;
                applySteady(player, StatusEffects.STRENGTH, 60, strAmp);
                applySteady(player, StatusEffects.RESISTANCE, 60, resAmp);
                applySteady(player, StatusEffects.SLOWNESS, 60, 0);
            }
            case "bruxo" -> {
                applyNightVision(player);
                applySteady(player, StatusEffects.WEAKNESS, 60, 0);
                if (tier == 1) {
                    applySteady(player, StatusEffects.HUNGER, 60, 0);
                }
                if (player.age % 60 == 0) {
                    world.spawnParticles(ParticleTypes.WITCH, player.getX(), player.getY() + 1.0, player.getZ(), 3, 0.4, 0.5, 0.4, 0.01);
                }
            }
            case "mago" -> {
                if (tier >= 3) {
                    applySteady(player, StatusEffects.SLOW_FALLING, 60, 0);
                }
                if (player.age % 60 == 0) {
                    world.spawnParticles(ParticleTypes.ENCHANT, player.getX(), player.getY() + 1.1, player.getZ(), 4, 0.4, 0.5, 0.4, 0.05);
                }
            }
            case "paladino" -> {
                int regenAmp = (tier >= 2) ? 1 : 0;
                applyRegeneration(player, regenAmp);
                if (tier >= 2) {
                    applySteady(player, StatusEffects.FIRE_RESISTANCE, 60, 0);
                }
                applySteady(player, StatusEffects.SLOWNESS, 60, 0);
                if (player.age % 60 == 0) {
                    Vec3d p = player.getPos();
                    Box box = new Box(p.x - 8, p.y - 4, p.z - 8, p.x + 8, p.y + 4, p.z + 8);
                    float healAmt = 0.5f + tier * 0.5f;
                    for (ServerPlayerEntity ally : world.getEntitiesByClass(ServerPlayerEntity.class, box, Entity::isAlive)) {
                        if (ally != player && ally.getHealth() < ally.getMaxHealth()) {
                            ally.heal(healAmt);
                            world.spawnParticles(ParticleTypes.HEART, ally.getX(), ally.getY() + 1.5, ally.getZ(), 2, 0.3, 0.2, 0.3, 0.02);
                        }
                    }
                }
            }
            case "vampiro" -> {
                int spdAmp = (tier >= 2) ? 1 : 0;
                applySteady(player, StatusEffects.SPEED, 60, spdAmp);
                applyNightVision(player);
                if (isUnderHarshSun(player, world)) {
                    applySteady(player, StatusEffects.WEAKNESS, 60, 0);
                    if (player.age % 60 == 0 && !player.isCreative()) {
                        player.setOnFireFor(1);
                        world.spawnParticles(ParticleTypes.SMOKE, player.getX(), player.getY() + 1.2, player.getZ(), 5, 0.3, 0.4, 0.3, 0.02);
                    }
                }
            }
            case "bardo" -> {
                int amp = (tier >= 2) ? 1 : 0;
                applySteady(player, StatusEffects.SPEED, 60, amp);
                applySteady(player, StatusEffects.HASTE, 60, amp);
                applySteady(player, StatusEffects.LUCK, 60, tier >= 3 ? 1 : 0);
            }
            case "arqueiro" -> {
                int spdAmp = (tier >= 2) ? 1 : 0;
                int jmpAmp = (tier >= 3) ? 1 : 0;
                applySteady(player, StatusEffects.SPEED, 60, spdAmp);
                applySteady(player, StatusEffects.JUMP_BOOST, 60, jmpAmp);
            }
            case "assassino" -> {
                applySteady(player, StatusEffects.SPEED, 60, 1);
                applySteady(player, StatusEffects.JUMP_BOOST, 60, tier >= 3 ? 1 : 0);
                double horizSpeedSq = player.getVelocity().horizontalLengthSquared();
                if (player.isSneaking() && horizSpeedSq < 0.004) {
                    applySteady(player, StatusEffects.INVISIBILITY, 45, 0);
                    world.spawnParticles(ParticleTypes.SMOKE, player.getX(), player.getY() + 0.6, player.getZ(), 2, 0.25, 0.3, 0.25, 0.01);
                }
                if (tier == 1) {
                    player.addExhaustion(0.18f);
                } else if (tier == 2) {
                    player.addExhaustion(0.10f);
                }
            }
        }
    }

    // -------------------------------------------------------------------------
    // Consultas de Bônus para Mana, Magia e Alcance
    // -------------------------------------------------------------------------

    public static int getBonusMaxMana(ServerPlayerEntity player) {
        return getBonusMaxManaFromState(inspectArmor(player));
    }

    private static int getBonusMaxManaFromState(ActiveArmorState state) {
        if ("mago".equals(state.classFamily) && state.classTier > 0) {
            return switch (state.classTier) {
                case 1 -> 40;
                case 2 -> 80;
                default -> 120;
            };
        }
        return 0;
    }

    public static int getBonusManaRegen(ServerPlayerEntity player, int baseRegen) {
        ActiveArmorState state = inspectArmor(player);
        int bonus = 0;
        if ("mago".equals(state.classFamily) && state.classTier > 0) {
            bonus += switch (state.classTier) {
                case 1 -> 4;
                case 2 -> 6;
                default -> 9;
            };
        } else if ("bruxo".equals(state.classFamily) && state.classTier > 0) {
            bonus += switch (state.classTier) {
                case 1 -> 3;
                case 2 -> 5;
                default -> 8;
            };
        } else if ("bardo".equals(state.classFamily) && state.classTier > 0) {
            bonus += switch (state.classTier) {
                case 1 -> 2;
                case 2 -> 3;
                default -> 5;
            };
        }
        if (state.hasFullMithril) {
            bonus += Math.max(1, (int) Math.round(baseRegen * 0.15));
        }
        return bonus;
    }

    public static double getManaCostMultiplier(ServerPlayerEntity player) {
        PlayerRpgData data = getPlayerData(player);
        ActiveArmorState state = inspectArmor(player, data);
        double mult = state.hasFullRunica ? 1.15 : 1.0;
        if (data != null) {
            int econRank = data.getTreeRank(SkillTree.Node.ARCANE_ECONOMY);
            if (econRank > 0) {
                mult *= Math.max(0.25, 1.0 - (0.08 * econRank));
            }
        }
        return mult;
    }

    public static int getEffectiveManaCost(ServerPlayerEntity player, int baseCost) {
        return Math.max(1, (int) Math.ceil(baseCost * getManaCostMultiplier(player)));
    }

    public static float getMagicDamageBonus(ServerPlayerEntity player, boolean isDarkMagic) {
        ActiveArmorState state = inspectArmor(player);
        if (isDarkMagic && "bruxo".equals(state.classFamily) && state.classTier > 0) {
            return state.classTier * 2.0f;
        }
        if (!isDarkMagic && "mago".equals(state.classFamily) && state.classTier > 0) {
            return state.classTier * 1.5f;
        }
        return 0.0f;
    }

    public static float getRangedDamageBonus(ServerPlayerEntity player) {
        ActiveArmorState state = inspectArmor(player);
        if ("arqueiro".equals(state.classFamily) && state.classTier > 0) {
            return state.classTier * 2.0f;
        }
        return 0.0f;
    }

    // -------------------------------------------------------------------------
    // Helpers sem cintilação (Non-Flickering, showParticles = false) & Inspeção
    // -------------------------------------------------------------------------

    private static void applySteady(ServerPlayerEntity player, RegistryEntry<StatusEffect> effect, int duration, int amplifier) {
        player.addStatusEffect(new StatusEffectInstance(effect, duration, amplifier, true, false, true));
    }

    private static void applyNightVision(ServerPlayerEntity player) {
        player.addStatusEffect(new StatusEffectInstance(StatusEffects.NIGHT_VISION, 320, 0, true, false, true));
    }

    private static void applyRegeneration(ServerPlayerEntity player, int amplifier) {
        StatusEffectInstance current = player.getStatusEffect(StatusEffects.REGENERATION);
        if (current != null && current.getAmplifier() == amplifier && current.getDuration() > 40) {
            return;
        }
        player.addStatusEffect(new StatusEffectInstance(StatusEffects.REGENERATION, 100, amplifier, true, false, true));
    }

    private static boolean isUnderHarshSun(ServerPlayerEntity player, ServerWorld world) {
        return world.getRegistryKey().equals(World.OVERWORLD)
                && world.isDay()
                && !world.isRaining()
                && world.isSkyVisible(player.getBlockPos());
    }

    private static PlayerRpgData getPlayerData(ServerPlayerEntity player) {
        if (player == null || player.getServer() == null) {
            return null;
        }
        return RpgStateManager.get(player.getServer()).getOrCreatePlayer(player.getUuid());
    }

    private static ActiveArmorState inspectArmor(ServerPlayerEntity player) {
        return inspectArmor(player, getPlayerData(player));
    }

    private static ActiveArmorState inspectArmor(ServerPlayerEntity player, PlayerRpgData data) {
        Map<String, Integer> setCounts = new HashMap<>();
        Map<String, Integer> classFamilyCounts = new HashMap<>();
        Map<String, Integer> classFamilyMinTier = new HashMap<>();

        for (EquipmentSlot slot : ARMOR_SLOTS) {
            ItemStack stack = player.getEquippedStack(slot);
            if (stack.getItem() instanceof CustomArmorItem armor) {
                String setId = armor.getSetId();
                setCounts.merge(setId, 1, Integer::sum);

                if (armor.getTier() > 0) {
                    String fam = armor.getSetFamily();
                    classFamilyCounts.merge(fam, 1, Integer::sum);
                    classFamilyMinTier.merge(fam, armor.getTier(), Math::min);
                }
            }
        }

        // Soberano dos Reinos (REALM_SOVEREIGN): reduz em 1 a quantidade de peças necessárias (mínimo 2)
        int setReduction = (data != null && data.getTreeRank(SkillTree.Node.REALM_SOVEREIGN) > 0) ? 1 : 0;
        int requiredClassPieces = Math.max(2, 4 - setReduction);
        int requiredStandalonePieces = Math.max(2, 3 - setReduction);

        ActiveArmorState state = new ActiveArmorState();
        for (Map.Entry<String, Integer> entry : classFamilyCounts.entrySet()) {
            if (entry.getValue() >= requiredClassPieces) {
                state.classFamily = entry.getKey();
                state.classTier = classFamilyMinTier.getOrDefault(entry.getKey(), 1);
                break;
            }
        }

        state.hasFullAco = setCounts.getOrDefault("aco", 0) >= requiredStandalonePieces;
        state.hasFullMithril = setCounts.getOrDefault("mithril", 0) >= requiredStandalonePieces;
        state.hasFullRunica = setCounts.getOrDefault("runica", 0) >= requiredStandalonePieces;
        state.hasFullAdamantita = setCounts.getOrDefault("adamantita", 0) >= requiredStandalonePieces;
        state.hasAetherWings = setCounts.getOrDefault("aether_wings", 0) >= 1;
        state.hasAbismo = setCounts.getOrDefault("abismo", 0) >= 1;
        state.hasMantoSombrio = setCounts.getOrDefault("manto_sombrio", 0) >= 1;
        return state;
    }

    private static final class ActiveArmorState {
        String classFamily = null;
        int classTier = 0;
        boolean hasFullAco = false;
        boolean hasFullMithril = false;
        boolean hasFullRunica = false;
        boolean hasFullAdamantita = false;
        boolean hasAetherWings = false;
        boolean hasAbismo = false;
        boolean hasMantoSombrio = false;
    }
}
