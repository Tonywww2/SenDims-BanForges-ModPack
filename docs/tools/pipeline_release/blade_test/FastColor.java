package net.minecraft.util;
public final class FastColor {
    public static final class ARGB32 {
        public static int m_13665_(int c) { return (c >>> 16) & 255; }
        public static int m_13667_(int c) { return (c >>> 8) & 255; }
        public static int m_13669_(int c) { return c & 255; }
        public static int m_13655_(int c) { return c >>> 24; }
    }
}
