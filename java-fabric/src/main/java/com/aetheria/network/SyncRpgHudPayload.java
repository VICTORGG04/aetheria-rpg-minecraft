package com.aetheria.network;

import com.aetheria.AetheriaMod;
import net.minecraft.network.RegistryByteBuf;
import net.minecraft.network.codec.PacketCodec;
import net.minecraft.network.packet.CustomPayload;

public record SyncRpgHudPayload(
        String classSlug,
        int level,
        int xp,
        int nextXp,
        int mana,
        int maxMana,
        int cd1Ticks,
        int cd2Ticks,
        int cd3Ticks,
        String realmName,
        String skill1Id,
        String skill2Id,
        String skill3Id,
        int unspentSkillPoints,
        String encodedTreeRanks
) implements CustomPayload {

    public static final CustomPayload.Id<SyncRpgHudPayload> ID =
            new CustomPayload.Id<>(AetheriaMod.id("sync_rpg_hud"));

    public static final PacketCodec<RegistryByteBuf, SyncRpgHudPayload> CODEC = PacketCodec.of(
            SyncRpgHudPayload::write,
            SyncRpgHudPayload::read
    );

    private void write(RegistryByteBuf buf) {
        buf.writeString(this.classSlug == null ? "" : this.classSlug);
        buf.writeVarInt(this.level);
        buf.writeVarInt(this.xp);
        buf.writeVarInt(this.nextXp);
        buf.writeVarInt(this.mana);
        buf.writeVarInt(this.maxMana);
        buf.writeVarInt(this.cd1Ticks);
        buf.writeVarInt(this.cd2Ticks);
        buf.writeVarInt(this.cd3Ticks);
        buf.writeString(this.realmName == null ? "Overworld" : this.realmName);
        buf.writeString(this.skill1Id == null ? "guerreiro_1" : this.skill1Id);
        buf.writeString(this.skill2Id == null ? "guerreiro_2" : this.skill2Id);
        buf.writeString(this.skill3Id == null ? "guerreiro_3" : this.skill3Id);
        buf.writeVarInt(this.unspentSkillPoints);
        buf.writeString(this.encodedTreeRanks == null ? "" : this.encodedTreeRanks);
    }

    private static SyncRpgHudPayload read(RegistryByteBuf buf) {
        String classSlug = buf.readString();
        int level = buf.readVarInt();
        int xp = buf.readVarInt();
        int nextXp = buf.readVarInt();
        int mana = buf.readVarInt();
        int maxMana = buf.readVarInt();
        int cd1Ticks = buf.readVarInt();
        int cd2Ticks = buf.readVarInt();
        int cd3Ticks = buf.readVarInt();
        String realmName = buf.readString();
        String skill1Id = buf.readString();
        String skill2Id = buf.readString();
        String skill3Id = buf.readString();
        int unspentSkillPoints = buf.readVarInt();
        String encodedTreeRanks = buf.readString();
        return new SyncRpgHudPayload(
                classSlug,
                level,
                xp,
                nextXp,
                mana,
                maxMana,
                cd1Ticks,
                cd2Ticks,
                cd3Ticks,
                realmName,
                skill1Id,
                skill2Id,
                skill3Id,
                unspentSkillPoints,
                encodedTreeRanks
        );
    }

    @Override
    public Id<? extends CustomPayload> getId() {
        return ID;
    }
}
