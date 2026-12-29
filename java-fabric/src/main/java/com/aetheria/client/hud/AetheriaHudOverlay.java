package com.aetheria.client.hud;

import com.aetheria.client.keybind.ModKeybindings;
import com.aetheria.network.ClientHudDataHolder;
import com.aetheria.rpg.RpgSkill;
import net.fabricmc.fabric.api.client.rendering.v1.HudRenderCallback;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.font.TextRenderer;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.network.ClientPlayerEntity;
import net.minecraft.client.render.RenderTickCounter;
import net.minecraft.client.util.math.MatrixStack;

import java.util.Locale;

/**
 * Overlay de HUD RPG (canto superior esquerdo) e 3 Badges Quick-Cast (⚡1/⚡2/⚡3 no canto
 * inferior direito) para Aetheria RPG v4.3 — Minecraft Java Edition 1.21.4 (Fabric / Yarn).
 */
public final class AetheriaHudOverlay implements HudRenderCallback {

    public enum HudMode {
        COMPLETO,
        COMPACTO,
        OCULTO
    }

    // Paleta Obsidian-Indigo + Ouro Antigo + Ametista
    public static final int COLOR_BG_PANEL = 0xCC0B0B1B;
    public static final int COLOR_BG_INNER = 0xB814132B;
    public static final int COLOR_BORDER_GOLD = 0xFFD4A843;
    public static final int COLOR_BORDER_GOLD_SOFT = 0x66F5D57A;
    public static final int COLOR_CORNER_RIVET = 0xFFFFE79A;
    public static final int COLOR_TEXT_PRIMARY = 0xFFF8F5EA;
    public static final int COLOR_TEXT_MUTED = 0xFFA5A9C4;
    public static final int COLOR_TEXT_GOLD = 0xFFFCD34D;

    private static final int COLOR_HP_BG = 0xFF2C1018;
    private static final int COLOR_HP_FILL = 0xFFEF4444;
    private static final int COLOR_HP_HIGHLIGHT = 0xFFF87171;

    private static final int COLOR_MANA_BG = 0xFF0E1C38;
    private static final int COLOR_MANA_FILL = 0xFF3B82F6;
    private static final int COLOR_MANA_HIGHLIGHT = 0xFF60A5FA;

    private static final int COLOR_XP_BG = 0xFF102820;
    private static final int COLOR_XP_FILL = 0xFF10B981;
    private static final int COLOR_XP_HIGHLIGHT = 0xFF34D399;

    // Transformação do card RPG superior esquerdo (20% menor, encostado no canto)
    private static final float HUD_OFFSET_X = 2.0f;
    private static final float HUD_OFFSET_Y = 2.0f;
    private static final float HUD_SCALE = 0.8f;

    // Badges Quick-Cast (⚡1 [R], ⚡2 [G], ⚡3 [V] Ultimate)
    private static final int BADGE_W = 46;
    private static final int BADGE_H = 42;
    private static final int BADGE_GAP = 6;
    private static final int COLOR_Q1_ACCENT = 0xFFF59E0B;
    private static final int COLOR_Q1_GLOW = 0x66FDE047;
    private static final int COLOR_Q1_BORDER_READY = 0xFFFDE047;
    private static final int COLOR_Q2_ACCENT = 0xFFA855F7;
    private static final int COLOR_Q2_GLOW = 0x66C084FC;
    private static final int COLOR_Q2_BORDER_READY = 0xFFD8B4FE;
    private static final int COLOR_Q3_ACCENT = 0xFFF43F5E;
    private static final int COLOR_Q3_GLOW = 0x66FB7185;
    private static final int COLOR_Q3_BORDER_READY = 0xFFFACC15;

    private static HudMode currentMode = HudMode.COMPLETO;
    private static int maxObservedCd1 = 100;
    private static int maxObservedCd2 = 120;
    private static int maxObservedCd3 = 400;

    private AetheriaHudOverlay() {
    }

    public static void register() {
        HudRenderCallback.EVENT.register(new AetheriaHudOverlay());
    }

    public static HudMode getMode() {
        return currentMode;
    }

    public static HudMode cycleMode() {
        currentMode = switch (currentMode) {
            case COMPLETO -> HudMode.COMPACTO;
            case COMPACTO -> HudMode.OCULTO;
            case OCULTO -> HudMode.COMPLETO;
        };
        return currentMode;
    }

