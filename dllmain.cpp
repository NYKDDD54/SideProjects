#include "pch.h"
#include <windows.h>
#include <stdio.h>
#include <detours.h>
#include <cstdio>
#include <Psapi.h>
#include <string>
#include <cstdint> 
#include <cstring>
#include <iostream>
#include <vector>

bool Hook(void* toHook, void* ourFunc, int len) {
    if (len < 5) {
        return false;
    }

    DWORD curProtection;
    VirtualProtect(toHook, len, PAGE_EXECUTE_READWRITE, &curProtection);

    memset(toHook, 0x90, len);

    DWORD relativeAddress = ((DWORD)ourFunc - (DWORD)toHook) - 5;

    *(BYTE*)toHook = 0xE9;
    *(DWORD*)((DWORD)toHook + 1) = relativeAddress;

    DWORD temp;
    VirtualProtect(toHook, len, curProtection, &temp);

    return true;
}

uintptr_t internalScan(const std::vector<int>& pattern) {

    HMODULE hMod = GetModuleHandle(NULL);
    MODULEINFO info = { 0 };
    GetModuleInformation(GetCurrentProcess(), hMod, &info, sizeof(info));
    uintptr_t base = (uintptr_t)info.lpBaseOfDll;
    uintptr_t size = info.SizeOfImage;
    const size_t patternSize = pattern.size();

    for (uintptr_t addr = base; addr < base + size - patternSize; addr++) {
        bool found = true;

        for (size_t i = 0; i < patternSize; i++) {
            int expected = pattern[i];

            if (expected != -1 && *(uint8_t*)(addr + i) != expected) {
                found = false;
                break;
            }
        }
        if (found) {
            return addr;
        }
    }
    return 0;
}

extern "C" __declspec(dllexport) DWORD base_address = 0;
extern "C" __declspec(dllexport) DWORD hero_HP = 10000;
extern "C" __declspec(dllexport) DWORD hero_MaxHP = 10000;
extern "C" __declspec(dllexport) DWORD* player_HP = 0;
extern "C" __declspec(dllexport) DWORD player_MP = 1000;
extern "C" __declspec(dllexport) DWORD number_buffs = 0;
extern "C" __declspec(dllexport) DWORD x_coordinate = 10;
extern "C" __declspec(dllexport) DWORD y_coordinate = 10;
extern "C" __declspec(dllexport) DWORD is_InBattle = 0;
extern "C" __declspec(dllexport) DWORD is_InDialog = 0;
extern "C" __declspec(dllexport) DWORD is_HeroSummoned = 0;
extern "C" __declspec(dllexport) DWORD xCoor_ToMove = 0;
extern "C" __declspec(dllexport) DWORD yCoor_ToMove = 0;

DWORD heroHPJumpBackAddress;
DWORD heroMaxHPJumpBackAddress;
DWORD playerHPJumpBackAddress;
DWORD playerMaxHPJumpBackAddress;
DWORD playerMPJumpBackAddress;
DWORD numberBuffJumpBackAddress;
DWORD xCoorJumpBackAddress;
DWORD yCoorJumpBackAddress;
DWORD isInBattleJumpBackAddress;
DWORD isInDialogJumpBackAddress;
DWORD isHeroSummonedJumpBackAddress;
DWORD xCoorToMoveJumpBackAddress;
DWORD yCoorToMoveJumpBackAddress;

void __declspec(naked) heroHP() {
    __asm {
        push eax
        mov[edi + 0xAE74], esi
        mov eax, [edi + 0xAE74]
        mov hero_HP, eax
        pop eax
        jmp[heroHPJumpBackAddress]
    }
}

void __declspec(naked) heroMaxHP() {
    __asm {
        push ecx
        mov[edi + 0xAE78], esi
        mov ecx, [edi + 0xAE78]
        mov hero_MaxHP, ecx
        pop ecx
        jmp[heroMaxHPJumpBackAddress]
    }
}

void __declspec(naked) playerHP() {
    __asm {
        mov eax, [esi + 0x74]
        shl eax, 0x04
        mov player_HP, esi
        jmp[playerHPJumpBackAddress]
    }
}

