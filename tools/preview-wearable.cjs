// Execute the actual UX page script and template in a browser adapter.
// Native APIs and rendering are simulated; this is not a Vela firmware emulator.
const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname, '..');
const source = fs.readFileSync(path.join(root, 'wearable/src/pages/index/index.ux'), 'utf8');
const manifest = require('../wearable/src/manifest.json');
const bundle = {
  template: source.match(/<template>([\s\S]*?)<\/template>/)[1],
  script: source.match(/<script>([\s\S]*?)<\/script>/)[1].replace('export default', 'module.exports ='),
  modules: {}, images: {}
};
for (const name of ['protocol', 'presentation', 'settings', 'font-coverage']) {
  bundle.modules['../../common/' + name] = fs.readFileSync(path.join(root, 'wearable/src/common', name + '.js'), 'utf8');
}
bundle.modules['../../manifest.json'] = 'module.exports = ' + JSON.stringify(manifest);
function images(directory) {
  for (const entry of fs.readdirSync(directory, { withFileTypes: true })) {
    const file = path.join(directory, entry.name);
    if (entry.isDirectory()) images(file);
    else if (entry.name.endsWith('.png')) bundle.images['/' + path.relative(path.join(root, 'wearable/src'), file).replace(/\\/g, '/')] =
      'data:image/png;base64,' + fs.readFileSync(file).toString('base64');
  }
}
images(path.join(root, 'wearable/src/common'));
const styles = source.match(/<style>([\s\S]*?)<\/style>/)[1].replace(/url\('\/common\/fonts\/([^']+)'\)/g,
  (_, name) => "url('data:font/ttf;base64," + fs.readFileSync(path.join(root, 'wearable/src/common/fonts', name)).toString('base64') + "')");
const runtime = fs.readFileSync(path.join(__dirname, 'preview-runtime.js'), 'utf8');
const html = `<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>腕上导航 · ${manifest.versionName} 本地调试</title><style>
*{box-sizing:border-box}body{margin:0;background:#f0f3ed;color:#25382c;font-family:"Microsoft YaHei",sans-serif;padding:32px}
h1{font-size:28px;margin:0 0 12px}.intro{font-size:14px;line-height:1.8;margin:0 0 22px;max-width:1000px}
main{display:flex;gap:28px;flex-wrap:wrap}.caption{font-size:14px;margin:16px 4px 0}.controls{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:24px}
button{border:1px solid #afbeb1;border-radius:9px;padding:9px 14px;background:#fff;color:#25382c;cursor:pointer}
button.selected{background:#0A84FF;color:#fff;border-color:#0A84FF}.band{width:448px;height:530px;padding:8px;border-radius:64px;background:#1c1f24;box-shadow:0 20px 44px #00000038;overflow:hidden}
.page{border-radius:56px;overflow:hidden}.page :where(div){display:flex;position:relative}.page{display:flex}
.page :where(p){margin:0;white-space:pre-wrap;overflow:hidden;font-weight:400}.page img{display:block}
.page [style*="font-family: sans-serif"]{font-family:"Microsoft YaHei",sans-serif!important}
.page [role=button]{cursor:pointer}.page [role=button]:focus-visible{outline:2px solid #0A84FF;outline-offset:-3px}
.page [data-type=list]{display:block;overflow-y:auto;scrollbar-width:none}.page [data-type=list-item]{display:block}
${styles}
@media(max-width:600px){body{padding:16px}h1{font-size:24px}main{gap:24px}}
</style><h1>腕上导航 · ${manifest.versionName}（Apple Watch 质感 · 全模式）</h1>
<p class="intro">点击手表中的底部 3 键 Dock 与设置，执行与安装包相同的页面代码。432 × 514 Redmi Watch 6 原生 1:1；纯 Hex OLED 分层卡片与圆角按钮，浏览器仅模拟通信、存储、亮屏与震动。</p>
<div class="controls" aria-label="模拟状态">
${[['walk','步行左转'],['metro','地铁3站'],['transfer','换乘警示'],['exit','即将下车'],['drive','驾车环岛'],['idle','等待导航'],['disconnected','断开连接'],['error','连接错误']].map(([state,label]) => `<button data-scene="${state}">${label}</button>`).join('')}
<button id="reset">恢复预览默认值</button></div>
<main>${['步行导航卡片（Liquid Glass 翡翠绿）','地铁出行卡片（Liquid Glass 导航蓝）','换乘警示卡片（Liquid Glass 琥珀橙）','待机主屏（全新旗舰徽标）'].map((caption,i)=>`<section><div class="band" id="band-${i}"></div><p class="caption">${caption}</p></section>`).join('')}</main>
<script>const bundle=${JSON.stringify(bundle).replace(/</g,'\\u003c')};\n${runtime}</script></html>`;
const output = path.join(root, 'outputs/previews/wearable-source.html');
fs.mkdirSync(path.dirname(output), { recursive: true });
fs.writeFileSync(output, html);
console.log(output);