    public static String getModeDisplayName(HudMode mode) {
        return switch (mode) {
            case COMPLETO -> "Completo";
            case COMPACTO -> "Compacto";
            case OCULTO -> "Oculto";
        };
    }

    @Override
    public void onHudRender(DrawContext context, RenderTickCounter tickCounter) {
        MinecraftClient client = MinecraftClient.getInstance();
        if (client == null || client.player == null || client.options.hudHidden) {
            return;
        }
        if (currentMode == HudMode.OCULTO) {
            return;
        }
        if (client.currentScreen != null) {
            // Mantém as telas do menu RPG / Árvore limpas sem sobrepor barras atrás do painel
            return;
        }

        ClientPlayerEntity player = client.player;
        TextRenderer tr = client.textRenderer;
        int screenW = context.getScaledWindowWidth();
        int screenH = context.getScaledWindowHeight();

        String classSlug = safeString(ClientHudDataHolder.classSlug, "guerreiro");
        int level = Math.max(1, ClientHudDataHolder.level);
        int xp = Math.max(0, ClientHudDataHolder.xp);
        int nextXp = Math.max(1, ClientHudDataHolder.nextXp);
        int mana = Math.max(0, ClientHudDataHolder.mana);
        int maxMana = Math.max(1, ClientHudDataHolder.maxMana);
        int cd1Ticks = Math.max(0, ClientHudDataHolder.cd1Ticks);
        int cd2Ticks = Math.max(0, ClientHudDataHolder.cd2Ticks);
        int cd3Ticks = Math.max(0, ClientHudDataHolder.cd3Ticks);
        int unspentSp = Math.max(0, ClientHudDataHolder.unspentSkillPoints);
        String realmName = safeString(ClientHudDataHolder.realmName, "Overworld");
        RpgSkill skill1 = RpgSkill.resolveOrDefault(ClientHudDataHolder.skill1Id, classSlug, 1);
        RpgSkill skill2 = RpgSkill.resolveOrDefault(ClientHudDataHolder.skill2Id, classSlug, 2);
        RpgSkill skill3 = RpgSkill.resolveOrDefault(ClientHudDataHolder.skill3Id, classSlug, 3);

        float hp = Math.max(0f, player.getHealth());
        float maxHp = Math.max(1f, player.getMaxHealth());

        // Atualiza pico observado de cooldown para barra proporcional de recarga
        if (cd1Ticks > maxObservedCd1) {
            maxObservedCd1 = cd1Ticks;
        } else if (cd1Ticks == 0) {
            maxObservedCd1 = skill1.cdTicks;
        }
        if (cd2Ticks > maxObservedCd2) {
            maxObservedCd2 = cd2Ticks;
        } else if (cd2Ticks == 0) {
            maxObservedCd2 = skill2.cdTicks;
        }
        if (cd3Ticks > maxObservedCd3) {
            maxObservedCd3 = cd3Ticks;
        } else if (cd3Ticks == 0) {
            maxObservedCd3 = skill3.cdTicks;
        }

        // Card RPG superior esquerdo: 20% menor (0.8x) e encostado no canto (2, 2)
        // Isolado via push/pop para manter os badges Quick-Cast no tamanho e posição originais
        MatrixStack matrices = context.getMatrices();
        matrices.push();
        try {
            matrices.translate(HUD_OFFSET_X, HUD_OFFSET_Y, 0.0f);
            matrices.scale(HUD_SCALE, HUD_SCALE, 1.0f);
            if (currentMode == HudMode.COMPLETO) {
                renderFullCard(context, tr, 0, 0, classSlug, level, realmName, hp, maxHp, mana, maxMana, xp, nextXp, unspentSp);
            } else {
                renderCompactCard(context, tr, 0, 0, classSlug, level, hp, maxHp, mana, maxMana, xp, nextXp, unspentSp);
            }
        } finally {
            matrices.pop();
        }

        renderQuickCastBadges(context, tr, screenW, screenH, skill1, skill2, skill3, cd1Ticks, cd2Ticks, cd3Ticks);
    }

