OptoTable for Windows 10 and 11, 64-bit

Unpack the whole folder where you want to keep it and start optotable.exe. optotable-cli.exe is the command line. Both need the
folder "library" and the file vcruntime140.dll beside them.

- Windows may warn at the first start, because the programs have no signature: More info > Run anyway.
- The processor needs AVX2: Intel Core has it since 2013, AMD since 2015. Many Pentium, Celeron and Atom processors do not.
- An NVIDIA card draws the 3D view. Without one the processor does; on a slower PC it turns less smoothly.
- This copy does not update itself: Help > Check for Updates opens the page with the newer one. The .msi installer does.

OptoTable was called LabSetup until version 0.0.27. Its project files still end in .labsetup.

To remove it, delete the folder. Settings and own parts are in %APPDATA%\LabSetup-Blood, and what can be made again in
%LOCALAPPDATA%\LabSetup-Blood. The settings of LabSetup 0.0.27 and older are in %APPDATA%\LabSetup and are only read.

The folder "licenses" says what is inside and under which licences.
