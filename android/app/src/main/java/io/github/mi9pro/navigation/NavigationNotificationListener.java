package io.github.mi9pro.navigation;

import android.app.Notification;
import android.content.Context;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.os.SystemClock;
import android.service.notification.NotificationListenerService;
import android.service.notification.StatusBarNotification;
import android.view.View;
import android.view.ViewGroup;
import android.widget.FrameLayout;
import android.widget.RemoteViews;
import android.widget.TextView;
import org.json.JSONArray;
import org.json.JSONObject;
import java.io.FileDescriptor;
import java.io.PrintWriter;
import java.util.ArrayList;
import java.util.Iterator;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.regex.Pattern;

public final class NavigationNotificationListener extends NotificationListenerService {
    private static final long GRACE_WITH_AMAP_MS = 15000;
    private static final long GRACE_EMPTY_MS = 8000;
    private static NavigationNotificationListener instance;
    private final Handler handler = new Handler(Looper.getMainLooper());
    private boolean connected;
    private NavigationParser.Result lastActiveResult;
    private long lastActiveSeenAt;
    private WearBridge bridge() { return ((NavigationApp) getApplication()).bridge(); }
    private final Runnable poll = this::refresh;
    private final Runnable refreshTask = this::refresh;

    static void requestRefresh() {
        if (instance == null) return;
        instance.handler.removeCallbacks(instance.refreshTask);
        instance.handler.post(instance.refreshTask);
    }

    @Override public void onListenerConnected() {
        instance = this;
        connected = true;
        bridge().listenerConnected = true;
        NavigationSyncService.start(this);
        handler.removeCallbacks(poll);
        handler.post(poll);
    }

    @Override public void onNotificationPosted(StatusBarNotification sbn) { changed(sbn); }
    @Override public void onNotificationRemoved(StatusBarNotification sbn) { changed(sbn); }

    private void changed(StatusBarNotification sbn) {
        if (sbn == null || !NavigationParser.AMAP_PACKAGE.equals(sbn.getPackageName()) || !bridge().enabled()) return;
        // Coalesce remove+repost bursts and reread the active set instead of ending another route.
        handler.removeCallbacks(refreshTask);
        handler.postDelayed(refreshTask, 350);
    }

    private void refresh() {
        handler.removeCallbacks(poll);
        handler.removeCallbacks(refreshTask);
        if (!connected || !bridge().enabled()) return;
        try {
            List<NavigationParser.Result> activeResults = new ArrayList<>();
            List<Long> activeTimes = new ArrayList<>();
            NavigationParser.Result endedResult = null;
            String lastRaw = "";
            long rawTime = Long.MIN_VALUE;
            int count = 0, readable = 0;
            StatusBarNotification[] active = getActiveNotifications();
            if (active == null) {
                bridge().unavailable("暂时无法读取通知");
                return;
            }
            for (StatusBarNotification sbn : active) {
                if (!NavigationParser.AMAP_PACKAGE.equals(sbn.getPackageName())) continue;
                count++;
                Notification notification = sbn.getNotification();
                if ((notification.flags & Notification.FLAG_GROUP_SUMMARY) != 0) continue;
                String[] fields = fields(this, notification);
                if (fields.length > 0) readable++;
                if (sbn.getPostTime() >= rawTime) {
                    lastRaw = NavigationParser.clip(String.join("\n", fields), 1000);
                    rawTime = sbn.getPostTime();
                }
                NavigationParser.Result result = NavigationParser.parseWithNow(
                        sbn.getPackageName(), sbn.isOngoing(), System.currentTimeMillis(), fields);
                if (result == null) continue;
                if ("ended".equals(result.status)) {
                    endedResult = result;
                } else if ("active".equals(result.status)) {
                    activeResults.add(result);
                    activeTimes.add(sbn.getPostTime());
                }
            }

            long elapsed = SystemClock.elapsedRealtime();
            NavigationParser.Result best = null;
            if (!activeResults.isEmpty()) {
                // Prefer newest concrete (non-backgroundHeartbeat) instruction, then merge complementary ETA/road.
                int pick = -1;
                long newestConcrete = Long.MIN_VALUE;
                long newestAny = Long.MIN_VALUE;
                int anyPick = 0;
                for (int i = 0; i < activeResults.size(); i++) {
                    NavigationParser.Result r = activeResults.get(i);
                    long t = activeTimes.get(i);
                    if (t >= newestAny) { newestAny = t; anyPick = i; }
                    if (!r.backgroundHeartbeat && t >= newestConcrete) { newestConcrete = t; pick = i; }
                }
                best = activeResults.get(pick >= 0 ? pick : anyPick);
                for (int i = 0; i < activeResults.size(); i++) {
                    if (i != (pick >= 0 ? pick : anyPick)) {
                        best = NavigationParser.merge(best, activeResults.get(i));
                    }
                }
                if (best.backgroundHeartbeat && lastActiveResult != null) {
                    // Amap went to background leaving only a keep-alive notification: keep last real cue + newest ETA.
                    best = NavigationParser.merge(lastActiveResult, best);
                } else {
                    lastActiveResult = best;
                }
                lastActiveSeenAt = elapsed;
            } else if (endedResult != null) {
                lastActiveResult = null;
                lastActiveSeenAt = 0;
                best = endedResult;
            } else if (lastActiveResult != null) {
                long gap = elapsed - lastActiveSeenAt;
                long grace = count > 0 ? GRACE_WITH_AMAP_MS : GRACE_EMPTY_MS;
                if (gap >= 0 && gap < grace) {
                    // Grace window during app switching / notification rebuild: prevent flashing idle.
                    best = lastActiveResult;
                } else {
                    lastActiveResult = null;
                    lastActiveSeenAt = 0;
                }
            }

            bridge().lastAmapText = lastRaw.isEmpty() ? "没有可读取的高德通知文字" : lastRaw;
            bridge().notificationChecked(count, readable, best);
            bridge().updateFromNotifications(best);
        } catch (SecurityException | IllegalStateException error) {
            bridge().unavailable("通知读取不可用，请检查通知使用权");
        } finally {
            if (connected && bridge().enabled()) handler.postDelayed(poll, bridge().pollIntervalMs());
        }
    }

