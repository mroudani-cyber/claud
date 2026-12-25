; Four files for Windows (one alone is too big to send): Setup.exe and, beside it, Setup-2.bin to Setup-4.bin (setup2.nsi). Installs the game for this user (no administrator needed), makes shortcuts, starts it.
Target amd64-unicode
!include MUI2.nsh
!include LogicLib.nsh
Name "Iron Vigil"
OutFile "${OUT}\IronVigil-Setup.exe"
InstallDir "$LOCALAPPDATA\Programs\Iron Vigil"
RequestExecutionLevel user
SetCompressor /SOLID ${PACK}
!if "${PACK}" == "lzma"
	SetCompressorDictSize 64
!endif
!define MUI_FINISHPAGE_RUN "$INSTDIR\IronVigil.exe"
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"
VIProductVersion "0.3.0.0"
VIAddVersionKey "ProductName" "Iron Vigil"
VIAddVersionKey "FileDescription" "Iron Vigil setup"
VIAddVersionKey "FileVersion" "0.3"
VIAddVersionKey "LegalCopyright" "Iron Vigil"
Section
	SetOutPath "$INSTDIR"
	!macro HAVE n var
		FindFirst $0 ${var} "$EXEDIR\IronVigil-Setup-${n}*.bin"  ; a browser may have added " (1)" to its name
		FindClose $0
		${If} ${var} == ""
			MessageBox MB_OK|MB_ICONEXCLAMATION "The file IronVigil-Setup-${n}.bin is missing.$\r$\nPut all four files in the same folder and start the setup again." /SD IDOK
			Abort "IronVigil-Setup-${n}.bin is missing."
		${EndIf}
	!macroend
	!macro JOIN n var
		DetailPrint "Unpacking file ${n} of 4..."
		ExecWait '"$EXEDIR\${var}" /S /D=$INSTDIR' $2
		${IfNot} ${FileExists} "$INSTDIR\part${n}"
			Delete "$INSTDIR\IronVigil.pck"
			MessageBox MB_OK|MB_ICONEXCLAMATION "The file IronVigil-Setup-${n}.bin could not be unpacked ($2). Please download it again." /SD IDOK
			Abort "IronVigil-Setup-${n}.bin could not be unpacked."
		${EndIf}
		nsExec::Exec '"$SYSDIR\cmd.exe" /c copy /y /b "IronVigil.pck"+"part${n}" "IronVigil.pck"'
		Pop $2
		Delete "$INSTDIR\part${n}"
	!macroend
	!insertmacro HAVE 2 $1
	!insertmacro HAVE 3 $5
	!insertmacro HAVE 4 $6
	Delete "$INSTDIR\IronVigil.pck"
	File "/oname=IronVigil.pck" "${OUT}\part1"
	!insertmacro JOIN 2 $1
	!insertmacro JOIN 3 $5
	!insertmacro JOIN 4 $6
	FileOpen $3 "$INSTDIR\IronVigil.pck" r
	FileSeek $3 0 END $4
	FileClose $3
	${If} $4 != ${SIZE}
		Delete "$INSTDIR\IronVigil.pck"
		MessageBox MB_OK|MB_ICONEXCLAMATION "The game could not be put together ($2, $4 of ${SIZE} bytes). Is there enough free space (6 GB)?" /SD IDOK
		Abort "The game could not be put together."
	${EndIf}
	File "${OUT}\IronVigil.exe"
	File "${OUT}\cling.windows.dll"
	WriteUninstaller "$INSTDIR\Uninstall.exe"
	CreateShortcut "$SMPROGRAMS\Iron Vigil.lnk" "$INSTDIR\IronVigil.exe"
	CreateShortcut "$DESKTOP\Iron Vigil.lnk" "$INSTDIR\IronVigil.exe"
	WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\IronVigil" "DisplayName" "Iron Vigil"
	WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\IronVigil" "DisplayIcon" "$INSTDIR\IronVigil.exe"
	WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\IronVigil" "UninstallString" '"$INSTDIR\Uninstall.exe"'
SectionEnd
Section "Uninstall"
	Delete "$INSTDIR\IronVigil.exe"
	Delete "$INSTDIR\IronVigil.pck"
	Delete "$INSTDIR\cling.windows.dll"
	Delete "$INSTDIR\Uninstall.exe"
	RMDir "$INSTDIR"
	Delete "$SMPROGRAMS\Iron Vigil.lnk"
	Delete "$DESKTOP\Iron Vigil.lnk"
	DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\IronVigil"
SectionEnd
