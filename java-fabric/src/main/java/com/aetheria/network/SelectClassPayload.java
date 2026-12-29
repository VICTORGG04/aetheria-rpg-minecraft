package com.aetheria.network;

import com.aetheria.AetheriaMod;
import net.minecraft.network.RegistryByteBuf;
import net.minecraft.network.codec.PacketCodec;
import net.minecraft.network.packet.CustomPayload;

public record SelectClassPayload(String classSlug) implements CustomPayload {

    public static final CustomPayload.Id<SelectClassPayload> ID =
            new CustomPayload.Id<>(AetheriaMod.id("select_class"));

    public static final PacketCodec<RegistryByteBuf, SelectClassPayload> CODEC = PacketCodec.of(
            (payload, buf) -> buf.writeString(payload.classSlug() == null ? "" : payload.classSlug()),
            buf -> new SelectClassPayload(buf.readString())
    );

    @Override
    public Id<? extends CustomPayload> getId() {
        return ID;
    }
}
