package com.aetheria.client.hud;

import net.fabricmc.fabric.api.client.rendering.v1.HudRenderCallback;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.font.TextRenderer;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.render.Camera;
import net.minecraft.client.render.RenderTickCounter;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.util.math.Vec3d;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;
import java.util.Locale;
import java.util.concurrent.ThreadLocalRandom;

/**
 * Overlay de números flutuantes de dano 3D -> 2D (Hit-Damage Popups) do Aetheria RPG v4.3.
 * Projeta a posição do impacto no mundo usando a câmera ativa, FOV e proporção da janela.
 */
public final class HitDamageOverlay implements HudRenderCallback {

    private static final int MAX_POPUPS = 64;
    private static final long NORMAL_LIFETIME_MS = 1000L;
    private static final long CRIT_LIFETIME_MS = 1200L;

    // Cores elementais por elementKind (0..5)
    public static final int COLOR_PHYSICAL = 0xFFF8FAFC;
    public static final int COLOR_PHYSICAL_CRIT = 0xFFFF4D4D;
    public static final int COLOR_ARCANE = 0xFF38BDF8;
    public static final int COLOR_FIRE = 0xFFFB923C;
    public static final int COLOR_SHADOW = 0xFFC084FC;
    public static final int COLOR_HOLY = 0xFFFACC15;
    public static final int COLOR_NATURE = 0xFF4ADE80;

    private static final List<DamagePopup> POPUPS = new ArrayList<>();

    private static final class DamagePopup {
        final double worldX;
        final double worldY;
        final double worldZ;
        final double jitterX;
        final double jitterZ;
        final String label;
        final int baseRgb;
        final boolean crit;
        final long spawnTimeMs;
        final long lifetimeMs;

        DamagePopup(
                double worldX,
                double worldY,
                double worldZ,
                double jitterX,
                double jitterZ,
                String label,
                int baseRgb,
                boolean crit,
                long spawnTimeMs,
                long lifetimeMs
        ) {
            this.worldX = worldX;
            this.worldY = worldY;
            this.worldZ = worldZ;
            this.jitterX = jitterX;
            this.jitterZ = jitterZ;
            this.label = label;
            this.baseRgb = baseRgb & 0x00FFFFFF;
            this.crit = crit;
            this.spawnTimeMs = spawnTimeMs;
            this.lifetimeMs = lifetimeMs;
        }
    }

    private HitDamageOverlay() {
    }

    public static void register() {
        HudRenderCallback.EVENT.register(new HitDamageOverlay());
    }

    public static void clear() {
        synchronized (POPUPS) {
            POPUPS.clear();
        }
    }

    /**
     * Registra um novo número flutuante disparado por {@code HitDamagePayload}.
     */
    public static void spawn(double x, double y, double z, float damage, byte elementKind, boolean crit) {
        if (damage <= 0.01f) {
            return;
        }
        ThreadLocalRandom rng = ThreadLocalRandom.current();
        double jx = (rng.nextDouble() - 0.5) * 0.52;
        double jz = (rng.nextDouble() - 0.5) * 0.52;

        String dmgText = formatDamageValue(damage);
        String label = crit ? ("✦ CRIT -" + dmgText + "!") : ("-" + dmgText);
        int rgb = resolveElementColor(elementKind, crit);
        long now = System.currentTimeMillis();
        long lifetime = crit ? CRIT_LIFETIME_MS : NORMAL_LIFETIME_MS;

        synchronized (POPUPS) {
            if (POPUPS.size() >= MAX_POPUPS) {
                POPUPS.remove(0);
            }
            POPUPS.add(new DamagePopup(x, y + 0.15, z, jx, jz, label, rgb, crit, now, lifetime));
        }
    }

    public static int resolveElementColor(byte elementKind, boolean crit) {
        return switch (elementKind) {
            case 1 -> COLOR_ARCANE;
            case 2 -> COLOR_FIRE;
            case 3 -> COLOR_SHADOW;
            case 4 -> COLOR_HOLY;
            case 5 -> COLOR_NATURE;
            default -> crit ? COLOR_PHYSICAL_CRIT : COLOR_PHYSICAL;
        };
    }

    private static String formatDamageValue(float damage) {
        if (damage >= 10.0f || Math.abs(damage - Math.round(damage)) < 0.05f) {
            return Integer.toString(Math.max(1, Math.round(damage)));
        }
        return String.format(Locale.ROOT, "%.1f", damage);
    }

