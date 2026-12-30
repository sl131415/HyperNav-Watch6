// Fixed-height list rows must each fit one line on the 432x514 Redmi Watch 6 display.
// Use a conservative full-width character budget, preserving surrogate pairs.
function lines(text, budget) {
  const limit = typeof budget === 'number' && isFinite(budget) && budget > 0 ? Math.max(1, Math.floor(budget)) : 14;
  const result = [];
  const paragraphs = String(text || '').replace(/\r\n?/g, '\n').split('\n');
  for (let p = 0; p < paragraphs.length; p++) {
    let row = '';
    let count = 0;
    for (let i = 0; i < paragraphs[p].length; i++) {
      const code = paragraphs[p].charCodeAt(i);
      row += paragraphs[p][i];
      if (code >= 0xd800 && code <= 0xdbff && i + 1 < paragraphs[p].length) {
        const next = paragraphs[p].charCodeAt(i + 1);
        if (next >= 0xdc00 && next <= 0xdfff) row += paragraphs[p][++i];
      }
      if (++count === limit) { result.push(row); row = ''; count = 0; }
    }
    if (row || !paragraphs[p]) result.push(row || ' ');
  }
  return result;
}

function errorText(stage, data, code) {
  const errorCode = code !== undefined ? code : data && data.code;
  const detail = typeof data === 'string' ? data : data && (data.message || data.data);
  return stage + (errorCode !== undefined && errorCode !== null ? ' (' + errorCode + ')' : '') +
    (detail ? '\n' + String(detail).slice(0, 160) : '');
}

// Remove only exact duplicate guidance and Gaode's fixed status label; keep all other text.
function details(view) {
  if (!view.live) return view.rawText === view.instruction ? '' : view.rawText;
  const compact = value => String(value || '').replace(/\s/g, '');
  const instruction = compact(view.instruction);
  const distance = compact(view.distance);
  return String(view.rawText || '').split('\n').filter(line => {
    const value = compact(line);
    return value && value !== '高德导航中' && value !== '高德地图' &&
      value !== instruction && value !== instruction + distance && value !== distance + instruction;
  }).join('\n');
}

function themeFor(view) {
  const guidance = !!view.live || view.status === '演示 · 非真实导航';
  if (!guidance) {
    const warn = /过期|断开|不可用/.test(view.status || '');
    return warn
      ? { key: 'alert', accent: '#FF9F0A', badgeBg: '#3B2406', badgeBorder: '#7A4E10', cardBorder: '#5C3A0C', dot: '#FF9F0A' }
      : { key: 'idle', accent: '#64D2FF', badgeBg: '#122238', badgeBorder: '#23426B', cardBorder: '#2C2C2E', dot: '#30D158' };
  }
  if (view.alert || view.icon === 'transfer' || view.icon === 'exit') {
    return { key: 'alert', accent: '#FF9F0A', badgeBg: '#3B2406', badgeBorder: '#8E5A0E', cardBorder: '#8E5A0E', dot: '#FF9F0A' };
  }
  if (view.mode === 'metro' || view.mode === 'bus' || view.icon === 'metro' || view.icon === 'bus') {
    return { key: 'metro', accent: '#0A84FF', badgeBg: '#092242', badgeBorder: '#1D5599', cardBorder: '#1A3F6B', dot: '#0A84FF' };
  }
  if (view.mode === 'drive' || view.mode === 'taxi') {
    return { key: 'drive', accent: '#32ADE6', badgeBg: '#0B2636', badgeBorder: '#1E5B7B', cardBorder: '#1D4459', dot: '#32ADE6' };
  }
  return { key: 'walk', accent: '#30D158', badgeBg: '#0C2A18', badgeBorder: '#1E6138', cardBorder: '#1E462D', dot: '#30D158' };
}

