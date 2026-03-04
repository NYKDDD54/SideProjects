from ahk import AHK
from ctypes import *
from ctypes import wintypes as w
from ahk.directives import UseHook
import time
from win32.lib import win32con
import mmap
import struct
import pefile
import sys
import win32gui

directives = [
    UseHook(apply_to_hotkeys_process=True)
]
ahk = AHK(directives=directives, version="v1")

PROCESS_ALL_ACCESS = win32con.PROCESS_ALL_ACCESS
PAGE_READWRITE = win32con.PAGE_READWRITE
MAX_PATH = win32con.MAX_PATH
MEM_COMMIT = win32con.MEM_COMMIT
MEM_RESERVE = win32con.MEM_RESERVE
MEM_RELEASE = win32con.MEM_RELEASE
GWLP_HINSTANCE = -6

LPTHREAD_START_ROUTINE = WINFUNCTYPE(w.DWORD, w.LPVOID)
k32_dll = WinDLL("kernel32")
user32_dll = WinDLL("user32")
hKernel32 = k32_dll.GetModuleHandleW("kernel32.dll")
dll_path = r"C:\Users\User\source\repos\Dll1\Debug\Dll1.dll"
pe = pefile.PE(dll_path)

class ProcessInfo:
    def __init__(self):
        self.processID = None
        self.hWnd = None
        self.processHandle = None
        self.baseAddress = None
        self.title = None
        self.dll_base = None
        self.baseAddr = None
        self.buffsApplying = None
        self.getInfo()
        
    def getInfo(self):
        self.processID, self.hWnd = getPIDhWND()
        self.processHandle = openProcess(self.processID)
        self.baseAddress = getWindowLongW(self.hWnd)
        self.title = win32gui.GetWindowText(self.hWnd)

    def update(self, baseAddr):
        self.heroHP = readProcessMemory(self.processHandle, baseAddr.heroHP, c_ulong()).value
        self.heroMaxHP = readProcessMemory(self.processHandle, baseAddr.heroMaxHP, c_ulong()).value
        self.playerHP_addr_ingame = readProcessMemory(self.processHandle, baseAddr.playerHP, c_ulong())
        self.playerHP = readProcessMemory(self.processHandle, (self.playerHP_addr_ingame.value + 0x74), c_ulong()).value
        self.playerMaxHP = readProcessMemory(self.processHandle, (self.playerHP_addr_ingame.value + 0x78), c_ulong()).value
        self.playerMP = readProcessMemory(self.processHandle, baseAddr.playerMP, c_ulong()).value
        self.numberBuffs = readProcessMemory(self.processHandle, baseAddr.numberBuffs, c_ulong()).value
        self.xCoor = readProcessMemory(self.processHandle, baseAddr.xCoor, c_ulong()).value
        self.yCoor = readProcessMemory(self.processHandle, baseAddr.yCoor, c_ulong()).value
        self.isInBattle_ulong = readProcessMemory(self.processHandle, baseAddr.isInBattle, c_ulong())
        self.isInBattle = c_byte(self.isInBattle_ulong.value & 0xFF).value
        self.isInDialog_addr_ingame = readProcessMemory(self.processHandle, baseAddr.isInDialog, c_ulong())
        self.isInDialog_ulong = readProcessMemory(self.processHandle, self.isInDialog_addr_ingame.value, c_ulong())
        self.isInDialog = c_byte(self.isInDialog_ulong.value & 0xFF).value
        self.isHeroSummoned_addr_ingame = readProcessMemory(self.processHandle, baseAddr.is_HeroSummoned, c_ulong())
        self.isHeroSummoned_ulong = readProcessMemory(self.processHandle, self.isHeroSummoned_addr_ingame.value, c_ulong())
        self.isHeroSummoned = c_byte(self.isHeroSummoned_ulong.value & 0xFF).value
        self.xCoor_ToMove_addr_ingame = readProcessMemory(self.processHandle, baseAddr.xCoor_ToMove, c_void_p())
        self.yCoor_ToMove_addr_ingame = readProcessMemory(self.processHandle, baseAddr.yCoor_ToMove, c_void_p())

