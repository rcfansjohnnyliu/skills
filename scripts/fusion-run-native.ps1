param([Parameter(Mandatory)][string]$Source, [Parameter(Mandatory)][string]$Job, [int]$FusionProcessId = 0)
$ErrorActionPreference='Stop'
Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public static class CadFusionWindow {
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr window);
    [DllImport("user32.dll")] public static extern bool BringWindowToTop(IntPtr window);
    [DllImport("user32.dll")] public static extern bool IsWindowEnabled(IntPtr window);
    [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr window, out uint process);
    [DllImport("user32.dll")] public static extern bool AttachThreadInput(uint current, uint target, bool attach);
    [DllImport("kernel32.dll")] public static extern uint GetCurrentThreadId();
    [DllImport("user32.dll")] public static extern void keybd_event(byte key, byte scan, uint flags, UIntPtr extra);
    public static bool IsForeground(uint wanted) {
        uint pid;
        GetWindowThreadProcessId(GetForegroundWindow(), out pid);
        return pid == wanted;
    }
    public static bool BringForeground(IntPtr window, uint wanted) {
        uint ignored;
        uint front = GetWindowThreadProcessId(GetForegroundWindow(), out ignored);
        uint caller = GetCurrentThreadId();
        bool attached = front != 0 && front != caller && AttachThreadInput(caller, front, true);
        try {
            BringWindowToTop(window);
            SetForegroundWindow(window);
        } finally {
            if (attached) AttachThreadInput(caller, front, false);
        }
        return IsForeground(wanted);
    }
    public static void Enter(uint wanted) {
        if (!IsForeground(wanted)) throw new InvalidOperationException("Fusion is not in foreground.");
        keybd_event(13, 0, 0, UIntPtr.Zero);
        keybd_event(13, 0, 2, UIntPtr.Zero);
    }
}
"@
$fusion = Get-Process -Name Fusion360 | Where-Object {
    $_.MainWindowHandle -ne 0 -and $_.MainWindowTitle -match 'Autodesk Fusion' -and
    ($FusionProcessId -eq 0 -or $_.Id -eq $FusionProcessId)
} | Where-Object {
    $candidate = [System.Windows.Automation.AutomationElement]::FromHandle($_.MainWindowHandle)
    $py = $candidate.FindFirst([System.Windows.Automation.TreeScope]::Descendants,
        [System.Windows.Automation.PropertyCondition]::new([System.Windows.Automation.AutomationElement]::NameProperty,'Py'))
    $py -and !$py.Current.IsOffscreen
} | Select-Object -First 1
if (!$fusion) { throw 'No authenticated Autodesk Fusion main window' }
$handle=$fusion.MainWindowHandle
if (![CadFusionWindow]::IsWindowEnabled($handle)) { throw 'Fusion main window disabled by modal dialog' }
if (![CadFusionWindow]::BringForeground($handle,$fusion.Id)) { throw 'Could not focus the Autodesk Fusion session' }
$window=[System.Windows.Automation.AutomationElement]::FromHandle($handle)
$scope=[System.Windows.Automation.TreeScope]::Descendants
$pyMode=$window.FindFirst($scope,[System.Windows.Automation.PropertyCondition]::new([System.Windows.Automation.AutomationElement]::NameProperty,'Py'))
if (!$pyMode -or $pyMode.Current.IsOffscreen) { throw 'Fusion Text Commands Python option unavailable' }
$pattern=$null
if ($pyMode.TryGetCurrentPattern([System.Windows.Automation.SelectionItemPattern]::Pattern,[ref]$pattern)) {
    if (!$pattern.Current.IsSelected) { $pattern.Select() }
} elseif ($pyMode.TryGetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern,[ref]$pattern)) {
    $pattern.Invoke()
} else {
    throw 'Fusion Python console radio button provides no supported invocation pattern'
}
$edit=$window.FindAll($scope,[System.Windows.Automation.PropertyCondition]::new([System.Windows.Automation.AutomationElement]::ClassNameProperty,'QLineEdit')) | Where-Object { !$_.Current.IsOffscreen -and $_.Current.AutomationId -match 'TextCo' } | Select-Object -First 1
if (!$edit) { throw 'Fusion Text Commands editor unavailable' }
$sourceLiteral=ConvertTo-Json -InputObject (Resolve-Path -LiteralPath $Source).Path -Compress
$jobLiteral=ConvertTo-Json -InputObject (Resolve-Path -LiteralPath $Job).Path -Compress
$line="import runpy, adsk.core, adsk.fusion; runpy.run_path($sourceLiteral)['process_job']($jobLiteral, adsk.core.Application.get(), adsk.core, adsk.fusion)"
$edit.SetFocus()
$pattern=$edit.GetCurrentPattern([System.Windows.Automation.ValuePattern]::Pattern)
$pattern.SetValue($line)
if ($pattern.Current.Value -ne $line) { throw 'Fusion Text Commands editor did not accept the exact job command' }
$focus=[System.Windows.Automation.AutomationElement]::FocusedElement
if ($focus.Current.ProcessId -ne $fusion.Id -or $focus.Current.AutomationId -ne $edit.Current.AutomationId) { throw 'Fusion Text Commands editor not focused' }
[CadFusionWindow]::Enter($fusion.Id)
Write-Output "Sent local fixture to Autodesk Fusion Python console PID=$($fusion.Id)"
