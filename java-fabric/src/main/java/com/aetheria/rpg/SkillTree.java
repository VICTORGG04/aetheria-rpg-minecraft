package com.aetheria.rpg;

import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/**
 * Árvore de Talentos RPG de Aetheria v4.3 (4 ramos x 6 tiers = 24 nós).
 * Classe Java pura (zero imports client-only ou net.minecraft.*) — segura no cliente e servidor.
 */
public final class SkillTree {

    private SkillTree() {
    }

    public enum Branch {
        COMBAT("Fúria Bélica", 0xFFEF4444),
        ARCANE("Fluxo Astral", 0xFF38BDF8),
        GUARDIAN("Bastião Imortal", 0xFFF59E0B),
        HUNTER("Senda do Caçador", 0xFF10B981);

        public final String displayName;
        public final int color;

        Branch(String displayName, int color) {
            this.displayName = displayName;
            this.color = color;
        }
    }

    public enum Node {
        // =====================================================================
        // COMBAT — Fúria Bélica (6 tiers)
        // =====================================================================
        SHARP_BLADE(
                "sharp_blade", Branch.COMBAT, 1, 5, 0,
                "Lâmina Afiada",
                "+4% de dano com armas por rank."
        ) {
            @Override
            public String formatBonus(int rank) {
                return "+" + (clamp(rank) * 4) + "% Dano de Arma";
            }
        },
        CRIT_CHANCE(
                "crit_chance", Branch.COMBAT, 2, 5, 2,
                "Golpe Preciso",
                "+5% de chance de acerto crítico por rank."
        ) {
            @Override
            public String formatBonus(int rank) {
                return "+" + (clamp(rank) * 5) + "% Chance Crítica";
            }
        },
        DEVASTATING_BLOW(
                "devastating_blow", Branch.COMBAT, 3, 3, 5,
                "Golpe Devastador",
                "+15% de dano crítico e +10% de resistência a repulsão por rank."
        ) {
            @Override
            public String formatBonus(int rank) {
                int r = clamp(rank);
                return "+" + (r * 15) + "% Dano Crít. / +" + (r * 10) + "% Anti-KB";
            }
        },
        BATTLE_FRENZY(
                "battle_frenzy", Branch.COMBAT, 4, 3, 8,
                "Frenesi Bélico",
                "+6% de velocidade de ataque por rank."
        ) {
            @Override
            public String formatBonus(int rank) {
                return "+" + (clamp(rank) * 6) + "% Vel. Ataque";
            }
        },
        BLOODLUST(
                "bloodlust", Branch.COMBAT, 5, 3, 11,
                "Sede de Sangue",
                "+3% de roubo de vida em ataques e habilidades por rank."
        ) {
            @Override
            public String formatBonus(int rank) {
                return "+" + (clamp(rank) * 3) + "% Roubo de Vida";
            }
        },
        CLASS_ULTIMATE(
                "class_ultimate", Branch.COMBAT, 6, 1, 14,
                "Ascensão Suprema",
                "Desbloqueia as 8 Ultimates Tier-3 (⚡3 [V]) e concede +10% em todo dano."
        ) {
            @Override
            public String formatBonus(int rank) {
                return clamp(rank) > 0 ? "Ultimates Tier-3 + +10% Dano Global" : "Bloqueado";
            }
        },

        // =====================================================================
        // ARCANE — Fluxo Astral (6 tiers)
        // =====================================================================
        ASTRAL_RESERVOIR(
                "astral_reservoir", Branch.ARCANE, 1, 5, 0,
                "Reservatório Astral",
                "+20 de Mana Máxima por rank."
        ) {
            @Override
            public String formatBonus(int rank) {
                return "+" + (clamp(rank) * 20) + " Mana Máx.";
            }
        },
        ETHEREAL_MEDITATION(
                "ethereal_meditation", Branch.ARCANE, 2, 5, 2,
                "Meditação Etérea",
                "+15% de regeneração de Mana por rank."
        ) {
            @Override
            public String formatBonus(int rank) {
                return "+" + (clamp(rank) * 15) + "% Regen. Mana";
            }
        },
        MYSTIC_POWER(
                "mystic_power", Branch.ARCANE, 3, 5, 5,
                "Poder Místico",
                "+6% de dano em habilidades, cajados, varinhas e alaúdes por rank."
        ) {
            @Override
            public String formatBonus(int rank) {
                return "+" + (clamp(rank) * 6) + "% Poder Mágico";
            }
        },
        RUNIC_HASTE(
                "runic_haste", Branch.ARCANE, 4, 3, 8,
                "Aceleração Rúnica",
                "-7% de tempo de recarga nas habilidades por rank."
        ) {
            @Override
            public String formatBonus(int rank) {
                return "-" + (clamp(rank) * 7) + "% Recarga";
            }
        },
        ARCANE_ECONOMY(
                "arcane_economy", Branch.ARCANE, 5, 3, 11,
                "Economia Arcana",
                "-8% de custo de Mana em habilidades e armas mágicas por rank."
        ) {
            @Override
            public String formatBonus(int rank) {
                return "-" + (clamp(rank) * 8) + "% Custo Mana";
            }
        },
        COSMIC_RESONANCE(
                "cosmic_resonance", Branch.ARCANE, 6, 1, 14,
                "Ressonância Cósmica",
                "30% de chance ao conjurar magia de reembolsar 50% de Mana e disparar Nova Arcana AoE."
        ) {
            @Override
            public String formatBonus(int rank) {
                return clamp(rank) > 0 ? "30% Reembolso 50% MP + Nova Arcana" : "Bloqueado";
            }
        },

