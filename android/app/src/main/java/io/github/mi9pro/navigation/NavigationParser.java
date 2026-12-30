package io.github.mi9pro.navigation;

import java.util.LinkedHashSet;
import java.util.Locale;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Pure text heuristics covering walk, ride, drive, taxi, metro, bus, transfer and exit alerts. */
public final class NavigationParser {
    public static final String AMAP_PACKAGE = "com.autonavi.minimap";
    private static final Pattern END = Pattern.compile("导航(?:已)?结束|结束导航|行程(?:已)?结束|已到达目的地|已到达终点|本次导航已完成");
    private static final Pattern PROMO = Pattern.compile("优惠券|领券|立减|红包|签到|抽奖|金币|会员|特惠|限时|拼团|广告|活动|周边推荐|订单评价|发票|退款");
    private static final Pattern STRONG_ACTIVE = Pattern.compile(
        "高德导航中|正在导航|步行导航|骑行导航|驾车导航|公交导航|地铁导航|公交出行中|地铁出行中|实时公交|实时地铁|打车行程中|行程进行中"
    );
    private static final Pattern NAV = Pattern.compile(
        "导航|直行|左转|右转|掉头|调头|行驶|步行|骑行|沿.{1,20}(?:路|街)|进入.{1,20}(?:路|街)"
        + "|地铁|号线|轻轨|公交|换乘|下车|上车|进站|出站|站后|下一站|乘车|打车|驾车|高速|车道|剩余|到达|距离|前方|开往|方向"
    );
    private static final Pattern TRANSIT_KEYWORD = Pattern.compile("地铁|号线|轻轨|有轨电车|公交|公汽|BRT|\\d+路(?:公交|车|快线|夜班)?");
    private static final Pattern TRANSIT_ACTION = Pattern.compile("换乘|下车|上车|进站|出站|下一站|即将到站|即将到达|站后|还剩\\s*\\d+\\s*站|剩余\\s*\\d+\\s*站|\\d+\\s*站|开往|方向|约?\\s*\\d+\\s*分钟|距离");
    private static final Pattern TRIP_WORD = Pattern.compile("导航|行驶|步行|骑行|驾车|打车|快车|专车|出租车|地铁|号线|公交|轻轨|换乘|下车|出站");
    private static final Pattern TRIP_PROGRESS = Pattern.compile("剩余\\s*\\d+|约\\s*\\d+\\s*分钟|预计\\s*\\d{1,2}:\\d{2}|距终点|到达目的地|还剩\\s*\\d+\\s*站");
    private static final Pattern TURN = Pattern.compile("左前方|右前方|左后方|右后方|向左转|向右转|左转|右转|掉头|调头|直行|靠左|靠右|进入环岛|驶出环岛");
    private static final Pattern DISTANCE = Pattern.compile("(\\d+(?:\\.\\d+)?)[\\s]*(公里|千米|米|km|m)(?![a-z])", Pattern.CASE_INSENSITIVE);
    private static final Pattern STATION_COUNT = Pattern.compile("(?:还剩|剩余|再过|经过|共|约)?\\s*(\\d+)\\s*站(?:后|下车|换乘|到达)?");
    private static final Pattern TRANSFER_PAT = Pattern.compile("换乘(?:[^，,。\n]{1,18})?");
    private static final Pattern EXIT_PAT = Pattern.compile("即将(?:到达|到站)|准备下车|请下车|到站下车|站下车|出站口|从.{0,18}(?:号)?口出站|出站");
    private static final Pattern ALERT_WORDS = Pattern.compile("即将到站|即将到达|准备下车|请下车|请准备下车|换乘|出站|到达");
    private static final Pattern ROAD_PAT = Pattern.compile("(?:进入|驶入|沿)\\s*([\\u4e00-\\u9fffA-Za-z0-9·-]{2,20}(?:路|街|大道|巷|桥|高速|环线|隧道|胡同|东路|西路|南路|北路))");
    private static final Pattern LINE_DIR_PAT = Pattern.compile("((?:地铁\\s*)?\\d+号线|[A-Za-z]?\\d+路|轻轨\\d+号线)(?:\\s*[·•—-]?\\s*(?:开往|往)\\s*([\\u4e00-\\u9fffA-Za-z0-9]{2,14}))?");
    private static final Pattern STOP_OFF_PAT = Pattern.compile("([\\u4e00-\\u9fffA-Za-z0-9]{2,14}(?:站|广场|路|桥|门|园|中心|机场|东|西|南|北)?)\\s*[，,。 ]*(?:请准备|准备|请|即将)?(?:下车|换乘)");
    private static final Pattern ETA_DIST_PAT = Pattern.compile("(?:剩余|距终点|全程剩)\\s*(\\d+(?:\\.\\d+)?)\\s*(公里|千米|米|km|m)", Pattern.CASE_INSENSITIVE);
    private static final Pattern ETA_MIN_PAT = Pattern.compile("(?:约|剩余|预计还需|还需)\\s*(\\d+)\\s*分钟");
    private static final Pattern ETA_CLOCK_PAT = Pattern.compile("(?:预计)?\\s*(\\d{1,2}:\\d{2})\\s*(?:到达|抵达)");
    private static final Pattern LABEL_FILTER = Pattern.compile("^(?:高德地图|高德导航中|高德出行)$");

