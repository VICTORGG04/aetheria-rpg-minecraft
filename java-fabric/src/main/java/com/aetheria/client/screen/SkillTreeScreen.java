package com.aetheria.client.screen;

import com.aetheria.client.AetheriaClient;
import com.aetheria.client.hud.AetheriaHudOverlay;
import com.aetheria.client.keybind.ModKeybindings;
import com.aetheria.network.ClientHudDataHolder;
import com.aetheria.rpg.SkillTree;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.client.gui.tooltip.Tooltip;
import net.minecraft.client.gui.widget.ButtonWidget;
import net.minecraft.client.sound.PositionedSoundInstance;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import org.lwjgl.glfw.GLFW;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;

/**
 * Tela visual da Árvore de Talentos RPG (tecla J ou botão no menu K).
 * 4 colunas (Fúria Bélica, Fluxo Astral, Bastião Imortal, Senda do Caçador) × 6 tiers = 24 nós.
 */
public class SkillTreeScreen extends Screen {

    private static final int COLOR_BORDER_LOCKED = 0xFF42455A;
    private static final int COLOR_BORDER_UNLOCKED = 0xFF64748B;
    private static final int COLOR_BORDER_AVAILABLE = 0xFF22D3EE;
    private static final int COLOR_BORDER_MAXED = 0xFFFACC15;

    private int panelX;
    private int panelY;
    private int panelW;
    private int panelH;

    private int treeTopY;
    private int colW;
    private int colGap;
    private int treeStartX;
    private int nodeH;
    private int tierGapY;

    private final List<NodeBox> nodeBoxes = new ArrayList<>();
    private final Map<SkillTree.Branch, List<SkillTree.Node>> nodesByBranch = new EnumMap<>(SkillTree.Branch.class);

    private record NodeBox(SkillTree.Node node, int x, int y, int w, int h) {
        boolean contains(double mx, double my) {
            return mx >= x && mx < x + w && my >= y && my < y + h;
        }
    }

    public SkillTreeScreen() {
        super(Text.literal("Árvore de Talentos — Aetheria RPG"));
        for (SkillTree.Branch branch : SkillTree.Branch.values()) {
            nodesByBranch.put(branch, new ArrayList<>());
        }
        for (SkillTree.Node node : SkillTree.Node.values()) {
            nodesByBranch.get(node.branch).add(node);
        }
        for (List<SkillTree.Node> list : nodesByBranch.values()) {
            list.sort((a, b) -> Integer.compare(a.tier, b.tier));
        }
    }

