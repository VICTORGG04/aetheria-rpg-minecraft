package com.aetheria.registry;

import com.aetheria.AetheriaMod;
import com.aetheria.network.HitDamagePayload;
import com.aetheria.network.ModNetworking;
import com.aetheria.rpg.ArmorSetEffects;
import com.aetheria.rpg.PlayerRpgData;
import com.aetheria.rpg.ReforgeSystem;
import com.aetheria.rpg.RpgEvents;
import com.aetheria.rpg.RpgStateManager;
import net.minecraft.component.type.AttributeModifierSlot;
import net.minecraft.component.type.AttributeModifiersComponent;
import net.minecraft.entity.Entity;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.EquipmentSlot;
import net.minecraft.entity.LightningEntity;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.SpawnReason;
import net.minecraft.entity.attribute.EntityAttributeModifier;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.entity.projectile.ArrowEntity;
import net.minecraft.entity.projectile.PersistentProjectileEntity;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.item.consume.UseAction;
import net.minecraft.item.tooltip.TooltipType;
import net.minecraft.particle.ParticleEffect;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.registry.Registries;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvent;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Hand;
import net.minecraft.util.Identifier;
import net.minecraft.util.hit.BlockHitResult;
import net.minecraft.util.hit.HitResult;
import net.minecraft.util.math.Box;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.RaycastContext;
import net.minecraft.world.World;

import java.util.List;
import java.util.Locale;

/**
 * Armas de alcance reais de Aetheria RPG (17 armas):
 * - 9 Cajados & Varinhas (RangedStaffItem) com feixes/projéteis mágicos, AoE, custo de mana e recarga.
 * - 4 Instrumentos Sônicos de Bardo (BardInstrumentItem) com onda expansiva de notas, dano e buffs em aliados.
 * - 4 Arcos Especiais (AetheriaBowItem) que disparam ArrowEntity reais sem exigir flechas vanilla.
 */
public final class RangedWeapons {

    private RangedWeapons() {
    }

    // =========================================================================
    // Factories para todas as 17 armas à distância
    // =========================================================================

    public static Item createVarinhaSimples(Item.Settings baseSettings) {
        return new RangedStaffItem(
                withMeleeStats(baseSettings, "varinha_simples", 4.5, -2.0, 480, false),
                new StaffSpec(
                        "Varinha Arcana", 10.0f, 20.0, 0.0, 6, 12,
                        false, StaffEffect.ARCANE_DART,
                        ParticleTypes.END_ROD, ParticleTypes.ELECTRIC_SPARK,
                        SoundEvents.ENTITY_ILLUSIONER_CAST_SPELL, 1.45f,
                        "Dispara Dardo Arcano veloz com trilha ciano luminosa."
                )
        );
    }

    public static Item createMageStaff(Item.Settings baseSettings) {
        return new RangedStaffItem(
                withMeleeStats(baseSettings, "mage_staff", 7.0, -2.5, 1561, false),
                new StaffSpec(
                        "Cajado Arcano", 15.0f, 26.0, 3.5, 14, 22,
                        false, StaffEffect.ARCANE_NOVA,
                        ParticleTypes.WITCH, ParticleTypes.SOUL_FIRE_FLAME,
                        SoundEvents.ENTITY_EVOKER_CAST_SPELL, 1.15f,
                        "Orbe Arcano explode em área (3,5m) com repulsão mágica."
                )
        );
    }

    public static Item createCajadoSombrio(Item.Settings baseSettings) {
        return new RangedStaffItem(
                withMeleeStats(baseSettings, "cajado_sombrio", 7.5, -2.5, 1561, true),
                new StaffSpec(
                        "Cajado Sombrio", 16.0f, 26.0, 2.2, 14, 24,
                        true, StaffEffect.SHADOW_SOUL_BOLT,
                        ParticleTypes.SOUL, ParticleTypes.SMOKE,
                        SoundEvents.ENTITY_WITHER_SHOOT, 0.9f,
                        "Raio de Almas aplica Decomposição II e cura +2 HP ao acertar."
                )
        );
    }

    public static Item createLiraDoBardo(Item.Settings baseSettings) {
        return new BardInstrumentItem(
                withMeleeStats(baseSettings, "lira_do_bardo", 5.5, -2.1, 1200, false),
                new BardSpec(
                        "Lira Sônica", 8.0f, 6.5, 0.45, 8, 20,
                        0, 80, 0, 100, false,
                        "Onda de notas fere inimigos e concede Regeneração I + Velocidade I."
                )
        );
    }

    public static Item createTwilightBow(Item.Settings baseSettings) {
        return new AetheriaBowItem(
                baseSettings.maxCount(1).maxDamage(1561).fireproof(),
                new BowSpec(
                        "Arco do Crepúsculo", 12.0f, 12, 3.2f, 1,
                        BowEffect.TWILIGHT,
                        "Flecha Crepuscular veloz com Escuridão, Lentidão e trilha brilhante."
                )
        );
    }

