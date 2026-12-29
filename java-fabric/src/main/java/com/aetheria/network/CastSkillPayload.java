package com.aetheria.network;

import com.aetheria.AetheriaMod;
import net.minecraft.network.RegistryByteBuf;
import net.minecraft.network.codec.PacketCodec;
import net.minecraft.network.packet.CustomPayload;

public record CastSkillPayload(int slot) implements CustomPayload {

    public static final CustomPayload.Id<CastSkillPayload> ID =
            new CustomPayload.Id<>(AetheriaMod.id("cast_skill"));

    public static final PacketCodec<RegistryByteBuf, CastSkillPayload> CODEC = PacketCodec.of(
            (payload, buf) -> buf.writeVarInt(payload.slot()),
            buf -> new CastSkillPayload(buf.readVarInt())
    );

    @Override
    public Id<? extends CustomPayload> getId() {
        return ID;
    }
}
