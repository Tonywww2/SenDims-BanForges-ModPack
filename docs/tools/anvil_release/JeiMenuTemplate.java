import java.lang.ref.WeakReference;
import java.util.Objects;
import net.minecraft.client.Minecraft;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AnvilMenu;
import net.minecraft.world.inventory.GrindstoneMenu;

// The build tool copies each getter into its own JEI helper. A single volatile
// write publishes the owner and menu as a pair, with no strong edge to either.
final class JeiMenuTemplate {
    private static volatile WeakReference<?>[] ANVIL_MENU;
    private static volatile WeakReference<?>[] GRINDSTONE_MENU;

    public static AnvilMenu getFakeAnvilMenu() {
        Player owner = Objects.requireNonNull(Minecraft.m_91087_().f_91074_);
        WeakReference<?>[] entry = ANVIL_MENU;
        if (entry != null && entry[0].get() == owner) {
            AnvilMenu cached = (AnvilMenu) entry[1].get();
            if (cached != null) return cached;
        }
        AnvilMenu menu = new AnvilMenu(0, new Inventory(owner));
        ANVIL_MENU = new WeakReference<?>[] {new WeakReference<>(owner), new WeakReference<>(menu)};
        return menu;
    }

    public static GrindstoneMenu getFakeGrindstoneMenu() {
        Player owner = Minecraft.m_91087_().f_91074_;
        if (owner == null) return null;
        WeakReference<?>[] entry = GRINDSTONE_MENU;
        if (entry != null && entry[0].get() == owner) {
            GrindstoneMenu cached = (GrindstoneMenu) entry[1].get();
            if (cached != null) return cached;
        }
        GrindstoneMenu menu = new GrindstoneMenu(0, new Inventory(owner));
        GRINDSTONE_MENU = new WeakReference<?>[] {new WeakReference<>(owner), new WeakReference<>(menu)};
        return menu;
    }
}
