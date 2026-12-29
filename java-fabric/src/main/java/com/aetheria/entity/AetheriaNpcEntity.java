package com.aetheria.entity;

import net.minecraft.entity.EntityType;
import net.minecraft.entity.ai.goal.LookAroundGoal;
import net.minecraft.entity.ai.goal.LookAtEntityGoal;
import net.minecraft.entity.ai.goal.SwimGoal;
import net.minecraft.entity.ai.goal.WanderAroundFarGoal;
import net.minecraft.entity.attribute.DefaultAttributeContainer;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.mob.PathAwareEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Hand;
import net.minecraft.world.World;

/**
 * Interactive RPG NPC shared by npc_elder, npc_merchant, and npc_trainer.
 * Delivers Portuguese RPG lore, class advice, crafting tips, and boss hints on right-click.
 */
public class AetheriaNpcEntity extends PathAwareEntity {
    private static final String[] ELDER_LINES = {
        "§6[Ancião de Aetheria] §fOs quatro Selos dos Reinos despertaram. Pressione §e[K]§f para abrir o Menu RPG e escolher sua classe!",
        "§6[Ancião de Aetheria] §fNo Nether de §cUmbra Pyra§f ergue-se a Catedral Abobadada — morada de §cIgnaroth§f e seus Rastejadores de Magma.",
        "§6[Ancião de Aetheria] §fViaje ao §bÉter Celeste§f e ao §5Abismo Estelar§f usando a Bússola Dimensional ou o Núcleo de Portal.",
        "§6[Ancião de Aetheria] §fUse §e[R]§f e §d[G]§f (ou os atalhos ⚡1/⚡2) para lançar suas magias de classe em combate!"
    };

    private static final String[] MERCHANT_LINES = {
        "§a[Mercador Rúnico] §fForje minérios de §eÂmbar§f, §7Aço§f, §bMithril§f e §5Adamantita§f para evoluir seu arsenal!",
        "§a[Mercador Rúnico] §fUse o §6Martelo Rúnico§f segurando sua arma na outra mão para reforjá-la até §d+5 MÍTICO§f!",
        "§a[Mercador Rúnico] §fOs chefes de Aetheria dropam relíquias únicas: §cMontante de Ignis§f, §bLâmina Celestial§f e §5Selo do Eclipse§f.",
        "§a[Mercador Rúnico] §fGuarde seus §cFragmentos de Ignis§f e §bEssências do Éter§f para criar equipamentos lendários!"
    };

    private static final String[] TRAINER_LINES = {
        "§b[Mestre de Combate] §fObserve os anéis de partículas dos Chefes! Todo poder especial tem um aviso antes do impacto.",
        "§b[Mestre de Combate] §fContra o §6Golem Ancestral§f, recue quando o Martelo Sísmico brilhar; contra o §bArconte§f, saia das marcas do Julgamento!",
        "§b[Mestre de Combate] §fO §5Cristal de Fenda§f invoca 5 ondas de desafio arcano — ótimo para farmar XP e subir de nível rápido!",
        "§b[Mestre de Combate] §fCombine §e[R]§f + ataques corpo a corpo e alterne o HUD com §e[H]§f para dominar qualquer arena!"
    };

    private int dialogueCursor = 0;

    public AetheriaNpcEntity(EntityType<? extends PathAwareEntity> entityType, World world) {
        super(entityType, world);
    }

    public static DefaultAttributeContainer.Builder createAttributes() {
        return PathAwareEntity.createMobAttributes()
                .add(EntityAttributes.MAX_HEALTH, 400.0)
                .add(EntityAttributes.MOVEMENT_SPEED, 0.16)
                .add(EntityAttributes.KNOCKBACK_RESISTANCE, 1.0);
    }

    @Override
    protected void initGoals() {
        this.goalSelector.add(0, new SwimGoal(this));
        this.goalSelector.add(2, new LookAtEntityGoal(this, PlayerEntity.class, 10.0F));
        this.goalSelector.add(4, new WanderAroundFarGoal(this, 0.45));
        this.goalSelector.add(5, new LookAroundGoal(this));
    }

    @Override
    public boolean cannotDespawn() {
        return true;
    }

    @Override
    protected ActionResult interactMob(PlayerEntity player, Hand hand) {
        if (!this.getWorld().isClient && hand == Hand.MAIN_HAND) {
            String[] pool;
            if (this.getType() == ModEntities.NPC_MERCHANT) {
                pool = MERCHANT_LINES;
            } else if (this.getType() == ModEntities.NPC_TRAINER) {
                pool = TRAINER_LINES;
            } else {
                pool = ELDER_LINES;
            }
            String line = pool[this.dialogueCursor % pool.length];
            this.dialogueCursor++;
            player.sendMessage(Text.literal(line), false);
            this.playSound(SoundEvents.ENTITY_VILLAGER_YES, 1.0F, 1.0F);
        }
        return ActionResult.SUCCESS;
    }
}
