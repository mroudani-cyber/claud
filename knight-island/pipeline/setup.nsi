; Two files for Windows (one alone is too big to send): Setup.exe and, beside it, Setup-2.bin with the second half (setup2.nsi). Installs the game for this user (no administrator needed), makes shortcuts, starts it.
Target amd64-unicode
!include MUI2.nsh
!include LogicLib.nsh
Name "Knight Island"
OutFile "${OUT}\KnightIsland-Setup.exe"
InstallDir "$LOCALAPPDATA\Programs\Knight Island"
RequestExecutionLevel user
SetCompressor /SOLID lzma
SetCompressorDictSize 64
!define MUI_ICON "${ICO}"
!define MUI_UNICON "${ICO}"
!define MUI_FINISHPAGE_RUN "$INSTDIR\KnightIsland.exe"
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"
VIProductVersion "1.2.0.0"
VIAddVersionKey "ProductName" "Knight Island"
VIAddVersionKey "FileDescription" "Knight Island setup"
VIAddVersionKey "FileVersion" "1.2.0"
VIAddVersionKey "LegalCopyright" "Knight Island"
Section
	SetOutPath "$INSTDIR"
	FindFirst $0 $1 "$EXEDIR\KnightIsland-Setup-2*.bin"  ; a browser may have added " (1)" to its name
	FindClose $0
	${If} $1 == ""
		MessageBox MB_OK|MB_ICONEXCLAMATION "The second file, KnightIsland-Setup-2.bin, is missing.$\r$\nPut it in the same folder as this setup and start the setup again." /SD IDOK
		Abort "KnightIsland-Setup-2.bin is missing."
	${EndIf}
	File "/oname=part1" "${OUT}\part1"
	DetailPrint "Unpacking the second file..."
	ExecWait '"$EXEDIR\$1" /S /D=$INSTDIR' $2
	${IfNot} ${FileExists} "$INSTDIR\part2"
		Delete "$INSTDIR\part1"
		MessageBox MB_OK|MB_ICONEXCLAMATION "The second file could not be unpacked ($2). Please download KnightIsland-Setup-2.bin again." /SD IDOK
		Abort "KnightIsland-Setup-2.bin could not be unpacked."
	${EndIf}
	DetailPrint "Joining the two..."
	nsExec::Exec '"$SYSDIR\cmd.exe" /c copy /y /b "part1"+"part2" "KnightIsland.exe"'
	Pop $2
	Delete "$INSTDIR\part1"
	Delete "$INSTDIR\part2"
	FileOpen $3 "$INSTDIR\KnightIsland.exe" r
	FileSeek $3 0 END $4
	FileClose $3
	${If} $4 != ${SIZE}
		Delete "$INSTDIR\KnightIsland.exe"
		MessageBox MB_OK|MB_ICONEXCLAMATION "The game could not be put together ($2, $4 of ${SIZE} bytes). Is there enough free space (2.5 GB)?" /SD IDOK
		Abort "The game could not be put together."
	${EndIf}
	File "${OUT}\island.windows.dll"
	WriteUninstaller "$INSTDIR\Uninstall.exe"
	CreateShortcut "$SMPROGRAMS\Knight Island.lnk" "$INSTDIR\KnightIsland.exe"
	CreateShortcut "$DESKTOP\Knight Island.lnk" "$INSTDIR\KnightIsland.exe"
	WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\KnightIsland" "DisplayName" "Knight Island"
	WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\KnightIsland" "DisplayIcon" "$INSTDIR\KnightIsland.exe"
	WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\KnightIsland" "UninstallString" '"$INSTDIR\Uninstall.exe"'
SectionEnd
Section "Uninstall"
	Delete "$INSTDIR\KnightIsland.exe"
	Delete "$INSTDIR\island.windows.dll"
	Delete "$INSTDIR\Uninstall.exe"
	RMDir "$INSTDIR"
	Delete "$SMPROGRAMS\Knight Island.lnk"
	Delete "$DESKTOP\Knight Island.lnk"
	DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\KnightIsland"
SectionEnd
