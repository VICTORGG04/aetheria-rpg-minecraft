package com.aetheria.client.screen;

import com.aetheria.client.AetheriaClient;
import com.aetheria.client.hud.AetheriaHudOverlay;
import com.aetheria.client.keybind.ModKeybindings;
import com.aetheria.network.ClientHudDataHolder;
import com.aetheria.rpg.RpgSkill;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.client.gui.tooltip.Tooltip;
import net.minecraft.client.gui.widget.ButtonWidget;
import net.minecraft.text.Text;
import org.lwjgl.glfw.GLFW;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/**
 * Menu RPG Aetheria v4.3 (tecla K) — Seleção das 8 classes, personalização livre das
 * 24 magias (incluindo 8 Ultimates Tier 3) nos atalhos ⚡1 [R], ⚡2 [G] e ⚡3 [V],
 * acesso direto à Árvore de Talentos [J] e viagem entre os 4 reinos.
 */
public class RpgMenuScreen extends Screen {

    private static final String[] CLASS_SLUGS = {
            "guerreiro", "bruxo", "mago", "paladino",
            "vampiro", "bardo", "arqueiro", "assassino"
    };

    private static final String[] CLASS_LABELS = {
            "Guerreiro", "Bruxo", "Mago", "Paladino",
            "Vampiro", "Bardo", "Arqueiro", "Assassino"
    };

    private static final String[] REALM_IDS = {
            "overworld", "nether", "aether", "void"
    };

    private static final String[] REALM_LABELS = {
            "Overworld", "Umbra Pyra", "Éter Celeste", "Abismo Estelar"
    };

    private int panelX;
    private int panelY;
    private int panelW;
    private int panelH;

    private int headerClassesY;
    private int headerSkillsY;
    private int headerRealmsY;

    /** 0 = painel principal, 1 = escolhendo ⚡1, 2 = escolhendo ⚡2, 3 = escolhendo ⚡3 (Ultimate) */
    private int editingSlot = 0;

    /** Aba do seletor de 24 magias: 1 = Básicas (8), 2 = Avançadas (8), 3 = ★ Ultimates (8) */
    private int pickerTab = 1;

    private final List<SkillCellMeta> pickerCells = new ArrayList<>();

    private record SkillCellMeta(RpgSkill skill, int x, int y, int w, int h, boolean equipped) {
    }

    public RpgMenuScreen() {
        super(Text.literal("Aetheria RPG"));
    }

    @Override
    protected void init() {
        this.clearChildren();
        this.pickerCells.clear();

        // Dimensionamento responsivo para escalas de GUI 2, 3 e 4 em 1280x720+
        this.panelW = Math.min(416, this.width - 14);
        this.panelH = Math.min(234, this.height - 12);
        this.panelX = (this.width - this.panelW) / 2;
        this.panelY = (this.height - this.panelH) / 2;

        if (this.editingSlot >= 1 && this.editingSlot <= 3) {
            initSkillPicker();
        } else {
            initMainPanel();
        }
    }