    public static Item createClassStaff(String slug, int tier, Item.Settings baseSettings) {
        String id = slug + "_" + tier + "_arma";
        int dur = switch (tier) {
            case 1 -> 650;
            case 2 -> 1350;
            default -> 2031;
        };
        boolean fireproof = (tier == 3);
        double melee = switch (tier) {
            case 1 -> 5.0;
            case 2 -> 6.5;
            default -> 8.0;
        };

        if ("mago".equals(slug)) {
            StaffSpec spec = switch (tier) {
                case 1 -> new StaffSpec(
                        "Cajado Elemental (Tier I)", 11.0f, 24.0, 1.8, 10, 18,
                        false, StaffEffect.FIRE_BOLT,
                        ParticleTypes.FLAME, ParticleTypes.SMALL_FLAME,
                        SoundEvents.ENTITY_BLAZE_SHOOT, 1.2f,
                        "Raio de Fogo incendeia inimigos atingidos por 4s."
                );
                case 2 -> new StaffSpec(
                        "Cajado Glacial (Tier II)", 15.0f, 26.0, 3.5, 14, 22,
                        false, StaffEffect.FROST_NOVA,
                        ParticleTypes.SNOWFLAKE, ParticleTypes.END_ROD,
                        SoundEvents.BLOCK_GLASS_BREAK, 1.3f,
                        "Nova Glacial (3,5m) congela inimigos com Lentidão II."
                );
                default -> new StaffSpec(
                        "Cajado da Tempestade (Tier III)", 21.0f, 30.0, 4.5, 20, 28,
                        false, StaffEffect.ARCANE_STORM,
                        ParticleTypes.ELECTRIC_SPARK, ParticleTypes.ENCHANT,
                        SoundEvents.ENTITY_LIGHTNING_BOLT_THUNDER, 1.25f,
                        "Tempestade Arcana invoca raio visual + explosão em área (4,5m)!"
                );
            };
            return new RangedStaffItem(withMeleeStats(baseSettings, id, melee, -2.4, dur, fireproof), spec);
        }

        // Bruxo (T1/T2/T3)
        StaffSpec spec = switch (tier) {
            case 1 -> new StaffSpec(
                    "Cajado Oculto (Tier I)", 11.0f, 24.0, 1.5, 10, 18,
                    true, StaffEffect.HEX_BOLT,
                    ParticleTypes.WITCH, ParticleTypes.SMOKE,
                    SoundEvents.ENTITY_EVOKER_CAST_SPELL, 0.9f,
                    "Feitiço de Praga enfraquece alvos com Fraqueza I."
            );
            case 2 -> new StaffSpec(
                    "Cajado da Decomposição (Tier II)", 15.0f, 26.0, 2.8, 15, 22,
                    true, StaffEffect.WITHER_LANCE,
                    ParticleTypes.SOUL_FIRE_FLAME, ParticleTypes.WITCH,
                    SoundEvents.ENTITY_WITHER_SHOOT, 0.85f,
                    "Lança Sombria aplica Decomposição II, Cegueira e puxão leve."
            );
            default -> new StaffSpec(
                    "Cajado Abissal (Tier III)", 22.0f, 30.0, 5.0, 22, 30,
                    true, StaffEffect.ABYSSAL_VORTEX,
                    ParticleTypes.REVERSE_PORTAL, ParticleTypes.SOUL,
                    SoundEvents.ENTITY_WITHER_SHOOT, 0.7f,
                    "Vórtice Abissal (5m) puxa inimigos ao centro + Decomposição III!"
            );
        };
        return new RangedStaffItem(withMeleeStats(baseSettings, id, melee, -2.4, dur, fireproof), spec);
    }

    public static Item createClassBard(int tier, Item.Settings baseSettings) {
        String id = "bardo_" + tier + "_arma";
        int dur = switch (tier) {
            case 1 -> 650;
            case 2 -> 1350;
            default -> 2031;
        };
        boolean fireproof = (tier == 3);
        BardSpec spec = switch (tier) {
            case 1 -> new BardSpec(
                    "Alaúde Sônico (Tier I)", 10.0f, 7.0, 0.5, 10, 22,
                    0, 100, 0, 120, false,
                    "Acorde em 7m: dano + repulsão e Regeneração I + Velocidade I em aliados."
            );
            case 2 -> new BardSpec(
                    "Alaúde Sônico (Tier II)", 14.0f, 8.0, 0.65, 13, 24,
                    1, 100, 1, 120, false,
                    "Crescendo em 8m: dano elevado + Regeneração II + Velocidade II em aliados."
            );
            default -> new BardSpec(
                    "Alaúde Lendário (Tier III)", 18.0f, 9.5, 0.8, 16, 26,
                    1, 140, 1, 160, true,
                    "Sinfonia em 9,5m: dano massivo + Regeneração II, Velocidade II e Força I!"
            );
        };
        return new BardInstrumentItem(withMeleeStats(baseSettings, id, 4.5 + tier, -2.1, dur, fireproof), spec);
    }

