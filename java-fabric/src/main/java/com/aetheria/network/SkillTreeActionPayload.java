package com.aetheria.network;

import com.aetheria.AetheriaMod;
import net.minecraft.network.RegistryByteBuf;
import net.minecraft.network.codec.PacketCodec;
import net.minecraft.network.packet.CustomPayload;

public record SkillTreeActionPayload(String action, String nodeId) implements CustomPayload {

    public static final CustomPayload.Id<SkillTreeActionPayload> ID =
            new CustomPayload.Id<>(AetheriaMod.id("skill_tree_action"));

    public static final PacketCodec<RegistryByteBuf, SkillTreeActionPayload> CODEC = PacketCodec.of(
            (payload, buf) -> {
                buf.writeString(payload.action() == null ? "" : payload.action());
                buf.writeString(payload.nodeId() == null ? "" : payload.nodeId());
            },
            buf -> new SkillTreeActionPayload(buf.readString(), buf.readString())
    );

    @Override
    public Id<? extends CustomPayload> getId() {
        return ID;
    }
}