        // =====================================================================
        // GUARDIAN — Bastião Imortal (6 tiers)
        // =====================================================================
        TITAN_BLOOD(
                "titan_blood", Branch.GUARDIAN, 1, 5, 0,
                "Sangue de Titã",
                "+4 de Vida Máxima (+2 corações) por rank."
        ) {
            @Override
            public String formatBonus(int rank) {
                return "+" + (clamp(rank) * 4) + " Vida Máx.";
            }
        },
        ADAMANT_SKIN(
                "adamant_skin", Branch.GUARDIAN, 2, 5, 2,
                "Pele de Adamantita",
                "+1,5 Armadura e +0,5 Resistência de Armadura por rank."
        ) {
            @Override
            public String formatBonus(int rank) {
                int r = clamp(rank);
                return String.format(Locale.ROOT, "+%.1f Armad. / +%.1f Resist.", r * 1.5, r * 0.5);
            }
        },
        ELEMENTAL_SHIELD(
                "elemental_shield", Branch.GUARDIAN, 3, 3, 5,
                "Escudo Elemental",
                "-10% de dano de fogo, magia, wither e explosões por rank."
        ) {
            @Override
            public String formatBonus(int rank) {
                return "-" + (clamp(rank) * 10) + "% Dano Elemental";
            }
        },
        VITAL_REGEN(
                "vital_regen", Branch.GUARDIAN, 4, 3, 8,
                "Regeneração Vital",
                "Regenera +0,5 HP a cada 2,5 segundos por rank."
        ) {
            @Override
            public String formatBonus(int rank) {
                return String.format(Locale.ROOT, "+%.1f HP / 2.5s", clamp(rank) * 0.5);
            }
        },
        RUNIC_THORNS(
                "runic_thorns", Branch.GUARDIAN, 5, 3, 11,
                "Espinhos Rúnicos",
                "Reflete 12% do dano corpo-a-corpo sofrido por rank."
        ) {
            @Override
            public String formatBonus(int rank) {
                return (clamp(rank) * 12) + "% Reflexo Melee";
            }
        },
        PHOENIX_AEGIS(
                "phoenix_aegis", Branch.GUARDIAN, 6, 1, 14,
                "Égide da Fênix",
                "Evita a morte a cada 180s restaurando 40% HP + Absorção IV + explosão dourada."
        ) {
            @Override
            public String formatBonus(int rank) {
                return clamp(rank) > 0 ? "Ressurreição 40% HP + Abs. IV (180s)" : "Bloqueado";
            }
        },

        // =====================================================================
        // HUNTER — Senda do Caçador (6 tiers)
        // =====================================================================
        WIND_STEPS(
                "wind_steps", Branch.HUNTER, 1, 5, 0,
                "Passos do Vento",
                "+4% de velocidade de movimento por rank."
        ) {
            @Override
            public String formatBonus(int rank) {
                return "+" + (clamp(rank) * 4) + "% Velocidade";
            }
        },
        SHADOW_REFLEX(
                "shadow_reflex", Branch.HUNTER, 2, 3, 2,
                "Reflexo Sombrio",
                "+5% de chance de esquivar completamente de ataques por rank."
        ) {
            @Override
            public String formatBonus(int rank) {
                return "+" + (clamp(rank) * 5) + "% Esquiva";
            }
        },
        MASTER_HUNTER(
                "master_hunter", Branch.HUNTER, 3, 3, 5,
                "Caçador Mestre",
                "+15% de ganho de XP RPG por rank."
        ) {
            @Override
            public String formatBonus(int rank) {
                return "+" + (clamp(rank) * 15) + "% XP RPG";
            }
        },
        EXPLORER_FORTUNE(
                "explorer_fortune", Branch.HUNTER, 4, 3, 8,
                "Fortuna do Explorador",
                "+12% de chance de drop bônus ao derrotar inimigos por rank."
        ) {
            @Override
            public String formatBonus(int rank) {
                return "+" + (clamp(rank) * 12) + "% Drop Bônus";
            }
        },
        RUNESMITH_BLESSING(
                "runesmith_blessing", Branch.HUNTER, 5, 3, 11,
                "Bênção do Forjador",
                "+4% aditivo na chance de sucesso do Martelo Rúnico por rank."
        ) {
            @Override
            public String formatBonus(int rank) {
                return "+" + (clamp(rank) * 4) + "% Chance Forja";
            }
        },
        REALM_SOVEREIGN(
                "realm_sovereign", Branch.HUNTER, 6, 1, 14,
                "Soberano dos Reinos",
                "-50% dano de queda, Visão Noturna permanente e -1 peça para Full Armor Set (mín. 2)."
        ) {
            @Override
            public String formatBonus(int rank) {
                return clamp(rank) > 0 ? "-50% Queda · Visão Noturna · Set -1" : "Bloqueado";
            }
        };