    public static Item createClassBow(int tier, Item.Settings baseSettings) {
        int dur = switch (tier) {
            case 1 -> 650;
            case 2 -> 1350;
            default -> 2031;
        };
        Item.Settings settings = baseSettings.maxCount(1).maxDamage(dur);
        if (tier == 3) {
            settings.fireproof();
        }
        BowSpec spec = switch (tier) {
            case 1 -> new BowSpec(
                    "Arco do Arqueiro (Tier I)", 9.0f, 13, 3.5f, 1,
                    BowEffect.SWIFT_PIERCE,
                    "Flecha Veloz de alta precisão com impacto perfurante."
            );
            case 2 -> new BowSpec(
                    "Arco do Caçador (Tier II)", 13.0f, 12, 3.6f, 1,
                    BowEffect.HUNTERS_GALE,
                    "Rajada do Caçador: concede Velocidade II ao atirar e Lentidão II ao alvo."
            );
            default -> new BowSpec(
                    "Arco Tempestade Silvestre (Tier III)", 18.0f, 11, 3.8f, 3,
                    BowEffect.SYLVAN_TEMPEST,
                    "Dispara rajada em leque de 3 flechas com Brilho + Veneno II!"
            );
        };
        return new AetheriaBowItem(settings, spec);
    }

    private static Item.Settings withMeleeStats(
            Item.Settings settings,
            String id,
            double attackDamage,
            double attackSpeed,
            int durability,
            boolean fireproof
    ) {
        AttributeModifiersComponent modifiers = AttributeModifiersComponent.builder()
                .add(
                        EntityAttributes.ATTACK_DAMAGE,
                        new EntityAttributeModifier(AetheriaMod.id(id + "_dmg"), attackDamage, EntityAttributeModifier.Operation.ADD_VALUE),
                        AttributeModifierSlot.MAINHAND
                )
                .add(
                        EntityAttributes.ATTACK_SPEED,
                        new EntityAttributeModifier(AetheriaMod.id(id + "_spd"), attackSpeed, EntityAttributeModifier.Operation.ADD_VALUE),
                        AttributeModifierSlot.MAINHAND
                )
                .build();
        Item.Settings out = settings.maxCount(1).maxDamage(durability).attributeModifiers(modifiers);
        if (fireproof) {
            out.fireproof();
        }
        return out;
    }

    private static float getReforgeBonus(ItemStack stack) {
        return (float) ReforgeSystem.getWeaponDamageBonus(stack);
    }

    private static boolean isValidHostileTarget(Entity target, ServerPlayerEntity caster) {
        if (!(target instanceof LivingEntity living) || !living.isAlive() || target == caster || target instanceof ServerPlayerEntity) {
            return false;
        }
        Identifier id = Registries.ENTITY_TYPE.getId(target.getType());
        return !id.getPath().startsWith("npc_");
    }

    // =========================================================================
    // 1) RangedStaffItem — Cajados & Varinhas
    // =========================================================================

    public enum StaffEffect {
        ARCANE_DART,
        ARCANE_NOVA,
        SHADOW_SOUL_BOLT,
        FIRE_BOLT,
        FROST_NOVA,
        ARCANE_STORM,
        HEX_BOLT,
        WITHER_LANCE,
        ABYSSAL_VORTEX
    }

    public record StaffSpec(
            String categoryLabel,
            float baseDamage,
            double range,
            double aoeRadius,
            int manaCost,
            int cooldownTicks,
            boolean darkMagic,
            StaffEffect effect,
            ParticleEffect trailParticle,
            ParticleEffect accentParticle,
            SoundEvent castSound,
            float pitch,
            String specialDescription
    ) {
    }

    public static final class RangedStaffItem extends Item {
        private final StaffSpec spec;

        public RangedStaffItem(Settings settings, StaffSpec spec) {
            super(settings);
            this.spec = spec;
        }

        @Override
        public ActionResult use(World world, PlayerEntity user, Hand hand) {
            ItemStack stack = user.getStackInHand(hand);
            if (user.getItemCooldownManager().isCoolingDown(stack)) {
                return ActionResult.PASS;
            }
            if (world.isClient) {
                return ActionResult.SUCCESS;
            }
            if (!(user instanceof ServerPlayerEntity player)) {
                return ActionResult.PASS;
            }

            RpgStateManager state = RpgStateManager.get(player.getServer());
            PlayerRpgData data = state.getOrCreatePlayer(player.getUuid());
            int effectiveCost = ArmorSetEffects.getEffectiveManaCost(player, this.spec.manaCost());

            if (!player.isCreative() && data.mana < effectiveCost) {
                player.sendMessage(Text.literal("§9💧 Mana insuficiente (" + data.mana + "/" + effectiveCost + " MP)"), true);
                player.getServerWorld().playSound(null, player.getBlockPos(), SoundEvents.BLOCK_FIRE_EXTINGUISH, SoundCategory.PLAYERS, 0.5f, 1.5f);
                return ActionResult.FAIL;
            }

            if (!player.isCreative()) {
                data.mana = Math.max(0, data.mana - effectiveCost);
                state.markDirty();
                RpgEvents.syncPlayer(player);
            }
            player.getItemCooldownManager().set(stack, this.spec.cooldownTicks());

            String animId = this.spec.darkMagic()
                    ? "dark_invocation"
                    : (this.spec.aoeRadius() <= 0.0 ? "wand_flick" : "arcane_cast");
            ModNetworking.broadcastPlayerAnim(player, animId);

            fireStaffBolt(player, stack);

            if (!player.isCreative()) {
                stack.damage(1, player, hand == Hand.MAIN_HAND ? EquipmentSlot.MAINHAND : EquipmentSlot.OFFHAND);
            }
            return ActionResult.SUCCESS;
        }