    private void initMainPanel() {
        boolean compact = this.panelH < 195;
        int padX = compact ? 10 : 14;
        int innerW = this.panelW - padX * 2;
        int startX = this.panelX + padX;
        int btnH = compact ? 16 : 20;
        int rowGap = compact ? 3 : 4;
        int gap = 5;

        String activeSlug = ClientHudDataHolder.classSlug == null
                ? "guerreiro"
                : ClientHudDataHolder.classSlug.toLowerCase(Locale.ROOT);

        // --- Seção 1: 8 Classes (grade 4×2) ---
        this.headerClassesY = this.panelY + (compact ? 29 : 34);
        int classesY = this.headerClassesY + (compact ? 10 : 12);
        int classCols = 4;
        int classBtnW = (innerW - gap * (classCols - 1)) / classCols;

        for (int i = 0; i < CLASS_SLUGS.length; i++) {
            final String slug = CLASS_SLUGS[i];
            boolean selected = slug.equals(activeSlug);
            String label = selected ? "▸ " + CLASS_LABELS[i] : CLASS_LABELS[i];
            int col = i % classCols;
            int row = i / classCols;
            int bx = startX + col * (classBtnW + gap);
            int by = classesY + row * (btnH + rowGap);

            this.addDrawableChild(ButtonWidget.builder(
                    Text.literal(selected ? "§e" + label : label),
                    btn -> {
                        AetheriaClient.sendSelectClass(slug);
                        ClientHudDataHolder.classSlug = slug;
                        ClientHudDataHolder.skill1Id = slug + "_1";
                        ClientHudDataHolder.skill2Id = slug + "_2";
                        ClientHudDataHolder.skill3Id = slug + "_3";
                        this.init();
                    }
            ).dimensions(bx, by, classBtnW, btnH).build());
        }

        // --- Seção 2: 3 Atalhos de Magias Rápidas (⚡1 [R] · ⚡2 [G] · ⚡3 [V] Ultimate) ---
        this.headerSkillsY = classesY + (btnH + rowGap) * 2 + (compact ? 5 : 8);
        int skillsY = this.headerSkillsY + (compact ? 10 : 12);
        int slotGap = 4;
        int thirdW = (innerW - slotGap * 2) / 3;
        int castW = compact ? 20 : 24;
        int pickW = Math.max(46, thirdW - castW - 2);

        String k1 = ModKeybindings.getBoundKeyLabel(ModKeybindings.SKILL_1, "R");
        String k2 = ModKeybindings.getBoundKeyLabel(ModKeybindings.SKILL_2, "G");
        String k3 = ModKeybindings.getBoundKeyLabel(ModKeybindings.SKILL_3, "V");
        RpgSkill sk1 = RpgSkill.resolveOrDefault(ClientHudDataHolder.skill1Id, activeSlug, 1);
        RpgSkill sk2 = RpgSkill.resolveOrDefault(ClientHudDataHolder.skill2Id, activeSlug, 2);
        RpgSkill sk3 = RpgSkill.resolveOrDefault(ClientHudDataHolder.skill3Id, activeSlug, 3);

        addQuickCastRowItem(startX, skillsY, pickW, castW, btnH, 1, "§6⚡1:", "§e", k1, sk1, ClientHudDataHolder.cd1Ticks);
        addQuickCastRowItem(startX + thirdW + slotGap, skillsY, pickW, castW, btnH, 2, "§d⚡2:", "§d", k2, sk2, ClientHudDataHolder.cd2Ticks);
        addQuickCastRowItem(startX + (thirdW + slotGap) * 2, skillsY, pickW, castW, btnH, 3, "§c★3:", "§6", k3, sk3, ClientHudDataHolder.cd3Ticks);

        // --- Seção 3: 4 Reinos (linha de 4 botões) ---
        this.headerRealmsY = skillsY + btnH + (compact ? 6 : 10);
        int realmsY = this.headerRealmsY + (compact ? 10 : 12);
        int realmBtnW = (innerW - gap * 3) / 4;

        for (int i = 0; i < REALM_IDS.length; i++) {
            final String realmId = REALM_IDS[i];
            int bx = startX + i * (realmBtnW + gap);
            this.addDrawableChild(ButtonWidget.builder(
                    Text.literal(REALM_LABELS[i]),
                    btn -> {
                        AetheriaClient.sendTravelRealm(realmId);
                        this.close();
                    }
            ).dimensions(bx, realmsY, realmBtnW, btnH).build());
        }

        // --- Rodapé: Alternar HUD · 🌳 Árvore (SP: X) · Fechar [ESC] ---
        int footerH = compact ? 16 : 18;
        int footerY = this.panelY + this.panelH - footerH - (compact ? 6 : 8);
        int toggleW = compact ? 86 : 108;
        int closeW = compact ? 70 : 86;
        int treeW = Math.max(96, innerW - toggleW - closeW - 10);
        int unspentSp = Math.max(0, ClientHudDataHolder.unspentSkillPoints);

        this.addDrawableChild(ButtonWidget.builder(
                Text.literal("HUD: " + AetheriaHudOverlay.getModeDisplayName(AetheriaHudOverlay.getMode())),
                btn -> {
                    AetheriaHudOverlay.HudMode next = AetheriaHudOverlay.cycleMode();
                    btn.setMessage(Text.literal("HUD: " + AetheriaHudOverlay.getModeDisplayName(next)));
                }
        ).dimensions(startX, footerY, toggleW, footerH).build());

        String treeLabel = unspentSp > 0
                ? ("§b🌳 Árvore (§eSP: " + unspentSp + "§b)")
                : ("🌳 Árvore (SP: " + unspentSp + ")");
        String treeKey = ModKeybindings.getBoundKeyLabel(ModKeybindings.SKILL_TREE, "J");
        this.addDrawableChild(ButtonWidget.builder(
                Text.literal(treeLabel),
                btn -> {
                    if (this.client != null) {
                        this.client.setScreen(new SkillTreeScreen());
                    }
                }
        ).dimensions(startX + toggleW + 5, footerY, treeW, footerH)
                .tooltip(Tooltip.of(Text.literal("§6Árvore de Talentos [" + treeKey + "]\n§724 nós em 4 ramos · Pontos disponíveis: §b" + unspentSp)))
                .build());

        this.addDrawableChild(ButtonWidget.builder(
                Text.literal("Fechar [ESC]"),
                btn -> this.close()
        ).dimensions(this.panelX + this.panelW - padX - closeW, footerY, closeW, footerH).build());
    }