    private void renderFullCard(
            DrawContext context,
            TextRenderer tr,
            int x,
            int y,
            String classSlug,
            int level,
            String realmName,
            float hp,
            float maxHp,
            int mana,
            int maxMana,
            int xp,
            int nextXp,
            int unspentSp
    ) {
        int cardW = 196;
        int cardH = 88;
        int classColor = getClassAccentColor(classSlug);
        int realmColor = getRealmAccentColor(realmName);

        // Sombra suave + fundo obsidian-indigo
        context.fill(x + 2, y + 2, x + cardW + 2, y + cardH + 2, 0x66000000);
        drawFramedPanel(context, x, y, cardW, cardH, COLOR_BG_PANEL, COLOR_BORDER_GOLD, COLOR_BORDER_GOLD_SOFT);

        // Barra vertical de destaque da classe
        context.fill(x + 3, y + 3, x + 5, y + cardH - 3, classColor);

        // Cabeçalho: Nome da Classe + Badge de Nível
        String classLabel = formatClassName(classSlug);
        context.drawTextWithShadow(tr, classLabel, x + 10, y + 7, classColor);

        String lvText = "Nv. " + level;
        int lvW = tr.getWidth(lvText) + 10;
        int lvX = x + cardW - lvW - 6;
        context.fill(lvX, y + 5, lvX + lvW, y + 17, 0xFF241D0D);
        drawBorder(context, lvX, y + 5, lvW, 12, COLOR_BORDER_GOLD);
        context.drawTextWithShadow(tr, lvText, lvX + 5, y + 7, COLOR_TEXT_GOLD);

        // Badge do Reino atual + badge compacto "✦ X SP" quando há pontos de talento livres
        String realmDisplay = formatRealmName(realmName);
        context.fill(x + 10, y + 19, x + 14, y + 23, realmColor);
        context.drawTextWithShadow(tr, realmDisplay, x + 17, y + 17, COLOR_TEXT_MUTED);

        if (unspentSp > 0) {
            String spBadge = "✦ " + unspentSp + " SP";
            int spW = tr.getWidth(spBadge) + 8;
            int spX = x + cardW - spW - 6;
            int spY = y + 17;
            context.fill(spX, spY, spX + spW, spY + 10, 0xFF0E293B);
            drawBorder(context, spX, spY, spW, 10, 0xFF22D3EE);
            context.drawTextWithShadow(tr, spBadge, spX + 4, spY + 1, 0xFF67E8F9);
        }

        // Separador sutil
        context.fill(x + 9, y + 28, x + cardW - 7, y + 29, 0x55D4A843);

        // Barras: HP / Mana / XP
        int barX = x + 36;
        int barW = cardW - 44;
        int barH = 11;

        float hpRatio = clamp01(hp / maxHp);
        context.drawTextWithShadow(tr, "HP", x + 10, y + 35, 0xFFFCA5A5);
        drawStatBar(context, tr, barX, y + 33, barW, barH, hpRatio, COLOR_HP_BG, COLOR_HP_FILL, COLOR_HP_HIGHLIGHT,
                String.format(Locale.ROOT, "%.0f/%.0f", Math.ceil(hp), maxHp));

        float manaRatio = clamp01((float) mana / maxMana);
        context.drawTextWithShadow(tr, "MP", x + 10, y + 49, 0xFF93C5FD);
        drawStatBar(context, tr, barX, y + 47, barW, barH, manaRatio, COLOR_MANA_BG, COLOR_MANA_FILL, COLOR_MANA_HIGHLIGHT,
                mana + "/" + maxMana);

        float xpRatio = clamp01((float) xp / nextXp);
        context.drawTextWithShadow(tr, "XP", x + 10, y + 63, 0xFF6EE7B7);
        drawStatBar(context, tr, barX, y + 61, barW, barH, xpRatio, COLOR_XP_BG, COLOR_XP_FILL, COLOR_XP_HIGHLIGHT,
                xp + "/" + nextXp);

        // Rodapé compacto com atalhos
        String menuKey = ModKeybindings.getBoundKeyLabel(ModKeybindings.RPG_MENU, "K");
        String treeKey = ModKeybindings.getBoundKeyLabel(ModKeybindings.SKILL_TREE, "J");
        String hudKey = ModKeybindings.getBoundKeyLabel(ModKeybindings.HUD_MODE, "H");
        String hint = "[" + menuKey + "] Menu · [" + treeKey + "] Árvore · [" + hudKey + "] HUD";
        context.drawTextWithShadow(tr, tr.trimToWidth(hint, cardW - 16), x + 10, y + 76, 0xFF8B90AD);
    }