    public static final class Result {
        public final String status, title, rawText, maneuver, instruction, distance;
        public final String mode, road, eta;
        public final boolean alert;

        public Result(String status, String title, String rawText, String maneuver, String instruction, String distance) {
            this(status, title, rawText, maneuver, instruction, distance, "nav", "", "", false);
        }

        public Result(String status, String title, String rawText, String maneuver, String instruction, String distance,
                      String mode, String road, String eta, boolean alert) {
            this.status = status;
            this.title = clip(title, 80);
            this.rawText = clip(rawText, 480);
            this.maneuver = maneuver;
            this.instruction = clip(instruction, 48);
            this.distance = distance;
            this.mode = (mode == null || mode.isEmpty()) ? "nav" : mode;
            this.road = road == null ? "" : clip(road, 64);
            this.eta = eta == null ? "" : clip(eta, 48);
            this.alert = alert;
        }

        public String fingerprint() {
            return status + '\n' + title + '\n' + rawText + '\n' + mode + '\n' + road + '\n' + eta + '\n' + alert;
        }
    }

    public static Result parse(String packageName, boolean ongoing, String... fields) {
        if (!AMAP_PACKAGE.equals(packageName)) return null;
        Set<String> unique = new LinkedHashSet<>();
        for (String field : fields) {
            if (field != null && !field.trim().isEmpty()) {
                unique.add(field.trim().replaceAll("[\\t ]+", " "));
            }
        }
        if (unique.isEmpty()) return null;
        String text = String.join("\n", unique);
        String title = unique.iterator().next();

        if (END.matcher(text).find()) {
            return new Result("ended", title, text, "arrive", "导航已结束", "", detectMode(text), "", "", false);
        }

        boolean strongActive = STRONG_ACTIVE.matcher(text).find();
        if (PROMO.matcher(text).find() && !strongActive) return null;

        Matcher turn = TURN.matcher(text);
        boolean hasTurn = turn.find();
        boolean hasTransit = TRANSIT_KEYWORD.matcher(text).find() && TRANSIT_ACTION.matcher(text).find();
        boolean hasExit = EXIT_PAT.matcher(text).find();
        boolean hasProgress = TRIP_WORD.matcher(text).find() && TRIP_PROGRESS.matcher(text).find();
        boolean accepted = (ongoing && NAV.matcher(text).find())
                || (hasTurn && DISTANCE.matcher(text).find())
                || strongActive
                || hasTransit
                || hasProgress
                || hasExit;
        if (!accepted) return null;

        String mode = detectMode(text);
        boolean hasTransfer = TRANSFER_PAT.matcher(text).find();

        String instruction;
        String maneuver;
        String distance = "";

        if (hasTurn) {
            instruction = turn.group();
            maneuver = maneuver(instruction);
            String before = text.substring(Math.max(0, turn.start() - 28), turn.start());
            Matcher near = Pattern.compile("(?:前方|还有|再)?\\s*(\\d+(?:\\.\\d+)?)\\s*(公里|千米|米|km|m)\\s*(?:后|处)?[，,：: ]*$", Pattern.CASE_INSENSITIVE).matcher(before);
            if (near.find() && !before.substring(0, near.start()).matches("(?s).*剩余\\s*$")) {
                distance = near.group(1) + " " + near.group(2).toLowerCase(Locale.ROOT);
            }
            if (distance.isEmpty()) {
                Matcher after = Pattern.compile("^[ \\t]*(\\d+(?:\\.\\d+)?)[ \\t]*(公里|千米|米|km|m)(?![a-z])", Pattern.CASE_INSENSITIVE)
                    .matcher(text.substring(turn.end()));
                if (after.find()) distance = after.group(1) + " " + after.group(2).toLowerCase(Locale.ROOT);
            }
        } else if (hasTransfer) {
            maneuver = "transfer";
            Matcher tm = TRANSFER_PAT.matcher(text);
            tm.find();
            instruction = tm.group().trim();
        } else if (hasExit) {
            maneuver = "exit";
            instruction = text.contains("出站") ? "请准备出站" : "即将到站下车";
        } else if ("metro".equals(mode)) {
            maneuver = "metro";
            instruction = "地铁出行中";
        } else if ("bus".equals(mode)) {
            maneuver = "bus";
            instruction = "公交出行中";
        } else {
            maneuver = "unknown";
            instruction = "请查看导航原文";
        }

        // Transit station count or status fallback for main Hero display
        if (distance.isEmpty() && ("metro".equals(mode) || "bus".equals(mode) || hasTransfer || hasExit)) {
            Matcher st = STATION_COUNT.matcher(text);
            if (st.find()) {
                distance = st.group(1) + " 站";
            } else if (hasExit && (text.contains("即将到站") || text.contains("即将到达") || text.contains("请下车") || text.contains("准备下车"))) {
                distance = "即将到站";
            } else if (hasTransfer) {
                distance = "换乘";
            } else if (text.contains("出站")) {
                distance = "出站";
            }
        }

        String road = extractRoad(text, mode, hasExit, hasTransfer);
        String eta = extractEta(text);
        boolean alert = isAlert(text, distance, maneuver);

        return new Result("active", title, text, maneuver, instruction, distance, mode, road, eta, alert);
    }

