package com.aetheria.network;

import com.aetheria.AetheriaMod;
import net.minecraft.network.RegistryByteBuf;
import net.minecraft.network.codec.PacketCodec;
import net.minecraft.network.packet.CustomPayload;

public record HitDamagePayload(
        int entityId,
        double x,
        double y,
        double z,
        float damage,
        byte elementKind,
        boolean crit
) implements CustomPayload {

    public static final byte ELEMENT_PHYSICAL = 0;
    public static final byte ELEMENT_ARCANE = 1;
    public static final byte ELEMENT_FIRE = 2;
    public static final byte ELEMENT_SHADOW = 3;
    public static final byte ELEMENT_HOLY = 4;
    public static final byte ELEMENT_NATURE = 5;

    public static final CustomPayload.Id<HitDamagePayload> ID =
            new CustomPayload.Id<>(AetheriaMod.id("hit_damage"));

    public static final PacketCodec<RegistryByteBuf, HitDamagePayload> CODEC = PacketCodec.of(
            HitDamagePayload::write,
            HitDamagePayload::read
    );

    private void write(RegistryByteBuf buf) {
        buf.writeVarInt(this.entityId);
        buf.writeDouble(this.x);
        buf.writeDouble(this.y);
        buf.writeDouble(this.z);
        buf.writeFloat(this.damage);
        buf.writeByte(this.elementKind);
        buf.writeBoolean(this.crit);
    }

    private static HitDamagePayload read(RegistryByteBuf buf) {
        int entityId = buf.readVarInt();
        double x = buf.readDouble();
        double y = buf.readDouble();
        double z = buf.readDouble();
        float damage = buf.readFloat();
        byte elementKind = buf.readByte();
        boolean crit = buf.readBoolean();
        return new HitDamagePayload(entityId, x, y, z, damage, elementKind, crit);
    }

    @Override
    public Id<? extends CustomPayload> getId() {
        return ID;
    }
}
