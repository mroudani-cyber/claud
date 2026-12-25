; Two files for Windows (one alone is too big to send): Setup.exe and, beside it, Setup-2.bin with the second half (setup2.nsi). Installs the game for this user (no administrator needed), makes shortcuts, starts it.
Target amd64-unicode
!include MUI2.nsh
!include LogicLib.nsh
Name "Iron Vigil"
OutFile "${OUT}\IronVigil-Setup.exe"
InstallDir "$LOCALAPPDATA\Programs\Iron Vigil"
RequestExecutionLevel user
SetCompressor /SOLID lzma
SetCompressorDictSize 64
!define MUI_FINISHPAGE_RUN "$INSTDIR\IronVigil.exe"
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"
VIProductVersion "0.2.0.0"
VIAddVersionKey "ProductName" "Iron Vigil"
VIAddVersionKey "FileDescription" "Iron Vigil setup"
VIAddVersionKey "FileVersion" "0.2"
VIAddVersionKey "LegalCopyright" "Iron Vigil"
Section
	SetOutPath "$INSTDIR"
	FindFirst $0 $1 "$EXEDIR\IronVigil-Setup-2*.bin"  ; a browser may have added " (1)" to its name
	FindClose $0
	${If} $1 == ""
		MessageBox MB_OK|MB_ICONEXCLAMATION "The second file, IronVigil-Setup-2.bin, is missing.$\r$\nPut it in the same folder as this setup and start the setup again." /SD IDOK
		Abort "IronVigil-Setup-2.bin is missing."
	${EndIf}
	File "/oname=part1" "${OUT}\part1"
	DetailPrint "Unpacking the second file..."
	ExecWait '"$EXEDIR\$1" /S /D=$INSTDIR' $2
	${IfNot} ${FileExists} "$INSTDIR\part2"
		Delete "$INSTDIR\part1"
		MessageBox MB_OK|MB_ICONEXCLAMATION "The second file could not be unpacked ($2). Please download IronVigil-Setup-2.bin again." /SD IDOK
		Abort "IronVigil-Setup-2.bin could not be unpacked."
	${EndIf}
	DetailPrint "Joining the two..."
	nsExec::Exec '"$SYSDIR\cmd.exe" /c copy /y /b "part1"+"part2" "IronVigil.pck"'
	Pop $2
	Delete "$INSTDIR\part1"
	Delete "$INSTDIR\part2"
	FileOpen $3 "$INSTDIR\IronVigil.pck" r
	FileSeek $3 0 END $4
	FileClose $3
	${If} $4 != ${SIZE}
		Delete "$INSTDIR\IronVigil.pck"
		MessageBox MB_OK|MB_ICONEXCLAMATION "The game could not be put together ($2, $4 of ${SIZE} bytes). Is there enough free space (5 GB)?" /SD IDOK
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
