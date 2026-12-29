package com.aetheria.rpg;

import net.minecraft.nbt.NbtCompound;

import java.util.Map;

public class PlayerRpgData {

    public String classSlug = "";
    public int level = 1;
    public int xp = 0;
    public int mana = 100;
    public int maxMana = 100;
    public int cd1Ticks = 0;
    public int cd2Ticks = 0;
    public int cd3Ticks = 0;
    public String skill1Id = "guerreiro_1";
    public String skill2Id = "guerreiro_2";
    public String skill3Id = "guerreiro_3";
    public String encodedTreeRanks = "";
    public int bonusSkillPoints = 0;
    public int phoenixCooldownTicks = 0;
    public boolean starterKitGiven = false;
    public int auraMode = 0;
    public int riftClears = 0;

    public int nextXp() {
        return Math.max(100, this.level * 100);
    }

    public int classStage() {
        if (this.level >= 20) {
            return 3;
        }
        if (this.level >= 10) {
            return 2;
        }
        return 1;
    }

    public Map<String, Integer> treeRankMap() {
        return SkillTree.decodeRanks(this.encodedTreeRanks);
    }

    public int getTreeRank(SkillTree.Node node) {
        if (node == null || this.encodedTreeRanks == null || this.encodedTreeRanks.isBlank()) {
            return 0;
        }
        return SkillTree.getRank(treeRankMap(), node);
    }

    public int totalSkillPoints() {
        return SkillTree.totalAvailablePoints(this.level, this.bonusSkillPoints);
    }

    public int spentSkillPoints() {
        return SkillTree.spentPoints(treeRankMap());
    }

    public int unspentSkillPoints() {
        return Math.max(0, totalSkillPoints() - spentSkillPoints());
    }

    public int getAstralManaBonus() {
        return getTreeRank(SkillTree.Node.ASTRAL_RESERVOIR) * 20;
    }

    public void recalculateMaxMana() {
        this.maxMana = 100 + Math.max(0, this.level - 1) * 5 + getAstralManaBonus();
        if (this.mana > this.maxMana) {
            this.mana = this.maxMana;
        }
    }

    public void ensureValidSkills() {
        if (RpgSkill.fromId(this.skill1Id) == null) {
            this.skill1Id = RpgSkill.defaultForClassSlug(this.classSlug, 1).id;
        }
        if (RpgSkill.fromId(this.skill2Id) == null) {
            this.skill2Id = RpgSkill.defaultForClassSlug(this.classSlug, 2).id;
        }
        if (RpgSkill.fromId(this.skill3Id) == null) {
            this.skill3Id = RpgSkill.defaultForClassSlug(this.classSlug, 3).id;
        }
    }

    public NbtCompound toNbt() {
        NbtCompound nbt = new NbtCompound();
        nbt.putString("classSlug", this.classSlug == null ? "" : this.classSlug);
        nbt.putInt("level", this.level);
        nbt.putInt("xp", this.xp);
        nbt.putInt("mana", this.mana);
        nbt.putInt("maxMana", this.maxMana);
        nbt.putInt("cd1Ticks", this.cd1Ticks);
        nbt.putInt("cd2Ticks", this.cd2Ticks);
        nbt.putInt("cd3Ticks", this.cd3Ticks);
        nbt.putString("skill1Id", this.skill1Id == null ? "" : this.skill1Id);
        nbt.putString("skill2Id", this.skill2Id == null ? "" : this.skill2Id);
        nbt.putString("skill3Id", this.skill3Id == null ? "" : this.skill3Id);
        nbt.putString("encodedTreeRanks", this.encodedTreeRanks == null ? "" : this.encodedTreeRanks);
        nbt.putInt("bonusSkillPoints", this.bonusSkillPoints);
        nbt.putInt("phoenixCooldownTicks", this.phoenixCooldownTicks);
        nbt.putBoolean("starterKitGiven", this.starterKitGiven);
        nbt.putInt("auraMode", this.auraMode);
        nbt.putInt("riftClears", this.riftClears);
        return nbt;
    }

    public static PlayerRpgData fromNbt(NbtCompound nbt) {
        PlayerRpgData data = new PlayerRpgData();
        data.classSlug = nbt.getString("classSlug");
        data.level = Math.max(1, nbt.getInt("level"));
        data.xp = Math.max(0, nbt.getInt("xp"));
        data.maxMana = Math.max(100, nbt.getInt("maxMana"));
        data.mana = Math.max(0, Math.min(data.maxMana, nbt.getInt("mana")));
        data.cd1Ticks = Math.max(0, nbt.getInt("cd1Ticks"));
        data.cd2Ticks = Math.max(0, nbt.getInt("cd2Ticks"));
        data.cd3Ticks = Math.max(0, nbt.getInt("cd3Ticks"));
        data.skill1Id = nbt.getString("skill1Id");
        data.skill2Id = nbt.getString("skill2Id");
        data.skill3Id = nbt.getString("skill3Id");
        data.encodedTreeRanks = SkillTree.encodeRanks(SkillTree.decodeRanks(nbt.getString("encodedTreeRanks")));
        data.bonusSkillPoints = Math.max(0, nbt.getInt("bonusSkillPoints"));
        data.phoenixCooldownTicks = Math.max(0, nbt.getInt("phoenixCooldownTicks"));
        data.starterKitGiven = nbt.getBoolean("starterKitGiven");
        data.auraMode = Math.max(0, nbt.getInt("auraMode"));
        data.riftClears = Math.max(0, nbt.getInt("riftClears"));
        data.recalculateMaxMana();
        data.ensureValidSkills();
        return data;
    }
}