        @Override
        public boolean hasGlint(ItemStack stack) {
            return super.hasGlint(stack) || ReforgeSystem.getLevel(stack) >= 4;
        }

        private void fireStaffBolt(ServerPlayerEntity player, ItemStack stack) {
            ServerWorld sw = player.getServerWorld();
            Vec3d start = player.getEyePos().subtract(0.0, 0.12, 0.0);
            Vec3d dir = player.getRotationVector().normalize();
            Vec3d maxEnd = start.add(dir.multiply(this.spec.range()));

            BlockHitResult blockHit = sw.raycast(new RaycastContext(
                    start, maxEnd,
                    RaycastContext.ShapeType.COLLIDER,
                    RaycastContext.FluidHandling.NONE,
                    player
            ));
            double maxDist = (blockHit.getType() != HitResult.Type.MISS)
                    ? start.distanceTo(blockHit.getPos())
                    : this.spec.range();

            LivingEntity directHit = null;
            Vec3d impactPos = start.add(dir.multiply(maxDist));

            // Trilha de partículas + detecção suave de colisão em passos de 0.5 bloco
            for (double d = 1.0; d <= maxDist; d += 0.5) {
                Vec3d point = start.add(dir.multiply(d));
                sw.spawnParticles(this.spec.trailParticle(), point.x, point.y, point.z, 1, 0.04, 0.04, 0.04, 0.01);
                if (((int) (d * 2)) % 2 == 0) {
                    sw.spawnParticles(this.spec.accentParticle(), point.x, point.y, point.z, 1, 0.06, 0.06, 0.06, 0.01);
                }

                Box probe = new Box(point.x - 0.65, point.y - 0.65, point.z - 0.65, point.x + 0.65, point.y + 0.65, point.z + 0.65);
                List<LivingEntity> candidates = sw.getEntitiesByClass(LivingEntity.class, probe, e -> isValidHostileTarget(e, player));
                if (!candidates.isEmpty()) {
                    directHit = candidates.get(0);
                    impactPos = point;
                    break;
                }
            }

            float totalDamage = this.spec.baseDamage()
                    + getReforgeBonus(stack)
                    + ArmorSetEffects.getMagicDamageBonus(player, this.spec.darkMagic());

            sw.playSound(null, player.getBlockPos(), this.spec.castSound(), SoundCategory.PLAYERS, 0.95f, this.spec.pitch());

            boolean hitSomething = false;
            if (directHit != null) {
                applyHitEffect(sw, player, directHit, impactPos, totalDamage, true);
                hitSomething = true;
            }

            // Explosão/AoE no ponto de impacto
            if (this.spec.aoeRadius() > 0.0) {
                double r = this.spec.aoeRadius();
                Box aoeBox = new Box(impactPos.x - r, impactPos.y - r, impactPos.z - r, impactPos.x + r, impactPos.y + r, impactPos.z + r);
                List<LivingEntity> aoeTargets = sw.getEntitiesByClass(LivingEntity.class, aoeBox, e -> isValidHostileTarget(e, player));
                for (LivingEntity target : aoeTargets) {
                    if (target == directHit) {
                        continue;
                    }
                    if (target.getPos().squaredDistanceTo(impactPos) <= (r + 0.6) * (r + 0.6)) {
                        applyHitEffect(sw, player, target, impactPos, totalDamage * 0.85f, false);
                        hitSomething = true;
                    }
                }
                sw.spawnParticles(this.spec.trailParticle(), impactPos.x, impactPos.y + 0.3, impactPos.z, 18, r * 0.35, 0.45, r * 0.35, 0.06);
                sw.spawnParticles(this.spec.accentParticle(), impactPos.x, impactPos.y + 0.3, impactPos.z, 14, r * 0.35, 0.45, r * 0.35, 0.05);
            } else {
                sw.spawnParticles(this.spec.accentParticle(), impactPos.x, impactPos.y, impactPos.z, 10, 0.25, 0.25, 0.25, 0.05);
            }

            // Efeito visual de relâmpago para Tempestade Arcana (Mago Tier III)
            if (this.spec.effect() == StaffEffect.ARCANE_STORM) {
                LightningEntity lightning = EntityType.LIGHTNING_BOLT.create(sw, SpawnReason.TRIGGERED);
                if (lightning != null) {
                    lightning.setCosmetic(true);
                    lightning.refreshPositionAfterTeleport(impactPos.x, impactPos.y, impactPos.z);
                    sw.spawnEntity(lightning);
                }
            }

            // Cura do Cajado Sombrio ao acertar alvo
            if (hitSomething && this.spec.effect() == StaffEffect.SHADOW_SOUL_BOLT) {
                player.heal(2.0f);
                sw.spawnParticles(ParticleTypes.HEART, player.getX(), player.getY() + 1.4, player.getZ(), 3, 0.3, 0.2, 0.3, 0.02);
            }
        }

