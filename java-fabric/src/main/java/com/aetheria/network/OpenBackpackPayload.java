package com.aetheria.network;

import com.aetheria.AetheriaMod;
import net.minecraft.network.RegistryByteBuf;
import net.minecraft.network.codec.PacketCodec;
import net.minecraft.network.packet.CustomPayload;

public record OpenBackpackPayload() implements CustomPayload {

    public static final OpenBackpackPayload INSTANCE = new OpenBackpackPayload();

    public static final CustomPayload.Id<OpenBackpackPayload> ID =
            new CustomPayload.Id<>(AetheriaMod.id("open_backpack"));

    public static final PacketCodec<RegistryByteBuf, OpenBackpackPayload> CODEC =
            PacketCodec.unit(INSTANCE);

    @Override
    public Id<? extends CustomPayload> getId() {
        return ID;
    }
}
