package com.aetheria.network;

import com.aetheria.AetheriaMod;
import net.minecraft.network.RegistryByteBuf;
import net.minecraft.network.codec.PacketCodec;
import net.minecraft.network.packet.CustomPayload;

public record TravelRealmPayload(String realm) implements CustomPayload {

    public static final CustomPayload.Id<TravelRealmPayload> ID =
            new CustomPayload.Id<>(AetheriaMod.id("travel_realm"));

    public static final PacketCodec<RegistryByteBuf, TravelRealmPayload> CODEC = PacketCodec.of(
            (payload, buf) -> buf.writeString(payload.realm() == null ? "overworld" : payload.realm()),
            buf -> new TravelRealmPayload(buf.readString())
    );

    @Override
    public Id<? extends CustomPayload> getId() {
        return ID;
    }
}
