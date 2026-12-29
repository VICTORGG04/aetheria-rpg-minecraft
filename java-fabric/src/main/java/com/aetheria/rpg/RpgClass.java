package com.aetheria.rpg;

import java.util.Locale;

public enum RpgClass {
    GUERREIRO(
            "guerreiro",
            "Guerreiro",
            "Tanque corpo-a-corpo com golpes em área e resistência.",
            "guerreiro_1_arma",
            "Girar Lâmina", 20, 100,
            "Terremoto", 40, 220
    ),
    BRUXO(
            "bruxo",
            "Bruxo",
            "Magia sombria de dreno vital e maldições debilitantes.",
            "bruxo_1_arma",
            "Dreno Sombrio", 25, 120,
            "Maldição Abissal", 35, 200
    ),
    MAGO(
            "mago",
            "Mago",
            "Explosões elementais à distância e teleporte arcano.",
            "mago_1_arma",
            "Bola de Fogo", 30, 120,
            "Nova Arcana", 45, 240
    ),
    PALADINO(
            "paladino",
            "Paladino",
            "Guardião sagrado com cura em área e julgamento radiante.",
            "paladino_1_arma",
            "Cura Sagrada", 25, 160,
            "Julgamento Divino", 35, 200
    ),
    VAMPIRO(
            "vampiro",
            "Vampiro",
            "Predador noturno que rouba vida e se dissolve em névoa.",
            "vampiro_1_arma",
            "Dreno de Vida", 20, 120,
            "Chuva Carmesim", 40, 220
    ),
    BARDO(
            "bardo",
            "Bardo",
            "Acordes arcanos que curam, aceleram e inspiram aliados.",
            "bardo_1_arma",
            "Canção Curadora", 25, 160,
            "Sinfonia de Guerra", 35, 220
    ),
    ARQUEIRO(
            "arqueiro",
            "Arqueiro",
            "Precisão letal, chuva de flechas e mobilidade ágil.",
            "arqueiro_1_arma",
            "Chuva de Flechas", 25, 140,
            "Passo Sombra", 20, 140
    ),
    ASSASSINO(
            "assassino",
            "Assassino",
            "Ataques furtivos fulminantes, veneno e invisibilidade.",
            "assassino_1_arma",
            "Corte Silencioso", 25, 130,
            "Chuva de Adagas", 40, 220
    );

    public final String slug;
    public final String displayName;
    public final String description;
    public final String starterWeaponName;
    public final String skill1Name;
    public final int skill1Cost;
    public final int skill1CdTicks;
    public final String skill2Name;
    public final int skill2Cost;
    public final int skill2CdTicks;

    RpgClass(
            String slug,
            String displayName,
            String description,
            String starterWeaponName,
            String skill1Name,
            int skill1Cost,
            int skill1CdTicks,
            String skill2Name,
            int skill2Cost,
            int skill2CdTicks
    ) {
        this.slug = slug;
        this.displayName = displayName;
        this.description = description;
        this.starterWeaponName = starterWeaponName;
        this.skill1Name = skill1Name;
        this.skill1Cost = skill1Cost;
        this.skill1CdTicks = skill1CdTicks;
        this.skill2Name = skill2Name;
        this.skill2Cost = skill2Cost;
        this.skill2CdTicks = skill2CdTicks;
    }

    public static RpgClass fromSlug(String slug) {
        if (slug == null || slug.isBlank()) {
            return null;
        }
        String norm = slug.trim().toLowerCase(Locale.ROOT);
        for (RpgClass c : values()) {
            if (c.slug.equals(norm) || c.displayName.toLowerCase(Locale.ROOT).equals(norm)) {
                return c;
            }
        }
        return null;
    }

    public RpgClass next() {
        RpgClass[] all = values();
        return all[(this.ordinal() + 1) % all.length];
    }

    public String defaultSkill1Id() {
        return this.slug + "_1";
    }

    public String defaultSkill2Id() {
        return this.slug + "_2";
    }

    public String defaultSkill3Id() {
        return this.slug + "_3";
    }

    public RpgSkill defaultSkill1() {
        return RpgSkill.defaultForClass(this, 1);
    }

    public RpgSkill defaultSkill2() {
        return RpgSkill.defaultForClass(this, 2);
    }

    public RpgSkill defaultSkill3() {
        return RpgSkill.defaultForClass(this, 3);
    }
}
