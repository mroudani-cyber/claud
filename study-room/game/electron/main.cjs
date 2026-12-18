// The Study: desktop shell (Electron). Runs the game on the discrete GPU
// through WebGPU (Direct3D 12 on Windows) and owns the window settings that a
// web page cannot (size, fullscreen, vsync). Single player: nothing listens
// beyond this machine.
const { app, BrowserWindow, ipcMain, screen } = require( 'electron' );
const path = require( 'node:path' );
const fs = require( 'node:fs' );
const { pathToFileURL } = require( 'node:url' );

const PUBLIC = path.join( __dirname, '..', 'public' );
const nativeFile = () => path.join( app.getPath( 'userData' ), 'native-settings.json' );
const readNative = () => {

	try {

		return JSON.parse( fs.readFileSync( nativeFile(), 'utf8' ) );

	} catch {

		return {};

	}

};

const native = { windowMode: 'windowed', resolution: 'window', vsync: true, ...readNative() };

// prefer the high-performance (NVIDIA) GPU on hybrid laptops, and WebGPU
app.commandLine.appendSwitch( 'force_high_performance_gpu' );
app.commandLine.appendSwitch( 'enable-unsafe-webgpu' );
app.commandLine.appendSwitch( 'enable-features', 'Vulkan,WebGPUDeveloperFeatures' );
if ( native.vsync === false ) {

	app.commandLine.appendSwitch( 'disable-gpu-vsync' );
	app.commandLine.appendSwitch( 'disable-frame-rate-limit' );

}

let win = null;
let pageServer = null; // serves the game files to this window, on 127.0.0.1 only

function applyWindow() {

	if ( ! win ) return;
	const mode = native.windowMode;
	if ( mode === 'fullscreen' ) {

		win.setFullScreen( true );

	} else if ( mode === 'borderless' ) {

		win.setFullScreen( false );
		const d = screen.getDisplayMatching( win.getBounds() );
		win.setBounds( d.bounds );

	} else {

		win.setFullScreen( false );
		if ( native.resolution && native.resolution !== 'window' ) {

			const [ w, h ] = native.resolution.split( 'x' ).map( Number );
			win.setContentSize( w, h );
			win.center();

		}

	}

}

async function createWindow() {

	const { createStaticServer } = await import( pathToFileURL( path.join( __dirname, '..', 'server', 'static.js' ) ).href );
	pageServer = await createStaticServer( { port: 0, host: '127.0.0.1', publicDir: PUBLIC } );
	win = new BrowserWindow( {
		width: 1600, height: 900, minWidth: 960, minHeight: 540,
		backgroundColor: '#0b0907', title: 'The Study', show: false,
		frame: native.windowMode !== 'borderless',
		webPreferences: { preload: path.join( __dirname, 'preload.cjs' ), contextIsolation: true, nodeIntegration: false, backgroundThrottling: false },
	} );
	win.setMenuBarVisibility( false );
	win.once( 'ready-to-show', () => {

		applyWindow();
		win.show();

	} );
	// a localhost origin is a secure context, which WebGPU requires
	await win.loadURL( `http://127.0.0.1:${ pageServer.port }/` );

}

ipcMain.handle( 'native:apply', ( _e, patch ) => {

	Object.assign( native, patch );
	fs.mkdirSync( path.dirname( nativeFile() ), { recursive: true } );
	fs.writeFileSync( nativeFile(), JSON.stringify( native, null, 2 ) );
	applyWindow();
	return native;

} );

ipcMain.handle( 'native:get', () => native );

ipcMain.handle( 'native:quit', () => app.quit() );

app.whenReady().then( createWindow );
app.on( 'window-all-closed', async () => {

	await pageServer?.close();
	app.quit();

} );
