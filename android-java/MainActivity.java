package com.kolyuchka.game;

import android.os.Build;
import android.content.Context;
import android.os.Bundle;
import android.os.VibrationEffect;
import android.os.Vibrator;
import android.webkit.JavascriptInterface;
import android.view.WindowManager;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;
import androidx.core.view.WindowInsetsControllerCompat;
import android.webkit.ValueCallback;
import androidx.activity.OnBackPressedCallback;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        if (Build.VERSION.SDK_INT >= 28) {
            getWindow().getAttributes().layoutInDisplayCutoutMode =
                WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
        }
        hideBars();
        /* «назад» и жест «назад»: спрашиваем игру. Она возвращает 1 (сама обработала) или 2 (можно закрыть) */
        getOnBackPressedDispatcher().addCallback(this, new OnBackPressedCallback(true) {
            @Override
            public void handleOnBackPressed() {
                try {
                    getBridge().getWebView().evaluateJavascript(
                        "(function(){try{return window.__backJS?window.__backJS():2}catch(e){return 2}})()",
                        new ValueCallback<String>() {
                            @Override
                            public void onReceiveValue(String v) {
                                if (v != null && v.trim().equals("1")) return;
                                finish();
                            }
                        });
                } catch (Exception e) { finish(); }
            }
        });
        try {
            final Vibrator vb = (Vibrator) getSystemService(Context.VIBRATOR_SERVICE);
            getBridge().getWebView().addJavascriptInterface(new Object() {
                @JavascriptInterface
                public boolean has() { return vb != null && vb.hasVibrator(); }
                @JavascriptInterface
                public void v(String csv) {
                    try {
                        if (vb == null) return;
                        String[] a = csv.split(",");
                        long[] p = new long[a.length + 1];
                        p[0] = 0;
                        for (int i = 0; i < a.length; i++) p[i + 1] = Math.max(1L, Long.parseLong(a[i].trim()));
                        if (Build.VERSION.SDK_INT >= 26) vb.vibrate(VibrationEffect.createWaveform(p, -1));
                        else vb.vibrate(p, -1);
                    } catch (Exception e) { }
                }
            }, "KolVib");
        } catch (Exception e) { }
    }

    @Override
    public void onWindowFocusChanged(boolean hasFocus) {
        super.onWindowFocusChanged(hasFocus);
        if (hasFocus) hideBars();
    }

    private void hideBars() {
        WindowCompat.setDecorFitsSystemWindows(getWindow(), false);
        WindowInsetsControllerCompat c = WindowCompat.getInsetsController(getWindow(), getWindow().getDecorView());
        if (c != null) {
            c.hide(WindowInsetsCompat.Type.systemBars());
            c.setSystemBarsBehavior(WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
        }
    }
}
