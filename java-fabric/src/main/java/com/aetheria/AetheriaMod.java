package com.aetheria;

import com.aetheria.command.ModCommands;
import com.aetheria.entity.ModEntities;
import com.aetheria.network.ModNetworking;
import com.aetheria.registry.ModBlocks;
import com.aetheria.registry.ModItemGroups;
import com.aetheria.registry.ModItems;
import com.aetheria.rpg.RpgEvents;
import com.aetheria.world.ModWorldGen;
import net.fabricmc.api.ModInitializer;
import net.minecraft.util.Identifier;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public class AetheriaMod implements ModInitializer {

    public static final String MOD_ID = "aetheria";
    public static final Logger LOGGER = LoggerFactory.getLogger(MOD_ID);

    public static Identifier id(String path) {
        return Identifier.of(MOD_ID, path);
    }

    @Override
    public void onInitialize() {
        LOGGER.info("Inicializando Aetheria RPG v4.0.0 (Fabric 1.21.4)...");
        ModBlocks.register();
        ModEntities.register();
        ModItems.register();
        ModItemGroups.register();
        ModNetworking.registerServer();
        ModWorldGen.register();
        ModCommands.register();
        RpgEvents.register();
        LOGGER.info("Aetheria RPG v4.0.0 carregado com sucesso ({} blocos, {} itens).",
                ModBlocks.BLOCKS.size(), ModItems.ITEMS.size());
    }
}