        private void applyHitEffect(
                ServerWorld sw,
                ServerPlayerEntity caster,
                LivingEntity target,
                Vec3d impactPos,
                float damage,
                boolean direct
        ) {
            byte elementKind = switch (this.spec.effect()) {
                case FIRE_BOLT -> HitDamagePayload.ELEMENT_FIRE;
                case SHADOW_SOUL_BOLT, HEX_BOLT, WITHER_LANCE, ABYSSAL_VORTEX -> HitDamagePayload.ELEMENT_SHADOW;
                case ARCANE_STORM -> HitDamagePayload.ELEMENT_HOLY;
                default -> HitDamagePayload.ELEMENT_ARCANE;
            };
            ArmorSetEffects.dealManagedMagicDamage(sw, caster, target, damage, elementKind);

            switch (this.spec.effect()) {
                case ARCANE_DART -> sw.spawnParticles(ParticleTypes.END_ROD, target.getX(), target.getY() + 1.0, target.getZ(), 6, 0.2, 0.3, 0.2, 0.04);
                case ARCANE_NOVA -> {
                    pushFromCenter(target, impactPos, 0.75, 0.32);
                    sw.spawnParticles(ParticleTypes.ENCHANT, target.getX(), target.getY() + 1.0, target.getZ(), 10, 0.4, 0.4, 0.4, 0.08);
                }
                case SHADOW_SOUL_BOLT -> target.addStatusEffect(new StatusEffectInstance(StatusEffects.WITHER, 80, 1, false, true, true));
                case FIRE_BOLT -> target.setOnFireFor(4);
                case FROST_NOVA -> target.addStatusEffect(new StatusEffectInstance(StatusEffects.SLOWNESS, 90, 1, false, true, true));
                case ARCANE_STORM -> {
                    pushFromCenter(target, impactPos, 0.85, 0.4);
                    target.addStatusEffect(new StatusEffectInstance(StatusEffects.GLOWING, 80, 0, false, true, true));
                }
                case HEX_BOLT -> target.addStatusEffect(new StatusEffectInstance(StatusEffects.WEAKNESS, 100, 0, false, true, true));
                case WITHER_LANCE -> {
                    target.addStatusEffect(new StatusEffectInstance(StatusEffects.WITHER, 80, 1, false, true, true));
                    target.addStatusEffect(new StatusEffectInstance(StatusEffects.BLINDNESS, 60, 0, false, true, true));
                    pullTowardCenter(target, impactPos, 0.45);
                }
                case ABYSSAL_VORTEX -> {
                    target.addStatusEffect(new StatusEffectInstance(StatusEffects.WITHER, 100, 2, false, true, true));
                    target.addStatusEffect(new StatusEffectInstance(StatusEffects.SLOWNESS, 80, 1, false, true, true));
                    pullTowardCenter(target, impactPos, direct ? 0.25 : 0.85);
                }
            }
        }

        private static void pushFromCenter(LivingEntity target, Vec3d center, double force, double lift) {
            Vec3d diff = target.getPos().subtract(center);
            double len = Math.max(0.15, Math.hypot(diff.x, diff.z));
            target.addVelocity((diff.x / len) * force, lift, (diff.z / len) * force);
            target.velocityModified = true;
        }

        private static void pullTowardCenter(LivingEntity target, Vec3d center, double force) {
            Vec3d diff = center.subtract(target.getPos());
            double len = Math.max(0.25, Math.hypot(diff.x, diff.z));
            target.addVelocity((diff.x / len) * force, 0.18, (diff.z / len) * force);
            target.velocityModified = true;
        }

