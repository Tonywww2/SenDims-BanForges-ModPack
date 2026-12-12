package com.mojang.blaze3d.vertex;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
public final class PoseStack {
    public record Pose(Matrix4f m_252922_, Matrix3f m_252943_) {}
    public final Pose pose = new Pose(new Matrix4f(), new Matrix3f());
    public Pose m_85850_() { return pose; }
}