    private static final Pattern READABLE_FOCUS_TEXT = Pattern.compile("[\\u4e00-\\u9fff]|\\d+\\s*(?:米|公里|千米|站|分钟|分|小时|km|m)|\\d{1,2}:\\d{2}");

    static String[] fields(Notification notification) {
        return fields(null, notification);
    }

    static String[] fields(Context context, Notification notification) {
        Bundle extras = notification.extras;
        List<String> fields = new ArrayList<>();
        if (extras != null) {
            for (String key : new String[] { Notification.EXTRA_TITLE, Notification.EXTRA_TITLE_BIG,
                    Notification.EXTRA_TEXT, Notification.EXTRA_BIG_TEXT,
                    Notification.EXTRA_SUB_TEXT, Notification.EXTRA_INFO_TEXT,
                    Notification.EXTRA_SUMMARY_TEXT }) {
                CharSequence value = extras.getCharSequence(key);
                if (value != null && value.length() > 0) fields.add(value.toString());
            }
            CharSequence[] lines = extras.getCharSequenceArray(Notification.EXTRA_TEXT_LINES);
            if (lines != null) for (CharSequence line : lines) if (line != null) fields.add(line.toString());
            // HyperOS focus notification / Live island / custom miui.focus* extras (including nested Bundles)
            Set<String> focusSeen = new LinkedHashSet<>();
            for (String key : extras.keySet()) {
                if (key == null) continue;
                String lower = key.toLowerCase(Locale.ROOT);
                if (!lower.contains("focus") && !lower.contains("island") && !lower.contains("amap") && !lower.contains("navi")) continue;
                Object val = extras.get(key);
                if (val instanceof Bundle) {
                    walkBundle((Bundle) val, focusSeen, 0);
                } else if (val != null) {
                    collectFocusTexts(val.toString(), focusSeen);
                }
            }
            fields.addAll(focusSeen);
        }
        if (notification.tickerText != null) fields.add(notification.tickerText.toString());
        if (context != null) {
            extractRemoteViewsTexts(context, notification, fields);
        }
        return fields.toArray(new String[0]);
    }