    private void addQuickCastRowItem(
            int x,
            int y,
            int pickW,
            int castW,
            int btnH,
            int slot,
            String slotPrefix,
            String castColor,
            String keyLabel,
            RpgSkill skill,
            int cdTicks
    ) {
        String trimmed = this.textRenderer.trimToWidth(skill.shortName, Math.max(24, pickW - 26));
        String ultLine = skill.isUltimate ? "\n§6★ Ultimate (Tier 3)" : "";
        String tip = String.format(
                Locale.ROOT,
                "%s [%s] — %s%s\n§7Classe: %s · %d MP · %.1fs\n§eClique para escolher entre as 24 magias",
                slotPrefix, keyLabel, skill.displayName, ultLine,
                AetheriaHudOverlay.formatClassName(skill.classSlug), skill.cost, skill.cdTicks / 20.0
        );

        this.addDrawableChild(ButtonWidget.builder(
                Text.literal(slotPrefix + " §f" + trimmed),
                btn -> {
                    this.editingSlot = slot;
                    this.pickerTab = slot;
                    this.init();
                }
        ).dimensions(x, y, pickW, btnH)
                .tooltip(Tooltip.of(Text.literal(tip))).build());

        this.addDrawableChild(ButtonWidget.builder(
                Text.literal(cdTicks > 0 ? "§7" + keyLabel : castColor + keyLabel),
                btn -> {
                    AetheriaClient.sendCastSkill(slot);
                    this.close();
                }
        ).dimensions(x + pickW + 2, y, castW, btnH)
                .tooltip(Tooltip.of(Text.literal(castColor + "Lançar ⚡" + slot + " (" + skill.displayName + ") agora"))).build());
    }

