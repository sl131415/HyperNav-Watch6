package io.github.mi9pro.navigation;

import android.app.Notification;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.service.notification.NotificationListenerService;
import android.service.notification.StatusBarNotification;
import org.json.JSONArray;
import org.json.JSONObject;
import java.util.ArrayList;
import java.util.Iterator;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;
import java.util.regex.Pattern;
import java.io.FileDescriptor;
import java.io.PrintWriter;

public final class NavigationNotificationListener extends NotificationListenerService {
    private static NavigationNotificationListener instance;
    private final Handler handler = new Handler(Looper.getMainLooper());
    private boolean connected;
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
            NavigationParser.Result best = null;
            long newest = Long.MIN_VALUE;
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
                String[] fields = fields(notification);
                if (fields.length > 0) readable++;
                if (sbn.getPostTime() >= rawTime) {
                    lastRaw = NavigationParser.clip(String.join("\n", fields), 1000);
                    rawTime = sbn.getPostTime();
                }
                NavigationParser.Result result = NavigationParser.parse(sbn.getPackageName(), sbn.isOngoing(), fields);
                if (result != null && sbn.getPostTime() >= newest) {
                    best = result;
                    newest = sbn.getPostTime();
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

    private static final Pattern READABLE_FOCUS_TEXT = Pattern.compile("[\\u4e00-\\u9fff]|\\d+\\s*(?:米|公里|千米|站|分钟|km|m)");

    static String[] fields(Notification notification) {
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
            // HyperOS focus notification / Live island payload (e.g. Amap metro & ride alerts)
            Object focus = extras.get("miui.focus.param");
            if (focus != null) collectFocusTexts(focus.toString(), fields);
        }
        if (notification.tickerText != null) fields.add(notification.tickerText.toString());
        return fields.toArray(new String[0]);
    }

    private static void collectFocusTexts(String rawJson, List<String> out) {
        if (rawJson == null || rawJson.length() > 16384) return;
        String trimmed = rawJson.trim();
        if (!trimmed.startsWith("{") && !trimmed.startsWith("[")) return;
        Set<String> seen = new LinkedHashSet<>();
        try {
            Object parsed = trimmed.startsWith("{") ? new JSONObject(trimmed) : new JSONArray(trimmed);
            walkFocusNode(parsed, seen, 0);
            out.addAll(seen);
        } catch (Exception ignored) { /* Non-JSON or malformed HyperOS extra is safely ignored. */ }
    }

    private static void walkFocusNode(Object node, Set<String> out, int depth) {
        if (node == null || depth > 8 || out.size() >= 24) return;
        if (node instanceof JSONObject) {
            JSONObject obj = (JSONObject) node;
            Iterator<String> keys = obj.keys();
            while (keys.hasNext()) {
                String k = keys.next();
                if (k.toLowerCase(java.util.Locale.ROOT).contains("color")
                        || k.toLowerCase(java.util.Locale.ROOT).contains("icon")
                        || k.toLowerCase(java.util.Locale.ROOT).contains("pic")
                        || k.toLowerCase(java.util.Locale.ROOT).contains("action")
                        || k.toLowerCase(java.util.Locale.ROOT).contains("url")) continue;
                walkFocusNode(obj.opt(k), out, depth + 1);
            }
        } else if (node instanceof JSONArray) {
            JSONArray arr = (JSONArray) node;
            for (int i = 0; i < Math.min(arr.length(), 24); i++) {
                walkFocusNode(arr.opt(i), out, depth + 1);
            }
        } else if (node instanceof String) {
            String s = ((String) node).trim();
            if (s.isEmpty() || s.length() > 120) return;
            if (s.startsWith("http://") || s.startsWith("https://") || s.startsWith("amapuri://")
                    || s.startsWith("androidamap://") || s.startsWith("#")) return;
            if (!READABLE_FOCUS_TEXT.matcher(s).find()) return;
            out.add(s);
        }
    }

    @Override public void onListenerDisconnected() { disconnect(); }
    @Override protected void dump(FileDescriptor fd, PrintWriter writer, String[] args) { bridge().dump(writer); }
    @Override public void onDestroy() { disconnect(); super.onDestroy(); }
    private void disconnect() {
        if (instance == this) instance = null;
        connected = false;
        handler.removeCallbacksAndMessages(null);
        bridge().listenerConnected = false;
        bridge().unavailable("通知监听已断开");
    }
}