        public final String id;
        public final Branch branch;
        public final int tier;
        public final int maxRank;
        public final int reqBranchPoints;
        public final String displayName;
        public final String description;

        Node(
                String id,
                Branch branch,
                int tier,
                int maxRank,
                int reqBranchPoints,
                String displayName,
                String description
        ) {
            this.id = id;
            this.branch = branch;
            this.tier = tier;
            this.maxRank = maxRank;
            this.reqBranchPoints = reqBranchPoints;
            this.displayName = displayName;
            this.description = description;
        }

        public abstract String formatBonus(int rank);

        public boolean isKeystone() {
            return this.tier == 6;
        }

        protected int clamp(int rank) {
            return Math.max(0, Math.min(this.maxRank, rank));
        }

        public static Node fromId(String id) {
            if (id == null || id.isBlank()) {
                return null;
            }
            String norm = id.trim().toLowerCase(Locale.ROOT);
            for (Node node : values()) {
                if (node.id.equals(norm)) {
                    return node;
                }
            }
            return null;
        }
    }

    // =========================================================================
    // Static Helpers
    // =========================================================================

    public static int totalAvailablePoints(int level, int bonusPoints) {
        int lv = Math.max(1, level);
        return 1 + (lv - 1) + (lv / 5) * 2 + Math.max(0, bonusPoints);
    }

    public static Map<String, Integer> decodeRanks(String encoded) {
        Map<String, Integer> map = new LinkedHashMap<>();
        if (encoded == null || encoded.isBlank()) {
            return map;
        }
        String[] parts = encoded.split(",");
        for (String part : parts) {
            if (part == null || part.isBlank()) {
                continue;
            }
            int sep = part.indexOf(':');
            if (sep <= 0 || sep >= part.length() - 1) {
                continue;
            }
            String key = part.substring(0, sep).trim().toLowerCase(Locale.ROOT);
            Node node = Node.fromId(key);
            if (node == null) {
                continue;
            }
            try {
                int rank = Integer.parseInt(part.substring(sep + 1).trim());
                int clamped = Math.max(0, Math.min(node.maxRank, rank));
                if (clamped > 0) {
                    map.put(node.id, clamped);
                }
            } catch (NumberFormatException ignored) {
            }
        }
        return map;
    }

    public static String encodeRanks(Map<String, Integer> ranks) {
        if (ranks == null || ranks.isEmpty()) {
            return "";
        }
        StringBuilder sb = new StringBuilder();
        for (Node node : Node.values()) {
            Integer raw = ranks.get(node.id);
            if (raw == null || raw <= 0) {
                continue;
            }
            int clamped = Math.min(node.maxRank, raw);
            if (sb.length() > 0) {
                sb.append(',');
            }
            sb.append(node.id).append(':').append(clamped);
        }
        return sb.toString();
    }

    public static int getRank(Map<String, Integer> ranks, Node node) {
        if (ranks == null || node == null) {
            return 0;
        }
        Integer raw = ranks.get(node.id);
        if (raw == null || raw <= 0) {
            return 0;
        }
        return Math.min(node.maxRank, raw);
    }

    public static int branchPoints(Map<String, Integer> ranks, Branch branch) {
        if (ranks == null || branch == null) {
            return 0;
        }
        int total = 0;
        for (Node node : Node.values()) {
            if (node.branch == branch) {
                total += getRank(ranks, node);
            }
        }
        return total;
    }

    public static int spentPoints(Map<String, Integer> ranks) {
        if (ranks == null || ranks.isEmpty()) {
            return 0;
        }
        int total = 0;
        for (Node node : Node.values()) {
            total += getRank(ranks, node);
        }
        return total;
    }

    public static boolean canInvest(Map<String, Integer> ranks, int availableUnspent, Node node) {
        if (node == null || availableUnspent <= 0) {
            return false;
        }
        int current = getRank(ranks, node);
        if (current >= node.maxRank) {
            return false;
        }
        return branchPoints(ranks, node.branch) >= node.reqBranchPoints;
    }

    public static List<Node> nodesForBranch(Branch branch) {
        if (branch == null) {
            return Collections.emptyList();
        }
        List<Node> out = new ArrayList<>(6);
        for (Node node : Node.values()) {
            if (node.branch == branch) {
                out.add(node);
            }
        }
        return out;
    }
}