    private void initSkillPicker() {
        boolean compact = this.panelH < 195;
        int padX = compact ? 8 : 12;
        int innerW = this.panelW - padX * 2;
        int startX = this.panelX + padX;

        // Barra de 3 abas cobrindo todas as 24 magias (8 Básicas · 8 Avançadas · 8 ★ Ultimates)
        int tabY = this.panelY + (compact ? 30 : 34);
        int tabH = compact ? 16 : 18;
        int tabGap = 4;
        int tabW = (innerW - tabGap * 2) / 3;

        addPickerTabButton(startX, tabY, tabW, tabH, 1, "⚡ Básicas (8)");
        addPickerTabButton(startX + tabW + tabGap, tabY, tabW, tabH, 2, "⚡ Avançadas (8)");
        addPickerTabButton(startX + (tabW + tabGap) * 2, tabY, tabW, tabH, 3, "★ Ultimates (8)");

        int gridTop = tabY + tabH + (compact ? 4 : 6);
        int footerH = compact ? 16 : 18;
        int footerY = this.panelY + this.panelH - footerH - (compact ? 6 : 8);

        // Grade 4×2 espaçosa para as 8 magias da aba selecionada (cabe perfeitamente em GUI scale 2, 3 e 4!)
        List<RpgSkill> tabSkills = new ArrayList<>();
        for (RpgSkill skill : RpgSkill.values()) {
            boolean matchesTab = (this.pickerTab == 3)
                    ? (skill.isUltimate || skill.slotIndex == 3)
                    : (!skill.isUltimate && skill.slotIndex == this.pickerTab);
            if (matchesTab) {
                tabSkills.add(skill);
            }
        }

        int cols = 4;
        int rows = 2;
        int gapX = 4;
        int gapY = compact ? 4 : 6;
        int cellW = (innerW - gapX * (cols - 1)) / cols;
        int availH = Math.max(48, footerY - gridTop - 6);
        int cellH = Math.max(22, Math.min(54, (availH - gapY * (rows - 1)) / rows));

        String activeSlug = ClientHudDataHolder.classSlug == null ? "guerreiro" : ClientHudDataHolder.classSlug;
        RpgSkill currentlyEquipped = resolveEquippedForSlot(this.editingSlot, activeSlug);

        for (int i = 0; i < tabSkills.size(); i++) {
            final RpgSkill skill = tabSkills.get(i);
            int col = i % cols;
            int row = i / cols;
            int bx = startX + col * (cellW + gapX);
            int by = gridTop + row * (cellH + gapY);
            boolean equipped = (skill == currentlyEquipped);

            this.pickerCells.add(new SkillCellMeta(skill, bx, by, cellW, cellH, equipped));

            String ultMark = skill.isUltimate ? "§6★ " : "";
            String eqMark = equipped ? "§a✔ " : "";
            String label = eqMark + ultMark + skill.colorCode + skill.shortName + " §7" + skill.cost + "m";
            String ultHint = skill.isUltimate ? "\n§6★ ULT — Requer talento Ultimate ou Criativo" : "";
            String tooltipText = String.format(
                    Locale.ROOT,
                    "%s%s%s\n§7Classe: %s\n§bCusto: %d MP §7· §eRecarga: %.1fs%s",
                    skill.colorCode,
                    skill.displayName,
                    ultHint,
                    AetheriaHudOverlay.formatClassName(skill.classSlug),
                    skill.cost,
                    skill.cdTicks / 20.0,
                    equipped ? "\n§a✔ Equipado neste atalho" : "\n§7Clique para equipar em ⚡" + this.editingSlot
            );

            final int targetSlot = this.editingSlot;
            this.addDrawableChild(ButtonWidget.builder(
                    Text.literal(label),
                    btn -> {
                        AetheriaClient.sendEquipSkill(targetSlot, skill.id);
                        if (targetSlot == 1) {
                            ClientHudDataHolder.skill1Id = skill.id;
                        } else if (targetSlot == 2) {
                            ClientHudDataHolder.skill2Id = skill.id;
                        } else {
                            ClientHudDataHolder.skill3Id = skill.id;
                        }
                        this.editingSlot = 0;
                        this.init();
                    }
            ).dimensions(bx, by, cellW, cellH)
                    .tooltip(Tooltip.of(Text.literal(tooltipText))).build());
        }

        // Rodapé do Seletor: ← Voltar · ⚡1 · ⚡2 · ⚡3 · Fechar
        int backW = compact ? 64 : 76;
        int closeW = compact ? 64 : 78;
        int slotBtnW = compact ? 38 : 48;
        int slotGroupW = slotBtnW * 3 + 6;
        int slotGroupX = this.panelX + (this.panelW - slotGroupW) / 2;

        this.addDrawableChild(ButtonWidget.builder(
                Text.literal("← Voltar"),
                btn -> {
                    this.editingSlot = 0;
                    this.init();
                }
        ).dimensions(startX, footerY, backW, footerH).build());

        for (int s = 1; s <= 3; s++) {
            final int slotIdx = s;
            boolean active = (this.editingSlot == slotIdx);
            String color = (slotIdx == 1) ? "§6" : (slotIdx == 2 ? "§d" : "§c");
            String tag = active ? (color + "[⚡" + slotIdx + "]") : ("§7⚡" + slotIdx);
            this.addDrawableChild(ButtonWidget.builder(
                    Text.literal(tag),
                    btn -> {
                        this.editingSlot = slotIdx;
                        this.pickerTab = slotIdx;
                        this.init();
                    }
            ).dimensions(slotGroupX + (slotIdx - 1) * (slotBtnW + 3), footerY, slotBtnW, footerH).build());
        }

        this.addDrawableChild(ButtonWidget.builder(
                Text.literal("Fechar [ESC]"),
                btn -> this.close()
        ).dimensions(this.panelX + this.panelW - padX - closeW, footerY, closeW, footerH).build());
    }

