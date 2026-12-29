package com.aetheria.network;

import com.aetheria.AetheriaMod;
import net.minecraft.network.RegistryByteBuf;
import net.minecraft.network.codec.PacketCodec;
import net.minecraft.network.packet.CustomPayload;

public record EquipSkillPayload(int slot, String skillId) implements CustomPayload {

    public static final CustomPayload.Id<EquipSkillPayload> ID =
            new CustomPayload.Id<>(AetheriaMod.id("equip_skill"));

    public static final PacketCodec<RegistryByteBuf, EquipSkillPayload> CODEC = PacketCodec.of(
            (payload, buf) -> {
                buf.writeVarInt(payload.slot());
                buf.writeString(payload.skillId() == null ? "" : payload.skillId());
            },
            buf -> new EquipSkillPayload(buf.readVarInt(), buf.readString())
    );

    @Override
    public Id<? extends CustomPayload> getId() {
        return ID;
    }
}
