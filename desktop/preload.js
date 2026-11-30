// the only thing the site gets from the desktop app: "an app update is ready" + the button to install it
const { contextBridge, ipcRenderer } = require('electron');
contextBridge.exposeInMainWorld('LamboorgDesktop', {
  onUpdate: cb => { ipcRenderer.on('lu-update', (_e, info) => cb(info)); ipcRenderer.send('lu-update-ask'); },
  install: () => ipcRenderer.send('lu-update-install')
});
