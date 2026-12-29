package com.aetheria.rpg;

import java.util.Locale;

/**
 * Biblioteca completa das 24 magias ativas do Aetheria RPG (8 classes x 3 magias,
 * sendo 16 habilidades base + 8 Ultimates Tier-3 desbloqueadas na Árvore de Talentos).
 * Enum puro (sem imports client-only) seguro no servidor dedicado e no cliente.
 */
public enum RpgSkill {
    GUERREIRO_1("guerreiro_1", "guerreiro", 1, false, "whirlwind_slash", "Girar Lâmina", "Girar", 20, 100, 0xFFF59E0B, "§6"),
    GUERREIRO_2("guerreiro_2", "guerreiro", 2, false, "seismic_slam", "Terremoto", "Terrem.", 40, 220, 0xFFF59E0B, "§6"),
    GUERREIRO_3("guerreiro_3", "guerreiro", 3, true, "ultimate_ascension", "Colosso Imortal", "Colosso", 70, 400, 0xFFF59E0B, "§6"),

    BRUXO_1("bruxo_1", "bruxo", 1, false, "dark_invocation", "Dreno Sombrio", "Dreno", 25, 120, 0xFFA855F7, "§5"),
    BRUXO_2("bruxo_2", "bruxo", 2, false, "dark_invocation", "Maldição Abissal", "Maldiç.", 35, 200, 0xFFA855F7, "§5"),
    BRUXO_3("bruxo_3", "bruxo", 3, true, "dark_invocation", "Apocalipse Abissal", "Apocalipse", 75, 420, 0xFFA855F7, "§5"),

    MAGO_1("mago_1", "mago", 1, false, "arcane_cast", "Bola de Fogo", "Fogo", 30, 120, 0xFF38BDF8, "§b"),
    MAGO_2("mago_2", "mago", 2, false, "arcane_cast", "Nova Arcana", "Arcana", 45, 240, 0xFF38BDF8, "§b"),
    MAGO_3("mago_3", "mago", 3, true, "ultimate_ascension", "Meteoro Astral", "Meteoro", 80, 440, 0xFF38BDF8, "§b"),

    PALADINO_1("paladino_1", "paladino", 1, false, "holy_blessing", "Cura Sagrada", "Cura", 25, 160, 0xFFFDE047, "§e"),
    PALADINO_2("paladino_2", "paladino", 2, false, "seismic_slam", "Julgamento Divino", "Julgam.", 35, 200, 0xFFFDE047, "§e"),
    PALADINO_3("paladino_3", "paladino", 3, true, "holy_blessing", "Santuário Celestial", "Santuário", 70, 420, 0xFFFDE047, "§e"),

    VAMPIRO_1("vampiro_1", "vampiro", 1, false, "crimson_lunge", "Dreno de Vida", "Vida", 20, 120, 0xFFFB7185, "§c"),
    VAMPIRO_2("vampiro_2", "vampiro", 2, false, "crimson_lunge", "Chuva Carmesim", "Carmes.", 40, 220, 0xFFFB7185, "§c"),
    VAMPIRO_3("vampiro_3", "vampiro", 3, true, "crimson_lunge", "Senhor do Sangue", "Sg. Sangue", 70, 400, 0xFFFB7185, "§c"),

    BARDO_1("bardo_1", "bardo", 1, false, "bard_symphony", "Canção Curadora", "Canção", 25, 160, 0xFF34D399, "§a"),
    BARDO_2("bardo_2", "bardo", 2, false, "bard_symphony", "Sinfonia de Guerra", "Sinfon.", 35, 220, 0xFF34D399, "§a"),
    BARDO_3("bardo_3", "bardo", 3, true, "bard_symphony", "Ópera do Destino", "Ópera", 70, 420, 0xFF34D399, "§a"),

    ARQUEIRO_1("arqueiro_1", "arqueiro", 1, false, "archer_volley", "Chuva de Flechas", "Flechas", 25, 140, 0xFFA3E635, "§2"),
    ARQUEIRO_2("arqueiro_2", "arqueiro", 2, false, "shadow_strike", "Passo Sombra", "Sombra", 20, 140, 0xFFA3E635, "§2"),
    ARQUEIRO_3("arqueiro_3", "arqueiro", 3, true, "archer_volley", "Tempestade Estelar", "Estelar", 70, 400, 0xFFA3E635, "§2"),

    ASSASSINO_1("assassino_1", "assassino", 1, false, "shadow_strike", "Corte Silencioso", "Corte", 25, 130, 0xFFC084FC, "§d"),
    ASSASSINO_2("assassino_2", "assassino", 2, false, "whirlwind_slash", "Chuva de Adagas", "Adagas", 40, 220, 0xFFC084FC, "§d"),
    ASSASSINO_3("assassino_3", "assassino", 3, true, "shadow_strike", "Dança das Mil Lâminas", "Mil Lâminas", 70, 400, 0xFFC084FC, "§d");

    public final String id;
    public final String classSlug;
    public final int slotIndex;
    public final boolean isUltimate;
    public final String animId;
    public final String displayName;
    public final String shortName;
    public final int cost;
    public final int cdTicks;
    public final int accentColor;
    public final String colorCode;

    RpgSkill(
            String id,
            String classSlug,
            int slotIndex,
            boolean isUltimate,
            String animId,
            String displayName,
            String shortName,
            int cost,
            int cdTicks,
            int accentColor,
            String colorCode
    ) {
        this.id = id;
        this.classSlug = classSlug;
        this.slotIndex = slotIndex;
        this.isUltimate = isUltimate;
        this.animId = animId;
        this.displayName = displayName;
        this.shortName = shortName;
        this.cost = cost;
        this.cdTicks = cdTicks;
        this.accentColor = accentColor;
        this.colorCode = colorCode;
    }

    public static RpgSkill fromId(String id) {
        if (id == null || id.isBlank()) {
            return null;
        }
        String norm = id.trim().toLowerCase(Locale.ROOT);
        for (RpgSkill skill : values()) {
            if (skill.id.equals(norm)) {
                return skill;
            }
        }
        return null;
    }

    public static RpgSkill defaultForClass(RpgClass cls, int slot) {
        RpgClass effective = (cls != null) ? cls : RpgClass.GUERREIRO;
        int normalizedSlot = (slot == 3) ? 3 : ((slot == 2) ? 2 : 1);
        RpgSkill found = fromId(effective.slug + "_" + normalizedSlot);
        if (found != null) {
            return found;
        }
        return switch (normalizedSlot) {
            case 3 -> GUERREIRO_3;
            case 2 -> GUERREIRO_2;
            default -> GUERREIRO_1;
        };
    }

    public static RpgSkill defaultForClassSlug(String classSlug, int slot) {
        return defaultForClass(RpgClass.fromSlug(classSlug), slot);
    }

    public static RpgSkill resolveOrDefault(String id, String fallbackClassSlug, int slot) {
        RpgSkill found = fromId(id);
        return found != null ? found : defaultForClassSlug(fallbackClassSlug, slot);
    }

    public RpgClass rpgClass() {
        RpgClass cls = RpgClass.fromSlug(this.classSlug);
        return cls != null ? cls : RpgClass.GUERREIRO;
    }
}