    @Override
    public void onHudRender(DrawContext context, RenderTickCounter tickCounter) {
        MinecraftClient client = MinecraftClient.getInstance();
        if (client == null || client.player == null || client.world == null || client.options.hudHidden) {
            return;
        }
        if (client.currentScreen != null) {
            return;
        }

        long now = System.currentTimeMillis();
        List<DamagePopup> snapshot;
        synchronized (POPUPS) {
            if (POPUPS.isEmpty()) {
                return;
            }
            Iterator<DamagePopup> it = POPUPS.iterator();
            while (it.hasNext()) {
                DamagePopup p = it.next();
                if (now - p.spawnTimeMs >= p.lifetimeMs) {
                    it.remove();
                }
            }
            if (POPUPS.isEmpty()) {
                return;
            }
            snapshot = new ArrayList<>(POPUPS);
        }

        Camera camera = client.gameRenderer.getCamera();
        if (camera == null || !camera.isReady()) {
            return;
        }

        Vec3d camPos = camera.getPos();
        Quaternionf invRot = new Quaternionf(camera.getRotation()).conjugate();

        int screenW = context.getScaledWindowWidth();
        int screenH = context.getScaledWindowHeight();
        if (screenW <= 0 || screenH <= 0) {
            return;
        }

        double fovDeg = Math.max(30.0, Math.min(130.0, client.options.getFov().getValue()));
        double tanHalfFov = Math.tan(Math.toRadians(fovDeg * 0.5));
        double aspect = (double) screenW / (double) screenH;

        TextRenderer tr = client.textRenderer;
        MatrixStack matrices = context.getMatrices();
        Vector3f rel = new Vector3f();

        for (DamagePopup popup : snapshot) {
            float progress = Math.max(0f, Math.min(1f, (float) (now - popup.spawnTimeMs) / (float) popup.lifetimeMs));

            // Deslocamento suave para cima + leve deriva horizontal
            double rise = 0.85 * (1.0 - Math.pow(1.0 - progress, 2.0));
            double px = popup.worldX + popup.jitterX * (0.4 + 0.6 * progress);
            double py = popup.worldY + rise;
            double pz = popup.worldZ + popup.jitterZ * (0.4 + 0.6 * progress);

            rel.set((float) (px - camPos.x), (float) (py - camPos.y), (float) (pz - camPos.z));
            invRot.transform(rel);

            // No espaço de câmera do Minecraft, -Z aponta para frente
            double depth = -rel.z;
            if (depth <= 0.15 || depth > 72.0) {
                continue;
            }

            double ndcX = rel.x / (depth * tanHalfFov * aspect);
            double ndcY = rel.y / (depth * tanHalfFov);
            if (ndcX < -1.25 || ndcX > 1.25 || ndcY < -1.25 || ndcY > 1.25) {
                continue;
            }

            float sx = (float) ((ndcX + 1.0) * 0.5 * screenW);
            float sy = (float) ((1.0 - ndcY) * 0.5 * screenH);

            // Escala "pop" no spawn + atenuação suave pela distância
            float popScale;
            if (progress < 0.14f) {
                float t = progress / 0.14f;
                popScale = (popup.crit ? 1.65f : 1.38f) - (popup.crit ? 0.45f : 0.38f) * t;
            } else {
                popScale = popup.crit ? 1.20f : 1.0f;
            }
            float distScale = (float) Math.max(0.68, Math.min(1.15, 7.5 / (depth + 3.5)));
            float finalScale = popScale * distScale;

            // Fade-out nos últimos 30% de vida
            float alphaF = progress > 0.70f ? Math.max(0.08f, (1.0f - progress) / 0.30f) : 1.0f;
            int alpha = Math.max(20, Math.min(255, Math.round(alphaF * 255.0f)));
            int argb = (alpha << 24) | popup.baseRgb;

            int textW = tr.getWidth(popup.label);

            matrices.push();
            try {
                matrices.translate(sx, sy, 0.0f);
                matrices.scale(finalScale, finalScale, 1.0f);
                context.drawTextWithShadow(tr, popup.label, -textW / 2, -4, argb);
            } finally {
                matrices.pop();
            }
        }
    }
}