void __declspec(naked) playerMP() {
    __asm {
        mov[ecx + 0x28], eax
        xor eax, eax
        mov eax, [ecx + 0x28]
        mov player_MP, eax
        jmp[playerMPJumpBackAddress]
    }
}

void __declspec(naked) numberOfBuffs() {
    __asm {
        mov ebx, [ebx + 0x1C0]
        mov number_buffs, ebx
        jmp[numberBuffJumpBackAddress]
    }
}

void __declspec(naked) xCoordinate() {
    __asm {
        mov[eax + 0x10C], ecx
        mov x_coordinate, ecx
        jmp[xCoorJumpBackAddress]
    }
}

void __declspec(naked) yCoordinate() {
    __asm {
        mov[eax + 0x110], edx
        mov y_coordinate, edx
        jmp[yCoorJumpBackAddress]
    }
}

void __declspec(naked) isInBattle() {
    __asm {
        mov[eax + 0x1AC], edi
        mov is_InBattle, edi
        jmp[isInBattleJumpBackAddress]
    }
}

void __declspec(naked) isInDialog() {
    __asm {
        push eax
        mov eax, [ecx + 0x4C]
        cmp dword ptr[eax + 0x08], 0x00
        mov is_InDialog, eax
        add is_InDialog, 0x08
        pop eax
        jmp[isInDialogJumpBackAddress]
    }
}

void __declspec(naked) isHeroSummoned() {
    __asm {
        push ecx
        mov byte ptr[ecx + 0xDC], 0x01
        mov is_HeroSummoned, ecx
        add is_HeroSummoned, 0xDC
        pop ecx
        jmp[isHeroSummonedJumpBackAddress]
    }
}

void __declspec(naked) xCoorToMove() {
    __asm {
        push ecx
        mov xCoor_ToMove, ecx
        add xCoor_ToMove, 0x144
        mov[ecx + 0x144], eax
        pop ecx
        jmp[xCoorToMoveJumpBackAddress]
    }
}

void __declspec(naked) yCoorToMove() {
    __asm {
        push ecx
        mov yCoor_ToMove, ecx
        add yCoor_ToMove, 0x148
        mov[ecx + 0x148], eax
        pop ecx
        jmp[yCoorToMoveJumpBackAddress]
    }
}