        @Override
        public void appendTooltip(ItemStack stack, TooltipContext context, List<Text> tooltip, TooltipType type) {
            super.appendTooltip(stack, context, tooltip, type);
            String cdSec = String.format(Locale.ROOT, "%.1fs", this.spec.cooldownTicks() / 20.0);
            String aoeTxt = this.spec.aoeRadius() > 0.0
                    ? String.format(Locale.ROOT, " §7| §dÁrea: §f%.1fm", this.spec.aoeRadius())
                    : "";
            tooltip.add(Text.literal("§b✦ " + this.spec.categoryLabel() + " §7(Botão Direito)"));
            tooltip.add(Text.literal(String.format(Locale.ROOT, "§c⚔ Dano Mágico: §f%.0f §7| §eAlcance: §f%.0fm%s", this.spec.baseDamage(), this.spec.range(), aoeTxt)));
            tooltip.add(Text.literal("§9💧 Custo: §f" + this.spec.manaCost() + " MP §7| §7Recarga: §f" + cdSec));
            tooltip.add(Text.literal("§6★ Efeito: §e" + this.spec.specialDescription()));
            ReforgeSystem.appendUpgradeTooltip(stack, tooltip);
        }
    }

    // =========================================================================
    // 2) BardInstrumentItem — Liras & Alaúdes Sônicos
    // =========================================================================

    public record BardSpec(
            String categoryLabel,
            float damage,
            double radius,
            double knockback,
            int manaCost,
            int cooldownTicks,
            int regenAmp,
            int regenTicks,
            int speedAmp,
            int speedTicks,
            boolean grantStrength,
            String specialDescription
    ) {
    }

    public static final class BardInstrumentItem extends Item {
        private final BardSpec spec;

        public BardInstrumentItem(Settings settings, BardSpec spec) {
            super(settings);
            this.spec = spec;
        }

        @Override
        public ActionResult use(World world, PlayerEntity user, Hand hand) {
            ItemStack stack = user.getStackInHand(hand);
            if (user.getItemCooldownManager().isCoolingDown(stack)) {
                return ActionResult.PASS;
            }
            if (world.isClient) {
                return ActionResult.SUCCESS;
            }
            if (!(user instanceof ServerPlayerEntity player)) {
                return ActionResult.PASS;
            }

            RpgStateManager state = RpgStateManager.get(player.getServer());
            PlayerRpgData data = state.getOrCreatePlayer(player.getUuid());
            int effectiveCost = ArmorSetEffects.getEffectiveManaCost(player, this.spec.manaCost());

            if (!player.isCreative() && data.mana < effectiveCost) {
                player.sendMessage(Text.literal("§9💧 Mana insuficiente (" + data.mana + "/" + effectiveCost + " MP)"), true);
                return ActionResult.FAIL;
            }

            if (!player.isCreative()) {
                data.mana = Math.max(0, data.mana - effectiveCost);
                state.markDirty();
                RpgEvents.syncPlayer(player);
            }
            player.getItemCooldownManager().set(stack, this.spec.cooldownTicks());
            ModNetworking.broadcastPlayerAnim(player, "bard_symphony");

            ServerWorld sw = player.getServerWorld();
            Vec3d center = player.getPos();
            double r = this.spec.radius();
            float totalDamage = this.spec.damage() + getReforgeBonus(stack);

            // Anel expansivo de notas musicais
            int points = 24;
            for (int ring = 1; ring <= 2; ring++) {
                double ringR = (r * 0.45) * ring;
                for (int i = 0; i < points; i++) {
                    double angle = (Math.PI * 2.0 * i) / points;
                    double px = center.x + Math.cos(angle) * ringR;
                    double pz = center.z + Math.sin(angle) * ringR;
                    sw.spawnParticles(ParticleTypes.NOTE, px, center.y + 1.15, pz, 1, 0.0, 0.0, 0.0, 0.2);
                }
            }

            sw.playSound(null, player.getBlockPos(), SoundEvents.BLOCK_NOTE_BLOCK_HARP.value(), SoundCategory.PLAYERS, 1.0f, 1.25f);
            sw.playSound(null, player.getBlockPos(), SoundEvents.BLOCK_NOTE_BLOCK_BELL.value(), SoundCategory.PLAYERS, 0.85f, 1.05f);

            // Dano sônico + repulsão em inimigos
            Box box = new Box(center.x - r, center.y - 3.0, center.z - r, center.x + r, center.y + 4.0, center.z + r);
            for (LivingEntity enemy : sw.getEntitiesByClass(LivingEntity.class, box, e -> isValidHostileTarget(e, player))) {
                if (enemy.getPos().squaredDistanceTo(center) <= r * r) {
                    ArmorSetEffects.dealManagedMagicDamage(sw, player, enemy, totalDamage, HitDamagePayload.ELEMENT_HOLY);
                    Vec3d diff = enemy.getPos().subtract(center);
                    double len = Math.max(0.15, Math.hypot(diff.x, diff.z));
                    enemy.addVelocity((diff.x / len) * this.spec.knockback(), 0.25, (diff.z / len) * this.spec.knockback());
                    enemy.velocityModified = true;
                }
            }

            // Buffs musicais ativos no lançador e aliados próximos (showParticles = true para ParticleEffects)
            for (ServerPlayerEntity ally : sw.getEntitiesByClass(ServerPlayerEntity.class, box, Entity::isAlive)) {
                ally.addStatusEffect(new StatusEffectInstance(StatusEffects.REGENERATION, this.spec.regenTicks(), this.spec.regenAmp(), false, true, true));
                ally.addStatusEffect(new StatusEffectInstance(StatusEffects.SPEED, this.spec.speedTicks(), this.spec.speedAmp(), false, true, true));
                if (this.spec.grantStrength()) {
                    ally.addStatusEffect(new StatusEffectInstance(StatusEffects.STRENGTH, 120, 0, false, true, true));
                }
                sw.spawnParticles(ParticleTypes.NOTE, ally.getX(), ally.getY() + 1.9, ally.getZ(), 4, 0.3, 0.2, 0.3, 0.2);
            }

            if (!player.isCreative()) {
                stack.damage(1, player, hand == Hand.MAIN_HAND ? EquipmentSlot.MAINHAND : EquipmentSlot.OFFHAND);
            }
            return ActionResult.SUCCESS;
        }