    @Override
    protected void init() {
        this.clearChildren();
        this.nodeBoxes.clear();

        // Dimensionamento responsivo para escalas de GUI 2, 3 e 4 (1280x720+)
        this.panelW = Math.min(448, this.width - 12);
        this.panelH = Math.min(250, this.height - 10);
        this.panelX = (this.width - this.panelW) / 2;
        this.panelY = (this.height - this.panelH) / 2;

        boolean compact = this.panelH < 195;
        int padX = compact ? 7 : 11;
        int headerH = compact ? 24 : 30;
        int branchHeaderH = compact ? 13 : 16;
        int footerH = compact ? 22 : 26;

        this.treeStartX = this.panelX + padX;
        int innerW = this.panelW - padX * 2;
        this.colGap = compact ? 5 : 8;
        this.colW = (innerW - this.colGap * 3) / 4;

        this.treeTopY = this.panelY + headerH + branchHeaderH + 4;
        int footerY = this.panelY + this.panelH - footerH + 3;
        int availH = Math.max(96, footerY - this.treeTopY - 4);
        this.tierGapY = compact ? 3 : 5;
        this.nodeH = Math.max(14, Math.min(24, (availH - this.tierGapY * 5) / 6));

        // Calcula caixas de clique dos 24 nós (4 colunas × 6 tiers)
        SkillTree.Branch[] branches = SkillTree.Branch.values();
        for (int bIdx = 0; bIdx < branches.length; bIdx++) {
            SkillTree.Branch branch = branches[bIdx];
            int cx = this.treeStartX + bIdx * (this.colW + this.colGap);
            List<SkillTree.Node> nodes = this.nodesByBranch.get(branch);
            for (int t = 0; t < nodes.size(); t++) {
                SkillTree.Node node = nodes.get(t);
                int ny = this.treeTopY + t * (this.nodeH + this.tierGapY);
                this.nodeBoxes.add(new NodeBox(node, cx, ny, this.colW, this.nodeH));
            }
        }

        // Botões de rodapé: ← Menu [K] · ↺ Resetar · Fechar [ESC]
        int btnH = compact ? 16 : 18;
        int menuW = compact ? 72 : 88;
        int resetW = compact ? 86 : 112;
        int closeW = compact ? 68 : 86;

        this.addDrawableChild(ButtonWidget.builder(
                Text.literal("← Menu [K]"),
                btn -> {
                    if (this.client != null) {
                        this.client.setScreen(new RpgMenuScreen());
                    }
                }
        ).dimensions(this.treeStartX, footerY, menuW, btnH).build());

        this.addDrawableChild(ButtonWidget.builder(
                Text.literal("§c↺ Resetar"),
                btn -> {
                    AetheriaClient.sendSkillTreeAction("respec", "");
                    playClickSound();
                }
        ).dimensions(this.panelX + (this.panelW - resetW) / 2, footerY, resetW, btnH)
                .tooltip(Tooltip.of(Text.literal("§c↺ Resetar Árvore de Talentos\n§7Devolve todos os pontos investidos (SP).")))
                .build());

        this.addDrawableChild(ButtonWidget.builder(
                Text.literal("Fechar [ESC]"),
                btn -> this.close()
        ).dimensions(this.panelX + this.panelW - padX - closeW, footerY, closeW, btnH).build());
    }

    @Override
    public void renderBackground(DrawContext context, int mouseX, int mouseY, float delta) {
        context.fillGradient(0, 0, this.width, this.height, 0xC0050510, 0xDC0B0A1D);

        context.fill(panelX + 4, panelY + 4, panelX + panelW + 4, panelY + panelH + 4, 0x80000000);
        AetheriaHudOverlay.drawFramedPanel(
                context,
                panelX, panelY, panelW, panelH,
                0xEE0B0A1A,
                AetheriaHudOverlay.COLOR_BORDER_GOLD,
                AetheriaHudOverlay.COLOR_BORDER_GOLD_SOFT
        );

        boolean compact = this.panelH < 195;
        int headerH = compact ? 24 : 30;
        context.fill(panelX + 4, panelY + 4, panelX + panelW - 4, panelY + headerH, 0xFF15122C);
        context.fill(panelX + 10, panelY + headerH, panelX + panelW - 10, panelY + headerH + 1, AetheriaHudOverlay.COLOR_BORDER_GOLD);
    }

