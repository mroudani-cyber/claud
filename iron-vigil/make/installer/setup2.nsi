; The second half of the Windows game; setup.nsi starts it silently.
Target amd64-unicode
Name "Iron Vigil, second half"
OutFile "${OUT}\IronVigil-Setup-2.bin"
InstallDir "$LOCALAPPDATA\Programs\Iron Vigil"
RequestExecutionLevel user
SetCompressor /SOLID lzma
SetCompressorDictSize 64
Section
	SetOutPath "$INSTDIR"
	File "/oname=part2" "${OUT}\part2"
SectionEnd