class Offsets:
    def __init__(self, pe, dll_base):
        symbol_map = {
            b"hero_HP": "heroHP",
            b"hero_MaxHP": "heroMaxHP",
            b"player_HP": "playerHP",
            b"player_MP": "playerMP",
            b"number_buffs": "numberBuffs",
            b"x_coordinate": "xCoor",
            b"y_coordinate": "yCoor",
            b"is_InBattle": "isInBattle",
            b"is_InDialog": "isInDialog",
            b"is_HeroSummoned": "is_HeroSummoned",
            b"xCoor_ToMove": "xCoor_ToMove",
            b"yCoor_ToMove": "yCoor_ToMove",
        }
        for exp in pe.DIRECTORY_ENTRY_EXPORT.symbols:
            if exp.name in symbol_map:
                variable_addr_in_dll = exp.address + dll_base
                setattr(self, symbol_map[exp.name], variable_addr_in_dll)

def openProcess(processID):
    return k32_dll.OpenProcess(PROCESS_ALL_ACCESS, False, processID)

def getWindowLongW(hWnd):
    return user32_dll.GetWindowLongW(hWnd, GWLP_HINSTANCE)

def readProcessMemory(processHandle, addressToRead, data, offsets=[]):
    k32_dll.ReadProcessMemory.argtypes = (w.HANDLE, w.LPCVOID, w.LPVOID,
                                           c_size_t, POINTER(c_size_t))
    k32_dll.ReadProcessMemory.restype = w.DWORD
    if offsets:
        for offset in offsets:
            addressToRead = addressToRead + offset
            k32_dll.ReadProcessMemory(processHandle, addressToRead, byref(data),
                               sizeof(data), byref(c_ulong()))
            addressToRead = data.value
    else:
        k32_dll.ReadProcessMemory(processHandle, addressToRead, byref(data),
                               sizeof(data), byref(c_ulong()))
    return data

def virtualAllocEx(processHandle):
    return k32_dll.VirtualAllocEx(processHandle, 0, MAX_PATH, MEM_COMMIT | MEM_RESERVE, PAGE_READWRITE)

def virtualFreeEx(processHandle, memAllocAddr):
    return k32_dll.VirtualFreeEx(processHandle, memAllocAddr, 0, MEM_RELEASE)

def writeProcessMemory(processHandle, memAllocAddr, dataToWrite, dataSize):
    k32_dll.WriteProcessMemory.argtypes = (w.HANDLE, w.LPVOID, w.LPCVOID, c_size_t, w.LPVOID)
    k32_dll.WriteProcessMemory.restype = w.BOOL
    return k32_dll.WriteProcessMemory(processHandle, memAllocAddr, dataToWrite, dataSize, 0)

def loadLibraryW():
    return k32_dll.LoadLibraryW()

def freeLibrary(processHandle, handle_lib):
    k32_dll.FreeLibrary.argtypes = (w.HANDLE,)
    freeLibAddr = k32_dll.GetProcAddress(hKernel32, b"FreeLibrary")
    hThread = k32_dll.CreateRemoteThread(processHandle, None, 0, freeLibAddr, handle_lib, 0, None)
    k32_dll.WaitForSingleObject(hThread, 0xFFFFFFFF)
    exit_code = w.DWORD()
    k32_dll.GetExitCodeThread(hThread, byref(exit_code))
    print("Free Library returned: ",exit_code.value)

def getProcAddress(hModule, funcName):
    k32_dll.GetModuleHandleW.argtypes = (w.LPCWSTR,)
    k32_dll.GetModuleHandleW.restype = w.HMODULE
    k32_dll.GetProcAddress.argtypes = (w.HMODULE, c_char_p)
    k32_dll.GetProcAddress.restype  = w.LPVOID
    loadlib_addr =  k32_dll.GetProcAddress(hModule, funcName)
    if not loadlib_addr:
        raise WinError(get_last_error())
    return loadlib_addr

def createRemoteThread(processHandle, memAllocAddr, loadLibAddr):
    k32_dll.CreateRemoteThread.argtypes = (w.HANDLE, w.LPVOID, c_size_t, w.LPVOID, w.LPVOID, w.DWORD, w.LPDWORD)
    k32_dll.CreateRemoteThread.restype = w.HANDLE
    return k32_dll.CreateRemoteThread(processHandle, None, 0, loadLibAddr, memAllocAddr, 0, None)

