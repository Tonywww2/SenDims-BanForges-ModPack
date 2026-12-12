package com.mojang.blaze3d.vertex;
import org.joml.Matrix4f;
public interface VertexConsumer {
    VertexConsumer m_252986_(Matrix4f m, float x, float y, float z);
    VertexConsumer m_6122_(int r, int g, int b, int a);
    VertexConsumer m_7421_(float u, float v);
    VertexConsumer m_86008_(int overlay);
    VertexConsumer m_85969_(int light);
    VertexConsumer m_5601_(float nx, float ny, float nz);
    void m_5752_();
    void m_5954_(float x, float y, float z, float r, float g, float b, float a, float u, float v,
                 int overlay, int light, float nx, float ny, float nz);
}
