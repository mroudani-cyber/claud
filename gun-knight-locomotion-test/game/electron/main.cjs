// Gun-Knight test: desktop shell (Electron). Serves the game to its own window
// from 127.0.0.1 (WebGPU needs a secure origin) and asks for the discrete GPU.
const { app, BrowserWindow } = require( 'electron' );
const path = require( 'node:path' );
const { pathToFileURL } = require( 'node:url' );

app.commandLine.appendSwitch( 'force_high_performance_gpu' );
app.commandLine.appendSwitch( 'enable-unsafe-webgpu' );

let server = null;
app.whenReady().then( async () => {

	const { createStaticServer } = await import( pathToFileURL( path.join( __dirname, '..', 'server', 'static.js' ) ).href );
	server = await createStaticServer( { port: 0, host: '127.0.0.1', publicDir: path.join( __dirname, '..', 'public' ) } );
	const win = new BrowserWindow( { width: 1600, height: 900, backgroundColor: '#0c0d0f', title: 'Gun-Knight test', autoHideMenuBar: true,
		webPreferences: { contextIsolation: true, nodeIntegration: false, backgroundThrottling: false } } );
	win.webContents.on( 'before-input-event', ( e, i ) => {

		if ( i.type === 'keyDown' && i.key === 'F11' ) win.setFullScreen( ! win.isFullScreen() );

	} );
	await win.loadURL( `http://127.0.0.1:${ server.port }/` );

} );
app.on( 'window-all-closed', () => {

	server?.close();
	app.quit();

} );