def closeHandle(threadHandle):
    return k32_dll.CloseHandle(threadHandle)

def getPIDhWND():
    activeWindow = ahk.active_window
    processID = activeWindow.get_pid()
    hWnd = int(activeWindow.id, 16)
    return processID, hWnd

def main():
    for window in windows:
        mm = mmap.mmap(-1, 4, tagname="base_address")
        mm.seek(0)
        mm.write(struct.pack("I", window.baseAddress))
        memAllocAddr = virtualAllocEx(window.processHandle)
        print(f"Enter number of buffs applying for {window.title}: ")
        window.buffsApplying = int(input())

        print(f"Base Address: {window.baseAddress}\nProcess Handle: {window.processHandle}\nMem Alloc: {hex(memAllocAddr)}\nDone")
        isWritten = writeProcessMemory(window.processHandle, memAllocAddr, dll_path, (len(dll_path) + 1)*2)
        print("DLL Injected:", bool(isWritten))

        loadLibAddr = getProcAddress(hKernel32, b"LoadLibraryW")

        threadHandle = createRemoteThread(window.processHandle, memAllocAddr, loadLibAddr)

        k32_dll.WaitForSingleObject(threadHandle, 0xFFFFFFFF)
        exit_code = w.DWORD(0)
        if not k32_dll.GetExitCodeThread(threadHandle, byref(exit_code)):
            raise WinError(get_last_error())

        window.dll_base = exit_code.value
        print("remote thread exit code:", window.dll_base)
        # if 0 => LoadLibraryW failed
        if exit_code.value == 0:
            print("LoadLibraryW failed in the remote process.")
        else:
            print("DLL should be loaded at remote base addr:", hex(window.dll_base))

        window.baseAddr = Offsets(pe, window.dll_base)

    print("Hero HP:")
    print("Player HP:")
    print("Player MP:")
    print("Buffs count:")
    print("X: Y: ")
    print("Is in Battle:")
    print(f"Is Window {(windows.index(window) + 1)} hero summoned:")
    print("Is in dialog:")
    global break_loop
    break_loop = 0
    while not break_loop:
        for window in windows:
            window.update(window.baseAddr)
            if window == windows[0]: # Only first window is the leader and will move
                if not window.isInBattle and not window.isInDialog:
                    writeProcessMemory(window.processHandle, window.xCoor_ToMove_addr_ingame, byref(c_ubyte(0x2D)), sizeof(c_ubyte))
                    writeProcessMemory(window.processHandle, window.yCoor_ToMove_addr_ingame, byref(c_ubyte(0x4F)), sizeof(c_ubyte))
                    time.sleep(0.4)
                    writeProcessMemory(window.processHandle, window.xCoor_ToMove_addr_ingame, byref(c_ubyte(0x2E)), sizeof(c_ubyte))
                    writeProcessMemory(window.processHandle, window.yCoor_ToMove_addr_ingame, byref(c_ubyte(0x4F)), sizeof(c_ubyte))
                    time.sleep(0.4)

            if window.isInBattle:
                time.sleep(0.15)
            
            if window.heroHP and window.heroMaxHP:
                if (window.heroHP/window.heroMaxHP) < 0.5:
                    ahk.control_send(keys="{F8}", title=f'ahk_pid {window.processID}')
                    time.sleep(0.15)

            if window.playerHP and window.playerMaxHP:
                if (window.playerHP/window.playerMaxHP) < 0.7:
                    ahk.control_send(keys="{F9}", title=f'ahk_pid {window.processID}')
                    time.sleep(0.15)
                if "Sandbox0" in window.title:
                    if (window.playerHP/window.playerMaxHP) < 0.7:
                        ahk.control_send(keys="{F9}", title=f'ahk_pid {window.processID}')
                        ahk.control_send(keys="{F10}", title=f'ahk_pid {window.processID}')
                        time.sleep(0.15)
                    
            if window.playerMP:
                if window.playerMP < 100:
                    ahk.control_send(keys="{F7}", title=f'ahk_pid {window.processID}')
                    time.sleep(0.15)

            while not window.isHeroSummoned and not window.isInBattle:
                if window.isInDialog:
                    ahk.control_click("L", control="x790 y390", title=f'ahk_pid {window.processID}')
                    window.isInDialog_ulong = readProcessMemory(window.processHandle, window.isInDialog_addr_ingame.value, c_ulong())
                    window.isInDialog = c_byte(window.isInDialog_ulong.value & 0xFF).value

                sys.stdout.write("\033[2F")
                sys.stdout.write("\033[K")
                print(f"Is Window {(windows.index(window) + 1)} hero summoned: {bool(window.isHeroSummoned)}")
                sys.stdout.write("\033[K")
                print(f"Is in dialog: {bool(window.isInDialog)}")
                time.sleep(0.5)
                ahk.set_send_mode("InputThenPlay")
                ahk.control_click("L", control="x167 y973", title=f'ahk_pid {window.processID}') #hero page
                time.sleep(0.5)
                ahk.control_click("L", control="x343 y370", title=f'ahk_pid {window.processID}')#fatique x345 y275
                time.sleep(0.5)
                ahk.control_click("L", control="x55 y400", title=f'ahk_pid {window.processID}')#1st hero x60 y305
                time.sleep(0.5)
                ahk.control_click("L", control="x42 y345", title=f'ahk_pid {window.processID}')#summon x45 y250
                time.sleep(0.5)
                ahk.key_press("Esc")
                window.update(window.baseAddr)
                window.isHeroSummoned_ulong = readProcessMemory(window.processHandle, window.isHeroSummoned_addr_ingame.value, c_ulong())
                window.isHeroSummoned = c_byte(window.isHeroSummoned_ulong.value & 0xFF).value
                
                time.sleep(1)

            if window.numberBuffs < window.buffsApplying:
                ahk.control_send(keys="{F4}{F5}{F6}", title=f'ahk_pid {window.processID}')
                time.sleep(0.5)

            sys.stdout.write("\033[8F")
            sys.stdout.write("\033[K")
            print(f"Hero HP: {window.heroHP} / {window.heroMaxHP}")
            sys.stdout.write("\033[K")
            print(f"Player HP: {window.playerHP} / {window.playerMaxHP}")
            sys.stdout.write("\033[K")
            print(f"Player MP: {window.playerMP}")
            sys.stdout.write("\033[K")
            print(f"Buffs count: {window.numberBuffs}")
            sys.stdout.write("\033[K")
            print(f"X: {window.xCoor}, Y: {window.yCoor}")
            sys.stdout.write("\033[K")
            print(f"Is in battle: {bool(window.isInBattle)}")
            sys.stdout.write("\033[K")
            print(f"Is Window {(windows.index(window) + 1)} hero summoned: {bool(window.isHeroSummoned)}")
            sys.stdout.write("\033[K")
            print(f"Is in dialog: {bool(window.isInDialog)}")

    return
    # freeLibrary(window1.processHandle, exit_code.value)
    # if threadHandle:
    #     isThreadHandleClosed = closeHandle(threadHandle)
    #     print("Thread Handle Closed: ",isThreadHandleClosed)
    #     threadHandle = 0

    # isVirtualFree = virtualFreeEx(window1.processHandle, memAllocAddr)
    # print("Memory freed:", bool(isVirtualFree))
    # ahk.mouse_move(1030,630)
    # win.click(1030,630, button="L")
    # ahk.click(1030,630, button="L")
    # ahk.control_click("L", control="x1030 y630", title=winTitle)

    # isProcHandleClosed = closeHandle(window1.processHandle)
    # if isProcHandleClosed:
    #     print("Process Handle Closed:", isProcHandleClosed)
    #     window1.processHandle = 0

def breakLoop():
    global break_loop
    break_loop = 1

def getWindowInfo():
    new_window = ProcessInfo()
    windows.append(new_window)
    ahk.msg_box(f"getInfo Executed\nBase Address: {new_window.baseAddress}\nProcess Handle: {new_window.processHandle}")

windows: list[ProcessInfo] = []
ahk.add_hotkey("^!a", getWindowInfo)
ahk.add_hotkey("^!Numpad1", main)
ahk.add_hotkey("!Esc", breakLoop)
ahk.start_hotkeys()
ahk.block_forever()