DWORD WINAPI MainThread(LPVOID param) {

    DWORD base_address = (DWORD)GetModuleHandleA(NULL);

    if (base_address == 0) {
        OutputDebugStringA("GetModuleHandleA in MainThread failed to get base_address");
    }

    DWORD heroHPHookAddress = internalScan({ 0x89, 0xB7, 0x74, 0xAE, 0x00, 0x00 });
    int heroHPHookLength = 6;
    heroHPJumpBackAddress = heroHPHookAddress + heroHPHookLength;

    DWORD heroMaxHPHookAddress = internalScan({ 0x89, 0xB7, 0x78, 0xAE, 0x00, 0x00 });
    int heroMaxHPHookLength = 6;
    heroMaxHPJumpBackAddress = heroMaxHPHookAddress + heroMaxHPHookLength;

    DWORD playerHPHookAddress = internalScan({ 0x8B, 0x46, 0x74, 0xC1, 0xE0, 0x04 });
    int playerHPHookLength = 6;
    playerHPJumpBackAddress = playerHPHookAddress + playerHPHookLength;

    DWORD playerMPHookAddress = internalScan({ 0x89, 0x41, 0x28, 0x33, 0xC0 });
    int playerMPHookLength = 5;
    playerMPJumpBackAddress = playerMPHookAddress + playerMPHookLength;

    DWORD numberBuffsHookAddress = internalScan({ 0x8B, 0x9B, 0xC0, 0x01, 0x00, 0x00 });
    int numberBuffsHookLength = 6;
    numberBuffJumpBackAddress = numberBuffsHookAddress + numberBuffsHookLength;

    DWORD xCoorHookAddress = internalScan({ 0x89, 0x88, 0x0C, 0x01, 0x00, 0x00 });
    int xCoorHookLength = 6;
    xCoorJumpBackAddress = xCoorHookAddress + xCoorHookLength;

    DWORD yCoorHookAddress = internalScan({ 0x89, 0x90, 0x10, 0x01, 0x00, 0x00 , 0x8D });
    int yCoorHookLength = 6;
    yCoorJumpBackAddress = yCoorHookAddress + yCoorHookLength;

    DWORD xCoorToMoveHookAddress = internalScan({ 0x89, 0x81, 0x44, 0x01, 0x00, 0x00 });
    int xCoorToMoveHookLength = 6;
    xCoorToMoveJumpBackAddress = xCoorToMoveHookAddress + xCoorToMoveHookLength;

    DWORD yCoorToMoveHookAddress = internalScan({ 0x89, 0x81, 0x48, 0x01, 0x00, 0x00 });
    int yCoorToMoveHookLength = 6;
    yCoorToMoveJumpBackAddress = yCoorToMoveHookAddress + yCoorToMoveHookLength;

    DWORD isInBattleHookAddress = internalScan({ 0x89, 0xB8, 0xAC, 0x01, 0x00, 0x00 });
    int isInBattleHookLength = 6;
    isInBattleJumpBackAddress = isInBattleHookAddress + isInBattleHookLength;

    DWORD isInDialogHookAddress = internalScan({ 0x8B, 0x41, 0x4C, 0x83, 0x78, 0x08, 0x00 });
    int isInDialogHookLength = 7;
    isInDialogJumpBackAddress = isInDialogHookAddress + isInDialogHookLength;

    DWORD isHeroSummonedHookAddress = internalScan({ 0xC6, 0x81, -1, 0x00, 0x00, 0x00, 0x01, 0x5E, 0x8B, 0xE5, 0x5D, 0xC3, 0x6B });
    int isHeroSummonedHookLength = 7;
    isHeroSummonedJumpBackAddress = isHeroSummonedHookAddress + isHeroSummonedHookLength;

    Hook((void*)heroHPHookAddress, heroHP, heroHPHookLength);
    Hook((void*)heroMaxHPHookAddress, heroMaxHP, heroMaxHPHookLength);
    Hook((void*)playerMPHookAddress, playerMP, playerMPHookLength);
    Hook((void*)numberBuffsHookAddress, numberOfBuffs, numberBuffsHookLength);
    Hook((void*)xCoorHookAddress, xCoordinate, xCoorHookLength);
    Hook((void*)yCoorHookAddress, yCoordinate, yCoorHookLength);
    Hook((void*)isInBattleHookAddress, isInBattle, isInBattleHookLength);
    Hook((void*)isInDialogHookAddress, isInDialog, isInDialogHookLength);
    Hook((void*)isHeroSummonedHookAddress, isHeroSummoned, isHeroSummonedHookLength);
    Hook((void*)xCoorToMoveHookAddress, xCoorToMove, xCoorToMoveHookLength);
    Hook((void*)yCoorToMoveHookAddress, yCoorToMove, yCoorToMoveHookLength);
    Hook((void*)playerHPHookAddress, playerHP, playerHPHookLength);

    while (true) {
        if ((GetAsyncKeyState(VK_F1) & 0x8000) &&
            (GetAsyncKeyState(VK_OEM_3) & 0x8000) &&
            (GetAsyncKeyState(VK_MENU) & 0x8000)) break;
        Sleep(50);
    }
    FreeLibraryAndExitThread((HMODULE)param, 0);
    return 0;
}

BOOL WINAPI DllMain(HINSTANCE hModule,
    DWORD  ul_reason_for_call,
    LPVOID lpReserved)
{
    switch (ul_reason_for_call)
    {
    case DLL_PROCESS_ATTACH: {
        CreateThread(0, 0, MainThread, hModule, 0, 0);
        break;
    }
    case DLL_THREAD_ATTACH: {
        break;
    }
    case DLL_THREAD_DETACH:
    case DLL_PROCESS_DETACH:
        break;
    }

    return TRUE;
}