function heroMetrics(view, settings) {
  const fontSize = (settings && settings.fontSize) || 34;
  const dist = String(view.distance || '').trim();
  const numMatch = dist.match(/^(\d+(?:\.\d+)?)\s*(公里|千米|米|站|km|m)$/i);
  let value = '';
  let unit = '';
  let valueSize = 58;
  if (numMatch) {
    value = numMatch[1];
    unit = numMatch[2];
    valueSize = value.length <= 3 ? 62 : value.length <= 5 ? 50 : 40;
  } else if (dist) {
    value = dist;
    unit = '';
    valueSize = dist.length <= 2 ? 48 : dist.length <= 4 ? 38 : 30;
  } else {
    value = view.instruction || '导航中';
    unit = '';
    valueSize = value.length <= 4 ? 38 : 30;
  }

  // Smart adaptive road/line typography to avoid awkward mid-word line breaks
  const primaryText = (view.road && view.instruction && view.road !== view.instruction)
    ? view.road
    : (view.instruction || navigationText(view) || '请查看原文');
  const primarySize = primaryText.length >= 14 ? Math.min(fontSize, 24)
    : primaryText.length >= 10 ? Math.min(fontSize, 26)
    : fontSize;
  const rowHeight = Math.ceil(primarySize * 1.38);
  const primaryLines = lines(primaryText, Math.max(4, Math.floor(348 / primarySize))).slice(0, 3);
  const primaryHeight = Math.min(92, Math.max(rowHeight, primaryLines.length * rowHeight));

  // Secondary subtle line (avoid duplicating actionLabel shown next to the badge)
  const actionLabel = numMatch
    ? (view.instruction || view.modeLabel || '导航')
    : (view.alert ? '重点提醒' : (view.modeLabel || '导航'));

  let subText = '';
  if (view.road && view.instruction && view.road !== view.instruction && view.instruction !== actionLabel) {
    subText = view.instruction;
  } else if (view.rawText) {
    const firstUseful = navigationText(view).split(/\r?\n/).find(line => {
      const s = line.trim();
      return s && s !== primaryText && s !== dist && s !== actionLabel && !/^(?:高德导航中|高德地图)$/.test(s);
    });
    if (firstUseful) subText = firstUseful.trim();
  }
  const subBudget = Math.floor(348 / 21);
  if (subText.length > subBudget) subText = subText.slice(0, subBudget - 1) + '…';

  return {
    value, unit, valueSize, actionLabel,
    primaryLines, primarySize, primaryRowHeight: rowHeight, primaryHeight,
    subText
  };
}

// A display-only projection: retain the packet's wording and original unit.
function layout(view) {
  const guidance = !!view.live || view.status === '演示 · 非真实导航';
  const distance = String(view.distance || '').trim();
  const parts = distance.match(/^(\d+(?:\.\d+)?)\s*(公里|千米|米|站|km|m)$/i);
  const value = parts ? parts[1] : distance.length <= 6 ? distance : '';
  const size = value.length <= 3 ? 72 : value.length <= 5 ? 52 : value.length <= 8 ? 32 : 24;
  let extra = details(view);
  const overflow = [];
  if (guidance && distance.length > 6 && !parts) overflow.push(distance);
  if (guidance && String(view.instruction || '').length > 16) overflow.push(view.instruction);
  for (const field of overflow) {
    if (extra.indexOf(field) < 0) extra = field + (extra ? '\n' + extra : '');
  }
  const hints = {
    '等待连接': '在手机上连接小米运动健康',
    '等待导航': '步行·骑行·驾车·地铁公交自动同步',
    '导航结束': '下一次出发时自动同步',
    '同步已暂停': '在手机上开启同步',
    '导航已过期': '等待手机更新导航',
    '连接已断开': '在手机上重新连接手表',
    '连接不可用': '在手机上重新连接手表',
    '通知读取不可用': '检查手机的通知使用权'
  };
  const theme = themeFor(view);
  return {
    guidance, header: guidance ? view.status : '腕上导航',
    statusColor: theme.accent,
    distanceValue: guidance ? value || '—' : '',
    distanceUnit: guidance ? parts ? parts[2] : distance && !value ? '查看原文' : '' : '',
    distanceSize: size, hint: hints[view.status] || '', details: extra
  };
}

// Preserve the notification's wording, including unrecognized directions and roads.
// Only remove the exact fixed app/status labels; never reconstruct a sentence.
function navigationText(view) {
  const raw = String(view.rawText || '').trim();
  if (!raw) return String(view.instruction || '').trim() || String(view.distance || '').trim();
  const content = raw.split(/\r?\n/).filter(line => {
    const label = line.trim();
    return label !== '高德地图' && label !== '高德导航中';
  }).join('\n').trim();
  return content || raw;
}

