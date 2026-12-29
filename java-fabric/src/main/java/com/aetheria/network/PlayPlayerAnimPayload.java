package com.aetheria.network;

import com.aetheria.AetheriaMod;
import net.minecraft.network.RegistryByteBuf;
import net.minecraft.network.codec.PacketCodec;
import net.minecraft.network.packet.CustomPayload;

import java.util.UUID;

public record PlayPlayerAnimPayload(UUID playerUuid, String animId) implements CustomPayload {

    public static final CustomPayload.Id<PlayPlayerAnimPayload> ID =
            new CustomPayload.Id<>(AetheriaMod.id("play_player_anim"));

    public static final PacketCodec<RegistryByteBuf, PlayPlayerAnimPayload> CODEC = PacketCodec.of(
            (payload, buf) -> {
                buf.writeUuid(payload.playerUuid() == null ? new UUID(0L, 0L) : payload.playerUuid());
                buf.writeString(payload.animId() == null ? "" : payload.animId());
            },
            buf -> new PlayPlayerAnimPayload(buf.readUuid(), buf.readString())
    );

    @Override
    public Id<? extends CustomPayload> getId() {
        return ID;
    }
}
