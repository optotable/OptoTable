// The programs are built for processors with AVX2 (docs/PLAN.md, "Packages for Windows"). On an older one they would end
// without a word, so this says why. It runs before all other code of the program and must not need AVX itself;
// scripts/check_old_processor.py checks that.
#include <windows.h>

__attribute__((constructor(101), target("arch=x86-64,no-avx"))) static void lab_old_processor(void) {
    static const char text[] = "OptoTable cannot run on this PC: its processor has no AVX2. Intel Core has it since 2013, AMD since 2015.\r\n";
    if (IsProcessorFeaturePresent(40)) return; // PF_AVX2_INSTRUCTIONS_AVAILABLE
    const char *base = (const char *)GetModuleHandleW(0);
    const IMAGE_NT_HEADERS64 *head = (const IMAGE_NT_HEADERS64 *)(base + ((const IMAGE_DOS_HEADER *)base)->e_lfanew);
    DWORD put;
    if (head->OptionalHeader.Subsystem == IMAGE_SUBSYSTEM_WINDOWS_GUI) MessageBoxA(0, text, "OptoTable", MB_ICONERROR);
    else WriteFile(GetStdHandle(STD_ERROR_HANDLE), text, sizeof text - 1, &put, 0);
    ExitProcess(1);
}