    @Override
    public void render(DrawContext context, int mouseX, int mouseY, float delta) {
        super.render(context, mouseX, mouseY, delta);

        Map<String, Integer> ranks = SkillTree.decodeRanks(ClientHudDataHolder.encodedTreeRanks);
        int unspent = Math.max(0, ClientHudDataHolder.unspentSkillPoints);
        int spent = 0;
        for (int v : ranks.values()) {
            spent += Math.max(0, v);
        }

        boolean compact = this.panelH < 195;
        int headerH = compact ? 24 : 30;

        // Cabeçalho: Título + badge SP disponíveis
        String title = compact ? "§6✦ ÁRVORE DE TALENTOS" : "§6✦ ÁRVORE DE TALENTOS — AETHERIA RPG ✦";
        context.drawTextWithShadow(this.textRenderer, title, this.treeStartX, this.panelY + (compact ? 7 : 8), AetheriaHudOverlay.COLOR_TEXT_GOLD);

        if (!compact) {
            String sub = "Nv. " + Math.max(1, ClientHudDataHolder.level) + " · Investidos: " + spent + " pts";
            context.drawTextWithShadow(this.textRenderer, sub, this.treeStartX, this.panelY + 19, AetheriaHudOverlay.COLOR_TEXT_MUTED);
        }

        String spText = "✦ SP: " + unspent;
        int spW = this.textRenderer.getWidth(spText) + 12;
        int spX = this.panelX + this.panelW - (compact ? 7 : 11) - spW;
        int spY = this.panelY + (compact ? 5 : 7);
        int spBg = unspent > 0 ? 0xFF102A3A : 0xFF1A1B2E;
        int spBorder = unspent > 0 ? COLOR_BORDER_AVAILABLE : COLOR_BORDER_LOCKED;
        int spColor = unspent > 0 ? 0xFF67E8F9 : AetheriaHudOverlay.COLOR_TEXT_MUTED;
        context.fill(spX, spY, spX + spW, spY + 14, spBg);
        AetheriaHudOverlay.drawBorder(context, spX, spY, spW, 14, spBorder);
        context.drawTextWithShadow(this.textRenderer, spText, spX + 6, spY + 3, spColor);

        // Cabeçalhos das 4 colunas + linhas conectoras entre tiers
        SkillTree.Branch[] branches = SkillTree.Branch.values();
        int branchHeaderY = this.panelY + headerH + 3;
        int branchHeaderH = compact ? 12 : 15;

        for (int bIdx = 0; bIdx < branches.length; bIdx++) {
            SkillTree.Branch branch = branches[bIdx];
            int cx = this.treeStartX + bIdx * (this.colW + this.colGap);
            int bPts = SkillTree.branchPoints(ranks, branch);

            // Fundo do cabeçalho da coluna
            context.fill(cx, branchHeaderY, cx + this.colW, branchHeaderY + branchHeaderH, 0xCC141328);
            context.fill(cx, branchHeaderY, cx + this.colW, branchHeaderY + 2, branch.color);
            AetheriaHudOverlay.drawBorder(context, cx, branchHeaderY, this.colW, branchHeaderH, (branch.color & 0x00FFFFFF) | 0x88000000);

            String ptsTag = Integer.toString(bPts);
            int ptsW = this.textRenderer.getWidth(ptsTag);
            String bName = this.textRenderer.trimToWidth(branchIcon(branch) + " " + branch.displayName, Math.max(24, this.colW - ptsW - 10));
            int textY = branchHeaderY + (branchHeaderH - 7) / 2;
            context.drawTextWithShadow(this.textRenderer, bName, cx + 3, textY, branch.color);
            context.drawTextWithShadow(this.textRenderer, ptsTag, cx + this.colW - ptsW - 3, textY, AetheriaHudOverlay.COLOR_TEXT_GOLD);

            // Linhas conectoras verticais entre Tier 1 -> Tier 6
            List<SkillTree.Node> colNodes = this.nodesByBranch.get(branch);
            int lineX = cx + this.colW / 2;
            for (int t = 0; t < colNodes.size() - 1; t++) {
                SkillTree.Node upper = colNodes.get(t);
                SkillTree.Node lower = colNodes.get(t + 1);
                int y1 = this.treeTopY + t * (this.nodeH + this.tierGapY) + this.nodeH;
                int y2 = this.treeTopY + (t + 1) * (this.nodeH + this.tierGapY);

                int upperRank = ranks.getOrDefault(upper.id, 0);
                boolean lowerUnlocked = bPts >= lower.reqBranchPoints;
                int lineColor = (upperRank > 0 && lowerUnlocked)
                        ? branch.color
                        : (lowerUnlocked ? 0xFF475569 : 0xFF2A2C3E);
                context.fill(lineX - 1, y1, lineX + 1, y2, lineColor);
            }
        }

        // Renderiza os 24 nós interativos + detecta hover para tooltip detalhado
        NodeBox hovered = null;
        for (NodeBox box : this.nodeBoxes) {
            SkillTree.Node node = box.node;
            int rank = ranks.getOrDefault(node.id, 0);
            int bPts = SkillTree.branchPoints(ranks, node.branch);
            boolean unlocked = bPts >= node.reqBranchPoints;
            boolean maxed = rank >= node.maxRank;
            boolean canInvest = SkillTree.canInvest(ranks, unspent, node);
            boolean isHover = box.contains(mouseX, mouseY);
            if (isHover) {
                hovered = box;
            }

            boolean keystone = node.tier >= 6;
            int borderColor;
            int bgColor;
            int textColor;

            if (maxed) {
                borderColor = COLOR_BORDER_MAXED;
                bgColor = isHover ? 0xEE2B220B : 0xDD1F1808;
                textColor = 0xFFFEF08A;
            } else if (canInvest) {
                borderColor = COLOR_BORDER_AVAILABLE;
                bgColor = isHover ? 0xEE112B3B : 0xDD0E2030;
                textColor = AetheriaHudOverlay.COLOR_TEXT_PRIMARY;
            } else if (unlocked) {
                borderColor = rank > 0 ? node.branch.color : COLOR_BORDER_UNLOCKED;
                bgColor = isHover ? 0xEE1B1D34 : 0xDD131426;
                textColor = rank > 0 ? AetheriaHudOverlay.COLOR_TEXT_PRIMARY : 0xFFCBD5E1;
            } else {
                borderColor = COLOR_BORDER_LOCKED;
                bgColor = isHover ? 0xDD161622 : 0xCC0D0E18;
                textColor = 0xFF6B7280;
            }

            // Brilho externo sutil em disponíveis/maximizados/hover
            if (maxed || canInvest || isHover) {
                int glow = maxed ? 0x38FACC15 : (canInvest ? 0x3322D3EE : 0x26FFFFFF);
                context.fill(box.x - 1, box.y - 1, box.x + box.w + 1, box.y + box.h + 1, glow);
            }

            context.fill(box.x, box.y, box.x + box.w, box.y + box.h, bgColor);
            AetheriaHudOverlay.drawBorder(context, box.x, box.y, box.w, box.h, borderColor);

            // Faixa lateral da cor do ramo (ou ouro para Keystone)
            int accentBar = unlocked ? (keystone ? COLOR_BORDER_MAXED : node.branch.color) : 0xFF2F3245;
            context.fill(box.x + 1, box.y + 1, box.x + 3, box.y + box.h - 1, accentBar);

            // Badge de rank "r/max" alinhado à direita
            String rankText = rank + "/" + node.maxRank;
            int rankW = this.textRenderer.getWidth(rankText);
            int rankColor = maxed ? COLOR_BORDER_MAXED : (rank > 0 ? 0xFF67E8F9 : (unlocked ? 0xFF94A3B8 : 0xFF52566A));
            int textY = box.y + Math.max(2, (box.h - 8) / 2);
            context.drawTextWithShadow(this.textRenderer, rankText, box.x + box.w - rankW - 3, textY, rankColor);

            // Nome do talento (com estrela ★ para Keystone Tier 6)
            String prefix = keystone ? "★ " : "";
            int maxNameW = Math.max(18, box.w - rankW - 10);
            String label = this.textRenderer.trimToWidth(prefix + node.displayName, maxNameW);
            context.drawTextWithShadow(this.textRenderer, label, box.x + 5, textY, textColor);
        }

        // Tooltip detalhado do nó sob o cursor
        if (hovered != null) {
            renderNodeTooltip(context, hovered.node, ranks, unspent, mouseX, mouseY);
        }
    }

