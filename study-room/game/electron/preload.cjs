// The bridge the game page sees as globalThis.studyNative.
const { contextBridge, ipcRenderer } = require( 'electron' );

contextBridge.exposeInMainWorld( 'studyNative', {
	apply: ( patch ) => ipcRenderer.invoke( 'native:apply', patch ),
	get: () => ipcRenderer.invoke( 'native:get' ),
	quit: () => ipcRenderer.invoke( 'native:quit' ),
} );
