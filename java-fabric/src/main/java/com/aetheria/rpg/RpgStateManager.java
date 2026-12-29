package com.aetheria.rpg;

import net.minecraft.nbt.NbtCompound;
import net.minecraft.registry.RegistryWrapper;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.PersistentState;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

public class RpgStateManager extends PersistentState {

    private static final String STATE_ID = "aetheria_rpg_state";

    private final Map<UUID, PlayerRpgData> players = new HashMap<>();
    private boolean netherCitadelBuilt = false;
    private int netherAnchorY = 66;
    private boolean aetherSanctuaryBuilt = false;
    private boolean voidCitadelBuilt = false;

    public static final PersistentState.Type<RpgStateManager> TYPE = new PersistentState.Type<>(
            RpgStateManager::new,
            RpgStateManager::createFromNbt,
            null
    );

    public RpgStateManager() {
    }

    public static RpgStateManager get(MinecraftServer server) {
        return server.getOverworld().getPersistentStateManager().getOrCreate(TYPE, STATE_ID);
    }

    public PlayerRpgData getOrCreatePlayer(UUID uuid) {
        return players.computeIfAbsent(uuid, k -> {
            markDirty();
            return new PlayerRpgData();
        });
    }

    public boolean isNetherCitadelBuilt() {
        return netherCitadelBuilt;
    }

    public void setNetherCitadelBuilt(boolean built, int anchorY) {
        this.netherCitadelBuilt = built;
        this.netherAnchorY = anchorY;
        markDirty();
    }

    public int getNetherAnchorY() {
        return netherAnchorY;
    }

    public boolean isAetherSanctuaryBuilt() {
        return aetherSanctuaryBuilt;
    }

    public void setAetherSanctuaryBuilt(boolean built) {
        this.aetherSanctuaryBuilt = built;
        markDirty();
    }

    public boolean isVoidCitadelBuilt() {
        return voidCitadelBuilt;
    }

    public void setVoidCitadelBuilt(boolean built) {
        this.voidCitadelBuilt = built;
        markDirty();
    }

    @Override
    public NbtCompound writeNbt(NbtCompound nbt, RegistryWrapper.WrapperLookup registries) {
        NbtCompound playersTag = new NbtCompound();
        for (Map.Entry<UUID, PlayerRpgData> entry : players.entrySet()) {
            playersTag.put(entry.getKey().toString(), entry.getValue().toNbt());
        }
        nbt.put("players", playersTag);
        nbt.putBoolean("netherCitadelBuilt", netherCitadelBuilt);
        nbt.putInt("netherAnchorY", netherAnchorY);
        nbt.putBoolean("aetherSanctuaryBuilt", aetherSanctuaryBuilt);
        nbt.putBoolean("voidCitadelBuilt", voidCitadelBuilt);
        return nbt;
    }

    public static RpgStateManager createFromNbt(NbtCompound nbt, RegistryWrapper.WrapperLookup registries) {
        RpgStateManager state = new RpgStateManager();
        if (nbt.contains("players")) {
            NbtCompound playersTag = nbt.getCompound("players");
            for (String key : playersTag.getKeys()) {
                try {
                    UUID uuid = UUID.fromString(key);
                    state.players.put(uuid, PlayerRpgData.fromNbt(playersTag.getCompound(key)));
                } catch (IllegalArgumentException ignored) {
                }
            }
        }
        state.netherCitadelBuilt = nbt.getBoolean("netherCitadelBuilt");
        int savedY = nbt.getInt("netherAnchorY");
        state.netherAnchorY = savedY > 0 ? savedY : 66;
        state.aetherSanctuaryBuilt = nbt.getBoolean("aetherSanctuaryBuilt");
        state.voidCitadelBuilt = nbt.getBoolean("voidCitadelBuilt");
        return state;
    }
}