    private void addPickerTabButton(int x, int y, int w, int h, int tabIndex, String label) {
        boolean active = (this.pickerTab == tabIndex);
        String colored = active
                ? (tabIndex == 3 ? "§6▸ " + label : "§e▸ " + label)
                : ("§7" + label);
        this.addDrawableChild(ButtonWidget.builder(
                Text.literal(colored),
                btn -> {
                    this.pickerTab = tabIndex;
                    this.init();
                }
        ).dimensions(x, y, w, h).build());
    }

    private static RpgSkill resolveEquippedForSlot(int slot, String fallbackSlug) {
        if (slot == 1) {
            return RpgSkill.resolveOrDefault(ClientHudDataHolder.skill1Id, fallbackSlug, 1);
        }
        if (slot == 2) {
            return RpgSkill.resolveOrDefault(ClientHudDataHolder.skill2Id, fallbackSlug, 2);
        }
        return RpgSkill.resolveOrDefault(ClientHudDataHolder.skill3Id, fallbackSlug, 3);
    }

    @Override
    public void renderBackground(DrawContext context, int mouseX, int mouseY, float delta) {
        // Gradiente escuro sem invocar blur duas vezes (evita IllegalStateException no MC 1.21.4)
        context.fillGradient(0, 0, this.width, this.height, 0xB8070612, 0xD40C0A1E);

        // Sombra projetada e moldura obsidian-ouro do painel RPG
        context.fill(panelX + 4, panelY + 4, panelX + panelW + 4, panelY + panelH + 4, 0x80000000);
        AetheriaHudOverlay.drawFramedPanel(
                context,
                panelX, panelY, panelW, panelH,
                0xEC0C0B1C,
                AetheriaHudOverlay.COLOR_BORDER_GOLD,
                AetheriaHudOverlay.COLOR_BORDER_GOLD_SOFT
        );

        boolean compact = this.panelH < 195;
        int headerBottom = this.panelY + (compact ? 25 : 29);

        // Faixa de cabeçalho
        context.fill(panelX + 4, panelY + 4, panelX + panelW - 4, headerBottom, 0xFF16132E);
        context.fill(panelX + 10, headerBottom, panelX + panelW - 10, headerBottom + 1, AetheriaHudOverlay.COLOR_BORDER_GOLD);

        if (this.editingSlot == 0) {
            // Divisores discretos entre seções
            context.fill(panelX + 14, headerSkillsY - 3, panelX + panelW - 14, headerSkillsY - 2, 0x44D4A843);
            context.fill(panelX + 14, headerRealmsY - 3, panelX + panelW - 14, headerRealmsY - 2, 0x44D4A843);
        }
    }