    private void renderCompactCard(
            DrawContext context,
            TextRenderer tr,
            int x,
            int y,
            String classSlug,
            int level,
            float hp,
            float maxHp,
            int mana,
            int maxMana,
            int xp,
            int nextXp,
            int unspentSp
    ) {
        int cardW = 166;
        int cardH = 36;
        int classColor = getClassAccentColor(classSlug);

        context.fill(x + 2, y + 2, x + cardW + 2, y + cardH + 2, 0x55000000);
        drawFramedPanel(context, x, y, cardW, cardH, COLOR_BG_PANEL, COLOR_BORDER_GOLD, COLOR_BORDER_GOLD_SOFT);
        context.fill(x + 3, y + 3, x + 5, y + cardH - 3, classColor);

        String spTag = unspentSp > 0 ? (" §b✦" + unspentSp + "SP") : "";
        String header = formatClassName(classSlug) + " §6Nv." + level + spTag;
        context.drawTextWithShadow(tr, header, x + 10, y + 6, classColor);

        String hpShort = String.format(Locale.ROOT, "%.0f HP", Math.ceil(hp));
        int hpW = tr.getWidth(hpShort);
        context.drawTextWithShadow(tr, hpShort, x + cardW - hpW - 7, y + 6, 0xFFFCA5A5);

        // 3 mini barras horizontais
        int bx = x + 10;
        int bw = cardW - 18;
        drawMiniBar(context, bx, y + 18, bw, 3, clamp01(hp / maxHp), COLOR_HP_BG, COLOR_HP_FILL);
        drawMiniBar(context, bx, y + 23, bw, 3, clamp01((float) mana / maxMana), COLOR_MANA_BG, COLOR_MANA_FILL);
        drawMiniBar(context, bx, y + 28, bw, 2, clamp01((float) xp / nextXp), COLOR_XP_BG, COLOR_XP_FILL);
    }

    private void renderQuickCastBadges(
            DrawContext context,
            TextRenderer tr,
            int screenW,
            int screenH,
            RpgSkill skill1,
            RpgSkill skill2,
            RpgSkill skill3,
            int cd1Ticks,
            int cd2Ticks,
            int cd3Ticks
    ) {
        int rightMargin = 10;
        int bottomMargin = 10;
        int totalW = BADGE_W * 3 + BADGE_GAP * 2;
        int startX = screenW - rightMargin - totalW;
        int startY = screenH - bottomMargin - BADGE_H;

        String k1 = ModKeybindings.getBoundKeyLabel(ModKeybindings.SKILL_1, "R");
        String k2 = ModKeybindings.getBoundKeyLabel(ModKeybindings.SKILL_2, "G");
        String k3 = ModKeybindings.getBoundKeyLabel(ModKeybindings.SKILL_3, "V");

        renderSingleQuickCastBadge(
                context, tr,
                startX, startY,
                "⚡1", k1, skill1,
                cd1Ticks, Math.max(skill1.cdTicks, maxObservedCd1),
                COLOR_Q1_ACCENT, COLOR_Q1_BORDER_READY, COLOR_Q1_GLOW
        );

        renderSingleQuickCastBadge(
                context, tr,
                startX + (BADGE_W + BADGE_GAP), startY,
                "⚡2", k2, skill2,
                cd2Ticks, Math.max(skill2.cdTicks, maxObservedCd2),
                COLOR_Q2_ACCENT, COLOR_Q2_BORDER_READY, COLOR_Q2_GLOW
        );

        renderSingleQuickCastBadge(
                context, tr,
                startX + (BADGE_W + BADGE_GAP) * 2, startY,
                "⚡3", k3, skill3,
                cd3Ticks, Math.max(skill3.cdTicks, maxObservedCd3),
                COLOR_Q3_ACCENT, COLOR_Q3_BORDER_READY, COLOR_Q3_GLOW
        );
    }

