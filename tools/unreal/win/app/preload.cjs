// The only door between the page and the app: a handful of fixed words, no file access, no Node in the page.
const { contextBridge, ipcRenderer: I } = require('electron');
I.on('port', e => window.postMessage('mercer:port', '*', e.ports));
contextBridge.exposeInMainWorld('mercer', { link: () => I.send('link'), quit: () => I.send('quit'), set: o => I.send('set', { quality: String(o.quality), size: +o.size || 0, ...Object.fromEntries(['light', 'shadow', 'detail', 'effects', 'blur'].map(k => [k, String(o[k])])) }), info: () => I.invoke('info') });
