import java.lang.ref.WeakReference;
import java.util.ArrayList;
import java.util.List;

/** Only the sdbf$ members are merged into the original class. */
final class CallbackTemplate {
    static List<Runnable> reloadCallbacks;
    private void lambda$new$0() { throw new AssertionError("Use the original callback"); }

    private static List<WeakReference<CallbackTemplate>> sdbf$players;
    private static Runnable sdbf$dispatcher;

    private static synchronized void sdbf$register(CallbackTemplate owner) {
        // Logout clears the public list. Re-create our private generation on next join.
        if (sdbf$dispatcher == null || !reloadCallbacks.contains(sdbf$dispatcher)) {
            sdbf$players = new ArrayList<>();
            sdbf$dispatcher = CallbackTemplate::sdbf$reload;
            reloadCallbacks.add(sdbf$dispatcher);
        } else {
            sdbf$visit(false);
        }
        sdbf$players.add(new WeakReference<>(owner));
    }

    private static synchronized void sdbf$reload() {
        sdbf$visit(true);
    }

    private static void sdbf$visit(boolean reload) {
        // Stable compaction preserves creation order without retaining dead players.
        int alive = 0;
        for (int i = 0; i < sdbf$players.size(); i++) {
            WeakReference<CallbackTemplate> ref = sdbf$players.get(i);
            CallbackTemplate owner = ref.get();
            if (owner == null) continue;
            if (reload) owner.lambda$new$0();
            if (alive != i) sdbf$players.set(alive, ref);
            alive++;
        }
        while (sdbf$players.size() > alive) sdbf$players.remove(sdbf$players.size() - 1);
    }
}
