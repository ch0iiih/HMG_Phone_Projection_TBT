package hmgapi.mods.projection;

import android.provider.Settings;
import hmgapi.hook.LoadedApp;
import hmgapi.hook.MethodHook;
import hmgapi.hook.ModContext;

/** Guard the last Binder boundary, including callers that bypass NavigationCluster. */
final class TbtTransportHook extends MethodHook {
    private static final String TURN_LEASE = "hmgapi_lx2pe_carplay_turn_until";
    private final ModContext mod;
    private final LoadedApp app;
    private final boolean stock;
    private final ProjectionBar.Sender gaugeSender;
    private final ThreadLocal<Param> suppressed = new ThreadLocal<Param>();
    private boolean leaseReadFailed;

    TbtTransportHook(ModContext mod, LoadedApp app, ProjectionBar.Sender gaugeSender) {
        this.mod = mod;
        this.app = app;
        this.stock = "com.mnsoft.navi".equals(app.packageName);
        this.gaugeSender = gaugeSender;
    }

    static boolean suppress(boolean stock, Object[] args, long until, long now) {
        return stock && args != null && args.length == 9 && Integer.valueOf(8).equals(args[0])
                && until > now && until - now <= 2500;
    }

    @Override protected void beforeHookedMethod(Param p) {
        if (stock && p.args != null && p.args.length == 9 && Integer.valueOf(8).equals(p.args[0])) {
            try {
                long until = Settings.Global.getLong(app.context.getContentResolver(), TURN_LEASE, 0);
                if (suppress(true, p.args, until, System.currentTimeMillis())) {
                    suppressed.set(p);
                    p.setResult(null);
                    return;
                }
            } catch (RuntimeException error) {
                if (!leaseReadFailed) mod.error("Final TBT lease read", error);
                leaseReadFailed = true;
            }
        }
        mod.log("TBT transport app=" + app.packageName + " args=" + java.util.Arrays.toString(p.args));
    }

    @Override protected void afterHookedMethod(Param p) {
        if (suppressed.get() == p) {
            suppressed.remove();
            AaInputTrace.record(app.context, "stock_clear_suppressed", p.args);
            return; // A skipped call must not be journalled as a completed Binder write.
        }
        AaInputTrace.output(app.context, p.args, p.getThrowable());
        if (!stock && p.getThrowable() == null) {
            int level = ProjectionBar.fromTbt(p.args);
            if (ProjectionBar.send(app.context, gaugeSender, level, ProjectionBar.tollFromTbt(p.args),
                    android.os.SystemClock.elapsedRealtime()))
                AaInputTrace.record(app.context, "gauge_publish", new Object[]{level});
        }
        if (p.getThrowable() != null) mod.error("TBT transport", p.getThrowable());
    }
}
