; Part ${N} of the Windows game; setup.nsi starts it silently.
Target amd64-unicode
Name "Iron Vigil, part ${N}"
OutFile "${OUT}\IronVigil-Setup-${N}.bin"
InstallDir "$LOCALAPPDATA\Programs\Iron Vigil"
RequestExecutionLevel user
SetCompressor /SOLID lzma
SetCompressorDictSize 64
Section
	SetOutPath "$INSTDIR"
	File "/oname=part${N}" "${OUT}\part${N}"
SectionEnd
