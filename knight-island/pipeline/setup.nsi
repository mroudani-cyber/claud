; One file for Windows: installs the game for this user (no administrator needed), makes shortcuts, starts it.
Target amd64-unicode
!include MUI2.nsh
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
VIProductVersion "1.1.0.0"
VIAddVersionKey "ProductName" "Knight Island"
VIAddVersionKey "FileDescription" "Knight Island setup"
VIAddVersionKey "FileVersion" "1.1.0"
VIAddVersionKey "LegalCopyright" "Knight Island"
Section
	SetOutPath "$INSTDIR"
	File "${OUT}\KnightIsland.exe"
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