    private static void walkBundle(Bundle bundle, Set<String> out, int depth) {
        if (bundle == null || depth > 4 || out.size() >= 32) return;
        for (String key : bundle.keySet()) {
            if (key == null) continue;
            String lower = key.toLowerCase(Locale.ROOT);
            if (lower.contains("color") || lower.contains("icon") || lower.contains("pic") || lower.contains("url")) continue;
            Object val = bundle.get(key);
            if (val instanceof Bundle) {
                walkBundle((Bundle) val, out, depth + 1);
            } else if (val instanceof CharSequence) {
                String s = val.toString().trim();
                if (s.startsWith("{") || s.startsWith("[")) collectFocusTexts(s, out);
                else addReadable(s, out);
            } else if (val instanceof String) {
                collectFocusTexts((String) val, out);
            }
        }
    }

    private static void extractRemoteViewsTexts(Context context, Notification notification, List<String> out) {
        Set<String> rvSeen = new LinkedHashSet<>();
        RemoteViews[] views = new RemoteViews[] {
            notification.bigContentView,
            notification.contentView,
            notification.headsUpContentView
        };
        for (RemoteViews rv : views) {
            if (rv == null || rvSeen.size() >= 32) continue;
            try {
                FrameLayout dummy = new FrameLayout(context);
                View inflated = rv.apply(context, dummy);
                walkViewTree(inflated, rvSeen);
            } catch (Throwable ignored) { /* Custom manufacturer layouts may fail outside SystemUI; ignore safely. */ }
        }
        out.addAll(rvSeen);
    }

    private static void walkViewTree(View view, Set<String> out) {
        if (view == null || out.size() >= 32) return;
        if (view instanceof TextView) {
            CharSequence text = ((TextView) view).getText();
            if (text != null) addReadable(text.toString(), out);
        } else if (view instanceof ViewGroup) {
            ViewGroup group = (ViewGroup) view;
            for (int i = 0; i < group.getChildCount(); i++) {
                walkViewTree(group.getChildAt(i), out);
            }
        }
    }

    private static void collectFocusTexts(String rawJson, Set<String> out) {
        if (rawJson == null || rawJson.length() > 16384 || out.size() >= 32) return;
        String trimmed = rawJson.trim();
        if (!trimmed.startsWith("{") && !trimmed.startsWith("[")) {
            addReadable(trimmed, out);
            return;
        }
        try {
            Object parsed = trimmed.startsWith("{") ? new JSONObject(trimmed) : new JSONArray(trimmed);
            walkFocusNode(parsed, out, 0);
        } catch (Exception ignored) { /* Non-JSON or malformed HyperOS extra is safely ignored. */ }
    }

    private static void walkFocusNode(Object node, Set<String> out, int depth) {
        if (node == null || depth > 8 || out.size() >= 32) return;
        if (node instanceof JSONObject) {
            JSONObject obj = (JSONObject) node;
            Iterator<String> keys = obj.keys();
            while (keys.hasNext()) {
                String k = keys.next();
                String lk = k.toLowerCase(Locale.ROOT);
                if (lk.contains("color") || lk.contains("icon") || lk.contains("pic")
                        || lk.contains("action") || lk.contains("url")) continue;
                walkFocusNode(obj.opt(k), out, depth + 1);
            }
        } else if (node instanceof JSONArray) {
            JSONArray arr = (JSONArray) node;
            for (int i = 0; i < Math.min(arr.length(), 24); i++) {
                walkFocusNode(arr.opt(i), out, depth + 1);
            }
        } else if (node instanceof String) {
            addReadable((String) node, out);
        }
    }

    private static void addReadable(String raw, Set<String> out) {
        if (raw == null || out.size() >= 32) return;
        String s = raw.trim();
        if (s.isEmpty() || s.length() > 120) return;
        if (s.startsWith("http://") || s.startsWith("https://") || s.startsWith("amapuri://")
                || s.startsWith("androidamap://") || s.startsWith("#")) return;
        if (!READABLE_FOCUS_TEXT.matcher(s).find()) return;
        out.add(s);
    }

    @Override public void onListenerDisconnected() { disconnect(); }
    @Override protected void dump(FileDescriptor fd, PrintWriter writer, String[] args) { bridge().dump(writer); }
    @Override public void onDestroy() { disconnect(); super.onDestroy(); }
    private void disconnect() {
        if (instance == this) instance = null;
        connected = false;
        lastActiveResult = null;
        lastActiveSeenAt = 0;
        handler.removeCallbacksAndMessages(null);
        bridge().listenerConnected = false;
        bridge().unavailable("通知监听已断开");
    }
}