    private void renderNodeTooltip(
            DrawContext context,
            SkillTree.Node node,
            Map<String, Integer> ranks,
            int unspent,
            int mouseX,
            int mouseY
    ) {
        int rank = ranks.getOrDefault(node.id, 0);
        int bPts = SkillTree.branchPoints(ranks, node.branch);
        boolean unlocked = bPts >= node.reqBranchPoints;
        boolean maxed = rank >= node.maxRank;
        boolean canInvest = SkillTree.canInvest(ranks, unspent, node);

        List<Text> lines = new ArrayList<>();
        String tierTag = node.tier >= 6 ? "§6★ Keystone (Tier 6)" : ("§7Tier " + node.tier);
        lines.add(Text.literal((maxed ? "§6" : "§b") + node.displayName + " §8[" + rank + "/" + node.maxRank + "]"));
        lines.add(Text.literal("§7Ramo: §f" + node.branch.displayName + " §8· " + tierTag));
        lines.add(Text.literal("§f" + node.description));

        if (rank > 0) {
            lines.add(Text.literal("§aAtual: " + node.formatBonus(rank)));
        }
        if (!maxed) {
            lines.add(Text.literal("§ePróximo nível: " + node.formatBonus(rank + 1)));
        }

        if (node.reqBranchPoints > 0) {
            String reqColor = unlocked ? "§a✔ " : "§c✖ ";
            lines.add(Text.literal(reqColor + "Requer " + node.reqBranchPoints + " pts em " + node.branch.displayName
                    + " §7(atual: " + bPts + ")"));
        }

        if (maxed) {
            lines.add(Text.literal("§6★ Talento no nível máximo!"));
        } else if (canInvest) {
            lines.add(Text.literal("§b▶ Clique para investir 1 SP"));
        } else if (!unlocked) {
            lines.add(Text.literal("§cBloqueado — invista nos tiers anteriores"));
        } else {
            lines.add(Text.literal("§7Sem pontos de talento (SP) disponíveis"));
        }

        context.drawTooltip(this.textRenderer, lines, mouseX, mouseY);
    }

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button) {
        if (button == 0) {
            Map<String, Integer> ranks = SkillTree.decodeRanks(ClientHudDataHolder.encodedTreeRanks);
            int unspent = Math.max(0, ClientHudDataHolder.unspentSkillPoints);
            for (NodeBox box : this.nodeBoxes) {
                if (box.contains(mouseX, mouseY)) {
                    if (SkillTree.canInvest(ranks, unspent, box.node)) {
                        AetheriaClient.sendSkillTreeAction("invest", box.node.id);
                        playClickSound();
                    }
                    return true;
                }
            }
        }
        return super.mouseClicked(mouseX, mouseY, button);
    }

    @Override
    public boolean keyPressed(int keyCode, int scanCode, int modifiers) {
        if (ModKeybindings.SKILL_TREE != null && ModKeybindings.SKILL_TREE.matchesKey(keyCode, scanCode)) {
            this.close();
            return true;
        }
        if (ModKeybindings.RPG_MENU != null && ModKeybindings.RPG_MENU.matchesKey(keyCode, scanCode)) {
            if (this.client != null) {
                this.client.setScreen(new RpgMenuScreen());
            }
            return true;
        }
        if (keyCode == GLFW.GLFW_KEY_ESCAPE) {
            this.close();
            return true;
        }
        return super.keyPressed(keyCode, scanCode, modifiers);
    }

    @Override
    public boolean shouldPause() {
        return false;
    }

    private static String branchIcon(SkillTree.Branch branch) {
        return switch (branch) {
            case COMBAT -> "⚔";
            case ARCANE -> "✦";
            case GUARDIAN -> "🛡";
            case HUNTER -> "🏹";
        };
    }

    private static void playClickSound() {
        MinecraftClient mc = MinecraftClient.getInstance();
        if (mc != null && mc.getSoundManager() != null) {
            mc.getSoundManager().play(PositionedSoundInstance.master(SoundEvents.UI_BUTTON_CLICK, 1.0f));
        }
    }
}