    private void renderSingleQuickCastBadge(
            DrawContext context,
            TextRenderer tr,
            int x,
            int y,
            String iconLabel,
            String keyLabel,
            RpgSkill skill,
            int cdTicks,
            int maxCdTicks,
            int accentColor,
            int readyBorderColor,
            int readyGlowColor
    ) {
        boolean ready = cdTicks <= 0;
        boolean ult = skill != null && skill.isUltimate;

        // Etiqueta compacta da magia equipada logo acima do badge
        int pillH = 11;
        int pillY = y - pillH - 2;
        context.fill(x, pillY, x + BADGE_W, pillY + pillH, ult ? 0xDD1E0C18 : 0xCC0B0B1B);
        int pillAccent = ult ? 0xFFFACC15 : skill.accentColor;
        drawBorder(context, x, pillY, BADGE_W, pillH, ready ? pillAccent : 0xFF3E405B);
        context.fill(x + 1, pillY + 1, x + 3, pillY + pillH - 1, accentColor);
        String rawName = (ult ? "★" : "") + skill.shortName;
        String shortLabel = tr.trimToWidth(rawName, BADGE_W - 6);
        int shortW = tr.getWidth(shortLabel);
        context.drawTextWithShadow(
                tr,
                shortLabel,
                x + 2 + (BADGE_W - 2 - shortW) / 2,
                pillY + 2,
                ready ? (ult ? COLOR_TEXT_GOLD : COLOR_TEXT_PRIMARY) : COLOR_TEXT_MUTED
        );

        // Halo externo brilhante quando a magia está pronta
        if (ready) {
            context.fill(x - 2, y - 2, x + BADGE_W + 2, y + BADGE_H + 2, readyGlowColor);
        } else {
            context.fill(x + 2, y + 2, x + BADGE_W + 2, y + BADGE_H + 2, 0x66000000);
        }

        int border = ready ? readyBorderColor : 0xFF4B4D6B;
        int bg = ready ? (ult ? 0xDD1E0F1F : 0xDD121024) : 0xCC0A0A14;
        context.fill(x, y, x + BADGE_W, y + BADGE_H, bg);
        drawBorder(context, x, y, BADGE_W, BADGE_H, border);

        // Linha interna superior de brilho
        if (ready) {
            context.fill(x + 2, y + 2, x + BADGE_W - 2, y + 4, accentColor);
            context.fill(x + 2, y + 2, x + 4, y + 4, COLOR_CORNER_RIVET);
            context.fill(x + BADGE_W - 4, y + 2, x + BADGE_W - 2, y + 4, COLOR_CORNER_RIVET);
        }

        // Ícone central (⚡1 / ⚡2 / ⚡3)
        int iconW = tr.getWidth(iconLabel);
        int iconColor = ready ? readyBorderColor : 0xFF7E829E;
        context.drawTextWithShadow(tr, iconLabel, x + (BADGE_W - iconW) / 2, y + 9, iconColor);

        // Overlay de recarga (sobe da base) + segundos restantes
        if (!ready) {
            float ratio = clamp01((float) cdTicks / Math.max(1, maxCdTicks));
            int overlayH = Math.max(2, Math.round((BADGE_H - 2) * ratio));
            context.fill(x + 1, y + BADGE_H - 1 - overlayH, x + BADGE_W - 1, y + BADGE_H - 1, 0x99050510);

            String sec = String.format(Locale.ROOT, "%.1fs", cdTicks / 20.0);
            int secW = tr.getWidth(sec);
            context.drawTextWithShadow(tr, sec, x + (BADGE_W - secW) / 2, y + 19, 0xFFFFFFFF);
        }

        // Etiqueta da tecla ([R] / [G] / [V]) na base do card
        String keyCap = "[" + keyLabel + "]";
        int keyW = tr.getWidth(keyCap);
        int capBg = ready ? (ult ? 0xE62E1420 : 0xE6201A36) : 0xCC141422;
        int capX = x + 4;
        int capW = BADGE_W - 8;
        int capY = y + BADGE_H - 12;
        context.fill(capX, capY, capX + capW, capY + 10, capBg);
        context.drawTextWithShadow(tr, keyCap, x + (BADGE_W - keyW) / 2, capY + 1, ready ? COLOR_TEXT_PRIMARY : 0xFF9CA3AF);
    }

    public static void drawFramedPanel(
            DrawContext context,
            int x,
            int y,
            int w,
            int h,
            int fillColor,
            int outerBorder,
            int innerBorder
    ) {
        context.fill(x, y, x + w, y + h, fillColor);
        drawBorder(context, x, y, w, h, outerBorder);
        drawBorder(context, x + 2, y + 2, w - 4, h - 4, innerBorder);

        // Cantos dourados RPG
        context.fill(x, y, x + 3, y + 3, COLOR_CORNER_RIVET);
        context.fill(x + w - 3, y, x + w, y + 3, COLOR_CORNER_RIVET);
        context.fill(x, y + h - 3, x + 3, y + h, COLOR_CORNER_RIVET);
        context.fill(x + w - 3, y + h - 3, x + w, y + h, COLOR_CORNER_RIVET);
    }

