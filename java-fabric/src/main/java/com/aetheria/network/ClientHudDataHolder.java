package com.aetheria.network;

import com.aetheria.rpg.SkillTree;

import java.util.Collections;
import java.util.Map;

/**
 * Pure Java holder for synchronized RPG HUD & Skill Tree data.
 * Contains zero client-only imports so it is safe on dedicated servers and client threads alike.
 */
public final class ClientHudDataHolder {

    public static volatile String classSlug = "";
    public static volatile int level = 1;
    public static volatile int xp = 0;
    public static volatile int nextXp = 100;
    public static volatile int mana = 100;
    public static volatile int maxMana = 100;
    public static volatile int cd1Ticks = 0;
    public static volatile int cd2Ticks = 0;
    public static volatile int cd3Ticks = 0;
    public static volatile String realmName = "Overworld";
    public static volatile String skill1Id = "guerreiro_1";
    public static volatile String skill2Id = "guerreiro_2";
    public static volatile String skill3Id = "guerreiro_3";
    public static volatile int unspentSkillPoints = 1;
    public static volatile String encodedTreeRanks = "";

    private static volatile String cachedEncoded = "";
    private static volatile Map<String, Integer> cachedRanks = Collections.emptyMap();

    private ClientHudDataHolder() {
    }

    public static void update(SyncRpgHudPayload payload) {
        if (payload == null) {
            return;
        }
        classSlug = payload.classSlug() != null ? payload.classSlug() : "";
        level = Math.max(1, payload.level());
        xp = Math.max(0, payload.xp());
        nextXp = Math.max(1, payload.nextXp());
        mana = Math.max(0, payload.mana());
        maxMana = Math.max(1, payload.maxMana());
        cd1Ticks = Math.max(0, payload.cd1Ticks());
        cd2Ticks = Math.max(0, payload.cd2Ticks());
        cd3Ticks = Math.max(0, payload.cd3Ticks());
        realmName = (payload.realmName() != null && !payload.realmName().isBlank())
                ? payload.realmName()
                : "Overworld";
        skill1Id = (payload.skill1Id() != null && !payload.skill1Id().isBlank())
                ? payload.skill1Id()
                : "guerreiro_1";
        skill2Id = (payload.skill2Id() != null && !payload.skill2Id().isBlank())
                ? payload.skill2Id()
                : "guerreiro_2";
        skill3Id = (payload.skill3Id() != null && !payload.skill3Id().isBlank())
                ? payload.skill3Id()
                : "guerreiro_3";
        unspentSkillPoints = Math.max(0, payload.unspentSkillPoints());
        String encoded = payload.encodedTreeRanks() != null ? payload.encodedTreeRanks() : "";
        encodedTreeRanks = encoded;
        if (!encoded.equals(cachedEncoded)) {
            cachedRanks = Collections.unmodifiableMap(SkillTree.decodeRanks(encoded));
            cachedEncoded = encoded;
        }
    }

    public static int getTreeRank(SkillTree.Node node) {
        if (node == null) {
            return 0;
        }
        String current = encodedTreeRanks;
        if (!current.equals(cachedEncoded)) {
            cachedRanks = Collections.unmodifiableMap(SkillTree.decodeRanks(current));
            cachedEncoded = current;
        }
        return SkillTree.getRank(cachedRanks, node);
    }

    public static Map<String, Integer> getTreeRanks() {
        String current = encodedTreeRanks;
        if (!current.equals(cachedEncoded)) {
            cachedRanks = Collections.unmodifiableMap(SkillTree.decodeRanks(current));
            cachedEncoded = current;
        }
        return cachedRanks;
    }

    public static void reset() {
        classSlug = "";
        level = 1;
        xp = 0;
        nextXp = 100;
        mana = 100;
        maxMana = 100;
        cd1Ticks = 0;
        cd2Ticks = 0;
        cd3Ticks = 0;
        realmName = "Overworld";
        skill1Id = "guerreiro_1";
        skill2Id = "guerreiro_2";
        skill3Id = "guerreiro_3";
        unspentSkillPoints = 1;
        encodedTreeRanks = "";
        cachedEncoded = "";
        cachedRanks = Collections.emptyMap();
    }
}
