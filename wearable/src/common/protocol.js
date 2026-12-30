const statuses = ['active', 'demo', 'idle', 'ended', 'paused', 'unavailable'];
const EXPIRY_MS = 60000;
const maneuvers = [
  'left', 'right', 'straight', 'slight_left', 'slight_right',
  'sharp_left', 'sharp_right', 'uturn', 'roundabout', 'arrive',
  'metro', 'bus', 'transfer', 'exit', 'unknown'
];
const modeLabels = {
  walk: '步行',
  ride: '骑行',
  drive: '驾车',
  taxi: '打车',
  metro: '地铁',
  bus: '公交',
  nav: '导航'
};

function decode(input) {
  let message;
  try {
    // Some firmware revisions deliver message bytes as ArrayBuffer instead of a string.
    if (typeof ArrayBuffer !== 'undefined' && input instanceof ArrayBuffer) {
      if (input.byteLength > 4096) return null;
      const bytes = new Uint8Array(input);
      let escaped = '';
      for (let i = 0; i < bytes.length; i++) escaped += '%' + ('0' + bytes[i].toString(16)).slice(-2);
      input = decodeURIComponent(escaped);
    }
    if (typeof input === 'string') {
      if (input.length > 4096) return null;
      message = JSON.parse(input);
    } else if (input && typeof input === 'object' && !Array.isArray(input)) {
      // Vela 4.0 may deliver an already-parsed plain object to onmessage.
      message = Object.assign({}, input);
    } else {
      return null;
    }
  } catch (error) { return null; }
  if (!message || message.v !== 1 || message.type !== 'navigation') return null;
  if (typeof message.session !== 'string' || !message.session || message.session.length > 80) return null;
  if (typeof message.seq !== 'number' || message.seq < 1 || message.seq > 9007199254740991 || Math.floor(message.seq) !== message.seq || statuses.indexOf(message.status) < 0) return null;
  for (const field of ['title', 'rawText', 'instruction', 'distance', 'maneuver']) {
    if (typeof message[field] !== 'string') return null;
  }
  if (message.title.length > 80 || message.rawText.length > 480 || message.instruction.length > 48 || message.distance.length > 32) return null;
  if (maneuvers.indexOf(message.maneuver) < 0) message.maneuver = 'unknown';
  if (message.keepScreenOn !== undefined && typeof message.keepScreenOn !== 'boolean') return null;
  if (message.mode !== undefined) {
    if (typeof message.mode !== 'string' || message.mode.length > 16) return null;
  }
  if (message.road !== undefined) {
    if (typeof message.road !== 'string' || message.road.length > 64) return null;
  }
  if (message.eta !== undefined) {
    if (typeof message.eta !== 'string' || message.eta.length > 64) return null;
  }
  if (message.alert !== undefined && typeof message.alert !== 'boolean') return null;
  return message;
}

function accept(previous, incoming) {
  return !!incoming && (!previous || previous.session !== incoming.session || incoming.seq > previous.seq);
}

function present(message, age, connected) {
  if (!message) {
    return {
      status: connected ? '等待导航' : '等待连接',
      live: false, icon: 'unknown', distance: '', instruction: '', rawText: '',
      mode: 'nav', modeLabel: '待机', road: '', eta: '', alert: false
    };
  }
  const timed = message.status === 'active' || message.status === 'demo';
  const fresh = connected && (!timed || (age >= 0 && age < EXPIRY_MS));
  if (!fresh) {
    return {
      status: connected ? '导航已过期' : '连接已断开',
      live: false, icon: 'unknown', distance: '', instruction: '请查看手机', rawText: '',
      mode: 'nav', modeLabel: connected ? '过期' : '断开', road: '', eta: '', alert: false
    };
  }
  const labels = {
    active: '高德导航', demo: '演示 · 非真实导航', idle: '等待导航',
    ended: '导航结束', paused: '同步已暂停', unavailable: '通知读取不可用'
  };
  const mode = (message.mode && modeLabels[message.mode]) ? message.mode
    : (message.maneuver === 'metro' || message.maneuver === 'transfer' || message.maneuver === 'exit') ? 'metro'
    : message.maneuver === 'bus' ? 'bus' : 'nav';
  return {
    status: labels[message.status],
    live: message.status === 'active',
    icon: message.maneuver,
    distance: message.distance,
    instruction: message.instruction,
    rawText: message.rawText,
    mode,
    modeLabel: modeLabels[mode] || '导航',
    road: message.road || '',
    eta: message.eta || '',
    alert: !!message.alert
  };
}

module.exports = { decode, accept, present, EXPIRY_MS, maneuvers, modeLabels };
