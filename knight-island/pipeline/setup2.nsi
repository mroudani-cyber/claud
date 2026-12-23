; The second half of the Windows game; setup.nsi starts it silently.
Target amd64-unicode
Name "Knight Island, second half"
OutFile "${OUT}\KnightIsland-Setup-2.bin"
InstallDir "$LOCALAPPDATA\Programs\Knight Island"
RequestExecutionLevel user
SetCompressor /SOLID lzma
SetCompressorDictSize 64
Section
	SetOutPath "$INSTDIR"
	File "/oname=part2" "${OUT}\part2"
SectionEnd
