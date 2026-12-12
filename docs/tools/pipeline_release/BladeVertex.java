import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import mods.flammpfeil.slashblade.client.renderer.model.obj.*;
import net.minecraft.client.renderer.texture.OverlayTexture;
import org.joml.Vector3f;

/**
 * Build-time template copied into WavefrontObject. The builder redirects the guard
 * to the addon's nest host, where the private wrapper can be checked directly.
 */
final class BladeVertex {
    private static boolean checkWrapper(VertexConsumer sink, String[] names) {
        throw new AssertionError("unlinked guard");
    }

    private static boolean sdbf$usePacked(VertexConsumer sink, String[] names, String model) {
        if (!"slashblade_sendims:model/zenith_final/zenith_final.obj".equals(model)) return false;
        try {
            return checkWrapper(sink, names);
        } catch (LinkageError missingAddon) {
            return false;
        }
    }

    static void sdbf$drawGroup(GroupObject group, VertexConsumer sink, PoseStack stack,
                               int light, int color, String model, String[] names) {
        if (!sdbf$usePacked(sink, names, model) || Face.alphaOverride != Face.alphaNoOverride) {
            group.render(sink, stack, light, color);
            return;
        }

        // Preserve the consumer and draw order. Only change the vertex API used.
        var pose = stack.m_85850_();
        var m = pose.m_252922_();
        var rotation = pose.m_252943_();
        var normal = new Vector3f();
        var uv = Face.uvOperator;
        float r = ((color >>> 16) & 255) / 255f, g = ((color >>> 8) & 255) / 255f;
        float b = (color & 255) / 255f, a = (color >>> 24) / 255f;
        int overlay = OverlayTexture.f_118083_;
        for (Face face : group.faces) {
            if (face.faceNormal == null) face.faceNormal = face.calculateFaceNormal();
            var tex = face.textureCoordinates;
            var nx = face.vertexNormals;
            for (int i = 0; i < face.vertices.length; ++i) {
                var p = face.vertices[i];
                // Keep the exact addition order from Emberbium's MatrixHelper.
                float x = m.m00()*p.x + (m.m10()*p.y + (m.m20()*p.z + m.m30()));
                float y = m.m01()*p.x + (m.m11()*p.y + (m.m21()*p.z + m.m31()));
                float z = m.m02()*p.x + (m.m12()*p.y + (m.m22()*p.z + m.m32()));

                float u = 0, v = 0;
                if (tex != null && tex.length > 0) {
                    float du = face.texUSign != null && i < face.texUSign.length && face.texUSign[i] ? -0.0005f : 0.0005f;
                    float dv = face.texVSign != null && i < face.texVSign.length && face.texVSign[i] ? -0.0005f : 0.0005f;
                    u = tex[i].u * uv.x() + uv.z() + du;
                    v = tex[i].v * uv.y() + uv.w() + dv;
                }
                var n = nx != null && i < nx.length && nx[i] != null ? nx[i] : face.faceNormal;
                if (n == null) normal.zero();
                else normal.set(n.x, n.y, n.z);
                if (rotation != null) normal.mul(rotation);
                if (normal.lengthSquared() > 0) normal.normalize();
                sink.m_5954_(x, y, z, r, g, b, a, u, v, overlay, light, normal.x(), normal.y(), normal.z());
            }
        }
    }
}
