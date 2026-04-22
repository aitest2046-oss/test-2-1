const { app, BrowserWindow, Tray, Menu, nativeImage } = require('electron');
const path = require('path');

let mainWindow;
let tray;
let isQuitting = false;

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 320,
    height: 420,
    minWidth: 320,
    minHeight: 400,
    resizable: false,
    backgroundColor: '#1a1a1a',
    webPreferences: {
      nodeIntegration: true
    }
  });

  mainWindow.loadFile(path.join(__dirname, 'index.html'));

  mainWindow.on('close', (event) => {
    if (!isQuitting) {
      event.preventDefault();
      mainWindow.hide();
    }
  });
}

function createTray() {
  // Create a simple 16x16 tomato icon
  const size = 16;
  const canvas = Buffer.alloc(size * size * 4);
  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      const idx = (y * size + x) * 4;
      const cx = x - size/2, cy = y - size/2;
      const dist = Math.sqrt(cx*cx + cy*cy);
      if (dist < size/2 - 1) {
        canvas[idx] = 231;     // R
        canvas[idx+1] = 76;    // G
        canvas[idx+2] = 60;    // B
        canvas[idx+3] = 255;   // A
      } else {
        canvas[idx+3] = 0;     // Transparent
      }
    }
  }
  const icon = nativeImage.createFromBuffer(canvas, { width: size, height: size });

  tray = new Tray(icon);

  const contextMenu = Menu.buildFromTemplate([
    { label: '显示', click: () => mainWindow.show() },
    { label: '退出', click: () => {
      isQuitting = true;
      app.quit();
    }}
  ]);

  tray.setToolTip('番茄钟');
  tray.setContextMenu(contextMenu);

  tray.on('click', () => {
    mainWindow.show();
  });
}

app.whenReady().then(() => {
  createWindow();
  createTray();
});