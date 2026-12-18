package io.github.ctyldsley.ddsod;

import android.service.quicksettings.Tile;
import android.service.quicksettings.TileService;
import java.io.BufferedReader;
import java.io.InputStreamReader;

/** Quick Settings tile that switches the overdrive hook on (mode 3) and off (mode 1). Needs root. */
public class OdTile extends TileService {
    private static String run(String... cmd) {
        try {
            Process p = Runtime.getRuntime().exec(cmd);
            BufferedReader r = new BufferedReader(new InputStreamReader(p.getInputStream()));
            String line = r.readLine();
            p.waitFor();
            return line == null ? "" : line.trim();
        } catch (Exception e) {
            return "";
        }
    }

    private static boolean isOn() {
        return "3".equals(run("getprop", "persist.ddsod.mode"));
    }

    private void show(boolean on) {
        Tile t = getQsTile();
        if (t == null) return;
        t.setState(on ? Tile.STATE_ACTIVE : Tile.STATE_INACTIVE);
        t.setLabel("Overdrive");
        t.setSubtitle(on ? "On" : "Off");
        t.updateTile();
    }

    @Override public void onStartListening() { show(isOn()); }

    @Override public void onClick() {
        final boolean on = !isOn();
        show(on);
        new Thread(() -> {
            run("su", "-c", "setprop persist.ddsod.mode " + (on ? "3" : "1"));
            getMainExecutor().execute(() -> show(isOn()));
        }).start();
    }
}