        @Override
        public boolean hasGlint(ItemStack stack) {
            return super.hasGlint(stack) || ReforgeSystem.getLevel(stack) >= 4;
        }

        @Override
        public void appendTooltip(ItemStack stack, TooltipContext context, List<Text> tooltip, TooltipType type) {
            super.appendTooltip(stack, context, tooltip, type);
            String cdSec = String.format(Locale.ROOT, "%.1fs", this.spec.cooldownTicks() / 20.0);
            tooltip.add(Text.literal("§d♫ " + this.spec.categoryLabel() + " §7(Botão Direito)"));
            tooltip.add(Text.literal(String.format(Locale.ROOT, "§c⚔ Dano Sônico: §f%.0f §7| §eRaio: §f%.1fm", this.spec.damage(), this.spec.radius())));
            tooltip.add(Text.literal("§9💧 Custo: §f" + this.spec.manaCost() + " MP §7| §7Recarga: §f" + cdSec));
            tooltip.add(Text.literal("§6★ Efeito: §e" + this.spec.specialDescription()));
            ReforgeSystem.appendUpgradeTooltip(stack, tooltip);
        }
    }

    // =========================================================================
    // 3) AetheriaBowItem — Arcos Reais sem Bloqueio de Flechas Vanilla
    // =========================================================================

    public enum BowEffect {
        TWILIGHT,
        SWIFT_PIERCE,
        HUNTERS_GALE,
        SYLVAN_TEMPEST
    }

    public record BowSpec(
            String categoryLabel,
            float baseDamage,
            int drawTicks,
            float velocity,
            int arrowCount,
            BowEffect effect,
            String specialDescription
    ) {
    }

    public static final class AetheriaBowItem extends Item {
        private final BowSpec spec;

        public AetheriaBowItem(Settings settings, BowSpec spec) {
            super(settings);
            this.spec = spec;
        }

        @Override
        public ActionResult use(World world, PlayerEntity user, Hand hand) {
            // Zero bloqueio de flechas vanilla: sempre inicia o disparo!
            user.setCurrentHand(hand);
            return ActionResult.CONSUME;
        }

        @Override
        public UseAction getUseAction(ItemStack stack) {
            return UseAction.BOW;
        }

        @Override
        public int getMaxUseTime(ItemStack stack, LivingEntity user) {
            return 72000;
        }

