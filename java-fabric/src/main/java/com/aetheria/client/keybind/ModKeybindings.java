package com.aetheria.client.keybind;

import net.fabricmc.fabric.api.client.keybinding.v1.KeyBindingHelper;
import net.minecraft.client.option.KeyBinding;
import net.minecraft.client.util.InputUtil;
import org.lwjgl.glfw.GLFW;

import java.util.Locale;

/**
 * Teclas de atalho do Aetheria RPG v4.3 (Minecraft Java Edition 1.21.4 Fabric).
 */
public final class ModKeybindings {
    public static final String CATEGORY = "key.categories.aetheria";

    public static KeyBinding SKILL_1;
    public static KeyBinding SKILL_2;
    public static KeyBinding SKILL_3;
    public static KeyBinding RPG_MENU;
    public static KeyBinding SKILL_TREE;
    public static KeyBinding HUD_MODE;
    public static KeyBinding OPEN_BACKPACK;

    private ModKeybindings() {
    }

    public static void register() {
        SKILL_1 = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.aetheria.skill_1",
                InputUtil.Type.KEYSYM,
                GLFW.GLFW_KEY_R,
                CATEGORY
        ));
        SKILL_2 = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.aetheria.skill_2",
                InputUtil.Type.KEYSYM,
                GLFW.GLFW_KEY_G,
                CATEGORY
        ));
        SKILL_3 = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.aetheria.skill_3",
                InputUtil.Type.KEYSYM,
                GLFW.GLFW_KEY_V,
                CATEGORY
        ));
        RPG_MENU = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.aetheria.menu",
                InputUtil.Type.KEYSYM,
                GLFW.GLFW_KEY_K,
                CATEGORY
        ));
        SKILL_TREE = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.aetheria.skill_tree",
                InputUtil.Type.KEYSYM,
                GLFW.GLFW_KEY_J,
                CATEGORY
        ));
        HUD_MODE = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.aetheria.hud_mode",
                InputUtil.Type.KEYSYM,
                GLFW.GLFW_KEY_H,
                CATEGORY
        ));
        OPEN_BACKPACK = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.aetheria.open_backpack",
                InputUtil.Type.KEYSYM,
                GLFW.GLFW_KEY_B,
                CATEGORY
        ));
    }

    public static String getBoundKeyLabel(KeyBinding binding, String fallback) {
        if (binding == null) {
            return fallback;
        }
        try {
            String label = binding.getBoundKeyLocalizedText().getString();
            if (label != null && !label.isBlank()) {
                return label.toUpperCase(Locale.ROOT);
            }
        } catch (Throwable ignored) {
            // fallback safely if queried before localization initializes
        }
        return fallback;
    }
}
