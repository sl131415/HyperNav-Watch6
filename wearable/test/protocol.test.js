const { test } = require('node:test');
const assert = require('node:assert/strict');
const { decode, accept, present } = require('../src/common/protocol');
const packet = () => ({ v: 1, type: 'navigation', session: 'test', seq: 1, status: 'active', title: '高德地图', rawText: '前方200米右转', maneuver: 'right', instruction: '右转', distance: '200 米' });

test('decodes UTF-8 navigation fields', () => {
  assert.equal(decode(JSON.stringify(packet())).rawText, '前方200米右转');
});
test('accepts UTF-8 ArrayBuffer delivery and rejects invalid UTF-8', () => {
  const bytes = new TextEncoder().encode(JSON.stringify(packet()));
  assert.equal(decode(bytes.buffer).instruction, '右转');
  assert.equal(decode(new Uint8Array([0xff]).buffer), null);
});
test('accepts already-parsed plain JS object from Vela 4.0 onmessage', () => {
  const obj = packet();
  const decoded = decode(obj);
  assert.ok(decoded);
  assert.equal(decoded.instruction, '右转');
  assert.equal(decoded.distance, '200 米');
  assert.notEqual(decoded, obj);
  assert.equal(decode([obj]), null);
});
test('rejects corrupt, oversized and unsupported frames', () => {
  for (const input of ['{', 'null', '{}', 'x'.repeat(4097), JSON.stringify({ ...packet(), v: 2 }), JSON.stringify({ ...packet(), seq: -1 }), JSON.stringify({ ...packet(), rawText: {} })]) assert.equal(decode(input), null);
});
test('drops duplicates and out-of-order messages within a phone session', () => {
  assert.equal(accept(packet(), packet()), false);
  assert.equal(accept({ ...packet(), seq: 3 }, packet()), false);
  assert.equal(accept(packet(), { ...packet(), seq: 2 }), true);
  assert.equal(accept(packet(), { ...packet(), session: 'new-process' }), true);
});
test('clears actionable directions on disconnect and heartbeat expiry', () => {
  for (const view of [present(packet(), 60000, true), present(packet(), 0, false), present(packet(), -1, true)]) {
    assert.equal(view.live, false);
    assert.equal(view.distance, '');
    assert.equal(view.icon, 'unknown');
    assert.ok(!view.rawText.includes('右转'));
  }
});
test('demo is explicitly labelled and unknown directions never imply straight', () => {
  assert.match(present({ ...packet(), status: 'demo' }, 0, true).status, /演示/);
  assert.equal(decode(JSON.stringify({ ...packet(), maneuver: 'unrecognized' })).maneuver, 'unknown');
});

test('waiting and end states remain valid without idle heartbeats', () => {
  for (const status of ['idle', 'ended', 'paused', 'unavailable']) {
    const result = present({ ...packet(), status }, 60000, true);
    assert.equal(result.live, false);
    assert.doesNotMatch(result.status, /过期/);
  }
});

test('optional screen preference validates type and keeps older packets compatible', () => {
  assert.ok(decode(JSON.stringify(packet())));
  assert.equal(decode(JSON.stringify({ ...packet(), keepScreenOn: false })).keepScreenOn, false);
  assert.equal(decode(JSON.stringify({ ...packet(), keepScreenOn: 'false' })), null);
});

test('supports transit maneuvers, mode, road, eta and alert fields', () => {
  const metro = { ...packet(), maneuver: 'metro', mode: 'metro', road: '地铁2号线', eta: '约10分钟', distance: '3 站', instruction: '地铁出行中', alert: false };
  const decoded = decode(JSON.stringify(metro));
  assert.ok(decoded);
  assert.equal(decoded.maneuver, 'metro');
  const view = present(decoded, 0, true);
  assert.equal(view.modeLabel, '地铁');
  assert.equal(view.road, '地铁2号线');
  assert.equal(view.eta, '约10分钟');
  for (const m of ['metro', 'bus', 'transfer', 'exit']) {
    assert.equal(decode(JSON.stringify({ ...packet(), maneuver: m })).maneuver, m);
  }
  assert.equal(decode(JSON.stringify({ ...packet(), alert: 'yes' })), null);
  const fullEta = '3.5 公里 · 54 分钟 · 14:11达';
  assert.equal(decode(JSON.stringify({ ...packet(), eta: fullEta })).eta, fullEta);
  assert.equal(decode(JSON.stringify({ ...packet(), eta: 'x'.repeat(65) })), null);
});