        @Override
        public boolean onStoppedUsing(ItemStack stack, World world, LivingEntity user, int remainingUseTicks) {
            if (!(user instanceof PlayerEntity player)) {
                return false;
            }
            int usedTicks = this.getMaxUseTime(stack, user) - remainingUseTicks;
            float pull = Math.min(1.0f, (float) usedTicks / Math.max(4, this.spec.drawTicks()));
            if (pull < 0.15f) {
                return false;
            }

            if (!world.isClient && world instanceof ServerWorld sw && player instanceof ServerPlayerEntity serverPlayer) {
                ModNetworking.broadcastPlayerAnim(serverPlayer, "archer_volley");

                float speed = pull * this.spec.velocity();
                float targetDamage = (this.spec.baseDamage() + getReforgeBonus(stack) + ArmorSetEffects.getRangedDamageBonus(serverPlayer)) * pull;
                // ArrowEntity aplica dano proporcional à velocidade: ajustamos base para o dano real bater exatamente no targetDamage
                double arrowBaseDamage = Math.max(2.0, targetDamage / Math.max(1.2, speed));

                int count = this.spec.arrowCount();
                float[] yawOffsets = (count == 3) ? new float[]{0.0f, -7.0f, 7.0f} : new float[]{0.0f};

                for (float yawOffset : yawOffsets) {
                    ArrowEntity arrow = new ArrowEntity(sw, serverPlayer, new ItemStack(Items.ARROW), stack);
                    arrow.setVelocity(serverPlayer, serverPlayer.getPitch(), serverPlayer.getYaw() + yawOffset, 0.0f, speed, 0.6f);
                    arrow.setDamage(arrowBaseDamage);
                    arrow.setCritical(pull >= 0.8f);
                    arrow.pickupType = PersistentProjectileEntity.PickupPermission.CREATIVE_ONLY;

                    switch (this.spec.effect()) {
                        case TWILIGHT -> {
                            arrow.addEffect(new StatusEffectInstance(StatusEffects.DARKNESS, 80, 0, false, true, true));
                            arrow.addEffect(new StatusEffectInstance(StatusEffects.SLOWNESS, 80, 0, false, true, true));
                            arrow.addEffect(new StatusEffectInstance(StatusEffects.GLOWING, 100, 0, false, true, true));
                        }
                        case SWIFT_PIERCE -> arrow.setCritical(true);
                        case HUNTERS_GALE -> arrow.addEffect(new StatusEffectInstance(StatusEffects.SLOWNESS, 80, 1, false, true, true));
                        case SYLVAN_TEMPEST -> {
                            arrow.addEffect(new StatusEffectInstance(StatusEffects.GLOWING, 120, 0, false, true, true));
                            arrow.addEffect(new StatusEffectInstance(StatusEffects.POISON, 80, 1, false, true, true));
                        }
                    }

                    sw.spawnEntity(arrow);
                }

                // Partículas e efeitos ao disparar
                Vec3d muzzle = serverPlayer.getEyePos().add(serverPlayer.getRotationVector().normalize().multiply(0.9));
                switch (this.spec.effect()) {
                    case TWILIGHT -> {
                        sw.spawnParticles(ParticleTypes.END_ROD, muzzle.x, muzzle.y, muzzle.z, 8, 0.2, 0.2, 0.2, 0.05);
                        sw.spawnParticles(ParticleTypes.PORTAL, muzzle.x, muzzle.y, muzzle.z, 8, 0.25, 0.25, 0.25, 0.06);
                    }
                    case SWIFT_PIERCE -> sw.spawnParticles(ParticleTypes.CRIT, muzzle.x, muzzle.y, muzzle.z, 6, 0.15, 0.15, 0.15, 0.08);
                    case HUNTERS_GALE -> {
                        serverPlayer.addStatusEffect(new StatusEffectInstance(StatusEffects.SPEED, 60, 1, false, true, true));
                        sw.spawnParticles(ParticleTypes.CLOUD, serverPlayer.getX(), serverPlayer.getY() + 0.4, serverPlayer.getZ(), 10, 0.35, 0.2, 0.35, 0.05);
                    }
                    case SYLVAN_TEMPEST -> {
                        sw.spawnParticles(ParticleTypes.GLOW, muzzle.x, muzzle.y, muzzle.z, 14, 0.4, 0.3, 0.4, 0.06);
                        sw.spawnParticles(ParticleTypes.HAPPY_VILLAGER, muzzle.x, muzzle.y, muzzle.z, 10, 0.35, 0.3, 0.35, 0.05);
                        sw.playSound(null, serverPlayer.getBlockPos(), SoundEvents.BLOCK_AMETHYST_BLOCK_CHIME, SoundCategory.PLAYERS, 0.9f, 1.35f);
                    }
                }

                sw.playSound(null, serverPlayer.getBlockPos(), SoundEvents.ENTITY_ARROW_SHOOT, SoundCategory.PLAYERS, 1.0f, 1.1f + (pull * 0.25f));

                if (!serverPlayer.isCreative()) {
                    EquipmentSlot slot = (serverPlayer.getMainHandStack() == stack) ? EquipmentSlot.MAINHAND : EquipmentSlot.OFFHAND;
                    stack.damage(1, serverPlayer, slot);
                }
            }
            return true;
        }

        @Override
        public boolean hasGlint(ItemStack stack) {
            return super.hasGlint(stack) || ReforgeSystem.getLevel(stack) >= 4;
        }

        @Override
        public void appendTooltip(ItemStack stack, TooltipContext context, List<Text> tooltip, TooltipType type) {
            super.appendTooltip(stack, context, tooltip, type);
            String drawSec = String.format(Locale.ROOT, "%.2fs", this.spec.drawTicks() / 20.0);
            String volleyTxt = this.spec.arrowCount() > 1 ? " §d(x" + this.spec.arrowCount() + " flechas)" : "";
            tooltip.add(Text.literal("§a🏹 " + this.spec.categoryLabel() + " §7(Segure Botão Direito)"));
            tooltip.add(Text.literal(String.format(Locale.ROOT, "§c⚔ Dano Base: §f%.0f%s §7| §eCarga: §f%s", this.spec.baseDamage(), volleyTxt, drawSec)));
            tooltip.add(Text.literal("§b∞ Flechas Arcanas §7(não exige flechas no inventário)"));
            tooltip.add(Text.literal("§6★ Efeito: §e" + this.spec.specialDescription()));
            ReforgeSystem.appendUpgradeTooltip(stack, tooltip);
        }
    }
}