    @Override
    public void render(DrawContext context, int mouseX, int mouseY, float delta) {
        super.render(context, mouseX, mouseY, delta);

        boolean compact = this.panelH < 195;
        int centerX = this.panelX + this.panelW / 2;
        int leftX = this.panelX + (compact ? 10 : 14);

        if (this.editingSlot >= 1 && this.editingSlot <= 3) {
            String keyLabel = switch (this.editingSlot) {
                case 1 -> ModKeybindings.getBoundKeyLabel(ModKeybindings.SKILL_1, "R");
                case 2 -> ModKeybindings.getBoundKeyLabel(ModKeybindings.SKILL_2, "G");
                default -> ModKeybindings.getBoundKeyLabel(ModKeybindings.SKILL_3, "V");
            };
            String slotTag = switch (this.editingSlot) {
                case 1 -> "§6⚡1 [" + keyLabel + "]";
                case 2 -> "§d⚡2 [" + keyLabel + "]";
                default -> "§c★ ⚡3 ULT [" + keyLabel + "]";
            };

            context.drawCenteredTextWithShadow(
                    this.textRenderer,
                    Text.literal("§6✦ ESCOLHER MAGIA (24) — " + slotTag + " §6✦"),
                    centerX,
                    this.panelY + (compact ? 6 : 8),
                    AetheriaHudOverlay.COLOR_TEXT_GOLD
            );

            if (!compact) {
                RpgSkill equipped = resolveEquippedForSlot(this.editingSlot, ClientHudDataHolder.classSlug);
                String sub = String.format(
                        Locale.ROOT,
                        "Biblioteca Livre (24 magias) · Atual: %s (%d MP · %.1fs)",
                        equipped.displayName, equipped.cost, equipped.cdTicks / 20.0
                );
                context.drawCenteredTextWithShadow(
                        this.textRenderer,
                        Text.literal(sub),
                        centerX,
                        this.panelY + 19,
                        AetheriaHudOverlay.COLOR_TEXT_MUTED
                );
            }

            // Realce por cor da classe + borda dourada/ametista/rubi na magia equipada + tag ★ ULT
            int highlightColor = switch (this.editingSlot) {
                case 1 -> 0xFFFDE047;
                case 2 -> 0xFFD8B4FE;
                default -> 0xFFF43F5E;
            };
            for (SkillCellMeta cell : this.pickerCells) {
                context.fill(cell.x + 1, cell.y + 1, cell.x + 3, cell.y + cell.h - 1, cell.skill.accentColor);
                if (cell.skill.isUltimate) {
                    AetheriaHudOverlay.drawBorder(context, cell.x, cell.y, cell.w, cell.h, 0xAAFACD15);
                    if (cell.h >= 34) {
                        context.drawTextWithShadow(this.textRenderer, "§6★ ULT", cell.x + 6, cell.y + 3, 0xFFFACC15);
                    }
                }
                if (cell.equipped) {
                    AetheriaHudOverlay.drawBorder(context, cell.x - 1, cell.y - 1, cell.w + 2, cell.h + 2, highlightColor);
                }
            }
            return;
        }

        // Título principal centralizado
        context.drawCenteredTextWithShadow(
                this.textRenderer,
                Text.literal("§6✦ AETHERIA RPG v4.3 ✦"),
                centerX,
                this.panelY + (compact ? 6 : 8),
                AetheriaHudOverlay.COLOR_TEXT_GOLD
        );

        // Subtítulo com status vivo do jogador
        if (!compact) {
            String cls = AetheriaHudOverlay.formatClassName(ClientHudDataHolder.classSlug);
            int lv = Math.max(1, ClientHudDataHolder.level);
            int mp = Math.max(0, ClientHudDataHolder.mana);
            int maxMp = Math.max(1, ClientHudDataHolder.maxMana);
            int sp = Math.max(0, ClientHudDataHolder.unspentSkillPoints);
            String realm = AetheriaHudOverlay.formatRealmName(ClientHudDataHolder.realmName);
            String sub = cls + " · Nv. " + lv + " · MP " + mp + "/" + maxMp + " · SP " + sp + " · " + realm;
            context.drawCenteredTextWithShadow(
                    this.textRenderer,
                    Text.literal(sub),
                    centerX,
                    this.panelY + 19,
                    AetheriaHudOverlay.COLOR_TEXT_MUTED
            );
        }

        // Rótulos das seções
        context.drawTextWithShadow(this.textRenderer, "Classes RPG (8)", leftX, this.headerClassesY + 1, AetheriaHudOverlay.COLOR_TEXT_GOLD);
        context.drawTextWithShadow(this.textRenderer, "Magias Rápidas — ⚡1 / ⚡2 / ★⚡3 ULT (24 magias)", leftX, this.headerSkillsY + 1, AetheriaHudOverlay.COLOR_TEXT_GOLD);
        context.drawTextWithShadow(this.textRenderer, "Viagem entre Reinos", leftX, this.headerRealmsY + 1, AetheriaHudOverlay.COLOR_TEXT_GOLD);
    }

    @Override
    public boolean keyPressed(int keyCode, int scanCode, int modifiers) {
        if (ModKeybindings.RPG_MENU != null && ModKeybindings.RPG_MENU.matchesKey(keyCode, scanCode)) {
            this.close();
            return true;
        }
        if (ModKeybindings.SKILL_TREE != null && ModKeybindings.SKILL_TREE.matchesKey(keyCode, scanCode)) {
            if (this.client != null) {
                this.client.setScreen(new SkillTreeScreen());
            }
            return true;
        }
        if (keyCode == GLFW.GLFW_KEY_ESCAPE) {
            if (this.editingSlot != 0) {
                this.editingSlot = 0;
                this.init();
                return true;
            }
            this.close();
            return true;
        }
        return super.keyPressed(keyCode, scanCode, modifiers);
    }

    @Override
    public boolean shouldPause() {
        return false;
    }
}