function navigationLayout(view, settings, warning) {
  const size = settings.fontSize;
  const rowHeight = Math.ceil(size * 1.4);
  let text = navigationText(view);
  if (warning) text += (text ? '\n' : '') + warning;
  const rows = lines(text, Math.floor(368 / size));
  const guidanceHeight = Math.min(200, 314 - settings.arrowSize - 26, rows.length * rowHeight);
  const contentHeight = settings.arrowSize + 26 + guidanceHeight;
  return { guidanceLines: rows, rowHeight, guidanceHeight, contentHeight,
    contentTop: (514 - contentHeight) / 2, arrowLeft: (368 - settings.arrowSize) / 2,
    guidanceTop: settings.arrowSize + 26 };
}

// All three screens share one type scale. Bigger settings scroll instead of
// squeezing controls or silently ignoring the user's chosen font size.
function typography(fontSize) {
  const labelSize = Math.round(fontSize * 0.8);
  const hintSize = Math.round(fontSize * 0.72);
  const auxiliarySize = Math.round(fontSize * 0.6);
  const titleHeight = Math.ceil(fontSize * 1.4);
  const labelHeight = Math.ceil(labelSize * 1.16);
  const hintHeight = Math.ceil(hintSize * 1.4);
  const auxiliaryHeight = Math.ceil(auxiliarySize * 1.25);
  const buttonHeight = Math.max(52, titleHeight);
  const fontSelectorHeight = Math.max(44, labelHeight + 12);
  return { labelSize, hintSize, auxiliarySize, titleHeight, labelHeight, hintHeight, auxiliaryHeight,
    buttonHeight, controlTop: labelHeight + 4, settingRowHeight: labelHeight + 4 + buttonHeight + 12,
    fontSelectorHeight, fontRowHeight: fontSelectorHeight + 12,
    footerHeight: auxiliaryHeight * 2 + 4, adjustSize: Math.round(fontSize * 1.15),
    fontChoiceHeight: labelHeight + titleHeight + 16 };
}

function restLayout(view, warning, settings) {
  const type = typography(settings ? settings.fontSize : 34);
  const hints = {
    '等待连接': ['请在手机上连接', '小米运动健康'],
    '等待导航': ['高德全模式自动拉起', '步行·骑行·驾车·地铁公交'],
    '导航结束': ['下一次出发时', '自动同步导航'],
    '同步已暂停': ['请在手机端', '开启导航同步'],
    '导航已过期': ['等待手机更新导航'],
    '连接已断开': ['请在手机上', '重新连接手表'],
    '连接不可用': ['请在手机上', '重新连接手表'],
    '通知读取不可用': ['请检查手机的', '通知使用权']
  };
  const hintLines = (hints[view.status] || []).reduce((all, text) => all.concat(lines(text, Math.floor(368 / type.hintSize))), []);
  const titleLines = lines(view.status, Math.floor(368 / (settings ? settings.fontSize : 34)));
  const restTitleHeight = titleLines.length * type.titleHeight;
  const hintTop = restTitleHeight + 12;
  const hintsHeight = hintLines.length * type.hintHeight;
  const text = [details(view), warning].filter(Boolean).join('\n');
  const rawLines = text ? lines(text, Math.floor(368 / type.hintSize)) : [];
  const detailsTop = restTitleHeight + (hintLines.length ? 12 + hintsHeight : 0) + (text ? 16 : 0);
  const detailsHeight = Math.min(110, Math.max(type.hintHeight, 314 - detailsTop), rawLines.length * type.hintHeight);
  const restHeight = detailsTop + detailsHeight;
  return { titleLines, restTitleHeight, hintTop, hintsHeight, hintLines, rawLines, hasDetails: !!text, detailsTop, detailsHeight, restHeight,
    restTop: (514 - restHeight) / 2 };
}

module.exports = { lines, errorText, details, layout, navigationText, navigationLayout, restLayout, typography, themeFor, heroMetrics };