    public static void drawBorder(DrawContext context, int x, int y, int w, int h, int color) {
        context.fill(x, y, x + w, y + 1, color);
        context.fill(x, y + h - 1, x + w, y + h, color);
        context.fill(x, y, x + 1, y + h, color);
        context.fill(x + w - 1, y, x + w, y + h, color);
    }

    private void drawStatBar(
            DrawContext context,
            TextRenderer tr,
            int x,
            int y,
            int w,
            int h,
            float ratio,
            int bgColor,
            int fillColor,
            int highlightColor,
            String valueText
    ) {
        context.fill(x, y, x + w, y + h, bgColor);
        drawBorder(context, x, y, w, h, 0xFF2E2F4C);

        int innerW = Math.round((w - 2) * ratio);
        if (innerW > 0) {
            context.fill(x + 1, y + 1, x + 1 + innerW, y + h - 1, fillColor);
            context.fill(x + 1, y + 1, x + 1 + innerW, y + 3, highlightColor);
        }

        int txtW = tr.getWidth(valueText);
        int txtX = x + (w - txtW) / 2;
        context.drawTextWithShadow(tr, valueText, txtX, y + 2, 0xFFFFFFFF);
    }

    private void drawMiniBar(DrawContext context, int x, int y, int w, int h, float ratio, int bgColor, int fillColor) {
        context.fill(x, y, x + w, y + h, bgColor);
        int fillW = Math.round(w * ratio);
        if (fillW > 0) {
            context.fill(x, y, x + fillW, y + h, fillColor);
        }
    }

    private static float clamp01(float value) {
        if (Float.isNaN(value)) {
            return 0f;
        }
        return Math.max(0f, Math.min(1f, value));
    }

    private static String safeString(String value, String fallback) {
        return (value == null || value.isBlank()) ? fallback : value;
    }

    public static String formatClassName(String slug) {
        if (slug == null || slug.isBlank()) {
            return "Sem classe";
        }
        return switch (slug.toLowerCase(Locale.ROOT)) {
            case "guerreiro" -> "Guerreiro";
            case "bruxo" -> "Bruxo";
            case "mago" -> "Mago";
            case "paladino" -> "Paladino";
            case "vampiro" -> "Vampiro";
            case "bardo" -> "Bardo";
            case "arqueiro" -> "Arqueiro";
            case "assassino" -> "Assassino";
            default -> slug.substring(0, 1).toUpperCase(Locale.ROOT) + slug.substring(1);
        };
    }

    public static int getClassAccentColor(String slug) {
        if (slug == null) {
            return COLOR_TEXT_GOLD;
        }
        return switch (slug.toLowerCase(Locale.ROOT)) {
            case "guerreiro" -> 0xFFF59E0B;
            case "bruxo" -> 0xFFA855F7;
            case "mago" -> 0xFF38BDF8;
            case "paladino" -> 0xFFFDE047;
            case "vampiro" -> 0xFFFB7185;
            case "bardo" -> 0xFF34D399;
            case "arqueiro" -> 0xFFA3E635;
            case "assassino" -> 0xFFC084FC;
            default -> COLOR_TEXT_GOLD;
        };
    }

    public static String formatRealmName(String realmName) {
        if (realmName == null || realmName.isBlank()) {
            return "Overworld";
        }
        return switch (realmName.toLowerCase(Locale.ROOT)) {
            case "overworld", "reino de aetheria" -> "Overworld";
            case "nether", "umbra pyra", "submundo de ignis" -> "Umbra Pyra";
            case "aether", "éter celeste", "eter celeste" -> "Éter Celeste";
            case "void", "void_realm", "abismo estelar" -> "Abismo Estelar";
            default -> realmName;
        };
    }

    public static int getRealmAccentColor(String realmName) {
        if (realmName == null) {
            return 0xFF4ADE80;
        }
        String r = realmName.toLowerCase(Locale.ROOT);
        if (r.contains("nether") || r.contains("umbra") || r.contains("ignis")) {
            return 0xFFFB923C;
        }
        if (r.contains("aether") || r.contains("éter") || r.contains("eter") || r.contains("celeste")) {
            return 0xFF7DD3FC;
        }
        if (r.contains("void") || r.contains("abismo") || r.contains("estelar")) {
            return 0xFFC084FC;
        }
        return 0xFF4ADE80;
    }
}