    private static String detectMode(String text) {
        if (Pattern.compile("地铁|号线|轻轨|有轨电车").matcher(text).find()) return "metro";
        if (Pattern.compile("公交|公汽|BRT|\\d+路").matcher(text).find()) return "bus";
        if (Pattern.compile("打车|快车|专车|出租车|网约车|顺风车|司机").matcher(text).find()) return "taxi";
        if (Pattern.compile("骑行|自行车|电动车|电瓶车").matcher(text).find()) return "ride";
        if (Pattern.compile("驾车|高速|车道|限速|红绿灯").matcher(text).find()) return "drive";
        if (Pattern.compile("步行|走路|人行道|天桥|过街").matcher(text).find()) return "walk";
        return "nav";
    }

    private static String extractRoad(String text, String mode, boolean hasExit, boolean hasTransfer) {
        if ("metro".equals(mode) || "bus".equals(mode) || hasExit || hasTransfer) {
            Matcher stop = STOP_OFF_PAT.matcher(text);
            if ((hasExit || hasTransfer) && stop.find()) {
                String prefix = stop.group(1).replaceAll("^(?:即将到达|即将到站|到达|请在|在|至|到|于|将于)", "").trim();
                if (prefix.length() >= 2 && !LABEL_FILTER.matcher(prefix).matches()) {
                    return prefix + (hasTransfer ? " 换乘" : " 下车");
                }
            }
            Matcher line = LINE_DIR_PAT.matcher(text);
            if (line.find()) {
                String l = line.group(1).trim();
                String dir = line.group(2);
                return (dir != null && !dir.trim().isEmpty()) ? l + " · 往" + dir.trim() : l;
            }
        }
        Matcher r = ROAD_PAT.matcher(text);
        if (r.find()) return r.group(1).trim();
        return "";
    }

    private static String extractEta(String text) {
        String distPart = "";
        String timePart = "";
        Matcher dm = ETA_DIST_PAT.matcher(text);
        if (dm.find()) distPart = "剩 " + dm.group(1) + " " + dm.group(2).toLowerCase(Locale.ROOT);
        Matcher mm = ETA_MIN_PAT.matcher(text);
        if (mm.find()) timePart = "约 " + mm.group(1) + " 分钟";
        Matcher cm = ETA_CLOCK_PAT.matcher(text);
        String clockPart = cm.find() ? cm.group(1) + " 到达" : "";

        StringBuilder sb = new StringBuilder();
        if (!distPart.isEmpty()) sb.append(distPart);
        if (!timePart.isEmpty()) {
            if (sb.length() > 0) sb.append(" · ");
            sb.append(timePart);
        } else if (!clockPart.isEmpty()) {
            if (sb.length() > 0) sb.append(" · ");
            sb.append(clockPart);
        }
        return sb.toString();
    }

    private static boolean isAlert(String text, String distance, String maneuver) {
        if ("transfer".equals(maneuver) || "exit".equals(maneuver) || "arrive".equals(maneuver)) return true;
        if (ALERT_WORDS.matcher(text).find()) return true;
        if (distance.equals("1 站") || distance.equals("即将到站") || distance.equals("换乘") || distance.equals("出站")) return true;
        Matcher m = Pattern.compile("^(\\d+(?:\\.\\d+)?)\\s*(米|m)$", Pattern.CASE_INSENSITIVE).matcher(distance);
        if (m.matches()) {
            try {
                if (Double.parseDouble(m.group(1)) <= 50.0) return true;
            } catch (NumberFormatException ignored) {}
        }
        return false;
    }

    private static String maneuver(String text) {
        if (text.contains("掉头") || text.contains("调头")) return "uturn";
        if (text.contains("环岛")) return "roundabout";
        if (text.contains("左前") || text.contains("靠左")) return "slight_left";
        if (text.contains("右前") || text.contains("靠右")) return "slight_right";
        if (text.contains("左后")) return "sharp_left";
        if (text.contains("右后")) return "sharp_right";
        if (text.contains("左")) return "left";
        if (text.contains("右")) return "right";
        if (text.contains("直行")) return "straight";
        return "unknown";
    }

    public static String clip(String value, int limit) {
        if (value == null) return "";
        if (value.length() <= limit) return value;
        int end = limit - 1;
        if (Character.isHighSurrogate(value.charAt(end - 1))) end--;
        return value.substring(0, end) + "…";
    }
}
