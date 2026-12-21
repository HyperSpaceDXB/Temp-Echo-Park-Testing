# Windows PowerShell 5.1 has no Process.Kill(entireProcessTree).
# Put each child in a kill-on-close job before its first instruction.
function Get-ParkDeadline([string]$StopAt) {
    $t = [datetime]::ParseExact($StopAt, 'HH:mm', [Globalization.CultureInfo]::InvariantCulture)
    return [datetime]::Today.Add($t.TimeOfDay)
}

function Initialize-ParkProcess([string]$Scratch) {
    if ('ParkTree' -as [type]) { return }
    New-Folder $Scratch
    $oldTemp, $oldTmp = $env:TEMP, $env:TMP
    try {
        $env:TEMP = $env:TMP = $Scratch
        Add-Type -TypeDefinition @'
using System;
using System.ComponentModel;
using System.Diagnostics;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;

public sealed class ParkTree : IDisposable {
    [StructLayout(LayoutKind.Sequential)]
    struct Startup {
        public int size;
        public IntPtr reserved, desktop, title;
        public int x,y,w,h,cols,rows,fill,flags;
        public short show, length;
        public IntPtr buffer, input, output, error;
    }
    [StructLayout(LayoutKind.Sequential)]
    struct Child { public IntPtr process, thread; public int pid, tid; }
    const string K = "kernel32.dll";
    [DllImport(K, SetLastError=true)] static extern IntPtr CreateJobObject(IntPtr sa, string name);
    [DllImport(K, SetLastError=true)] static extern bool SetInformationJobObject(IntPtr job, int type, byte[] data, int size);
    [DllImport(K, SetLastError=true)] static extern bool AssignProcessToJobObject(IntPtr job, IntPtr process);
    [DllImport(K, SetLastError=true, CharSet=CharSet.Unicode)]
    static extern bool CreateProcess(string app, StringBuilder cmd, IntPtr pa, IntPtr ta, bool inherit,
        int flags, IntPtr env, string cwd, ref Startup si, out Child child);
    [DllImport(K, SetLastError=true)] static extern uint ResumeThread(IntPtr thread);
    [DllImport(K)] static extern bool TerminateProcess(IntPtr process, int code);
    [DllImport(K)] static extern bool CloseHandle(IntPtr handle);
    static void Check(bool ok) { if (!ok) throw new Win32Exception(); }

    IntPtr job;
    public Process Root { get; private set; }
    public ParkTree(string exe, string args, string cwd, string log) {
        var si = new Startup { size = Marshal.SizeOf(typeof(Startup)) };
        Child child = new Child();
        try {
            job = CreateJobObject(IntPtr.Zero, null);
            Check(job != IntPtr.Zero);
            // JOBOBJECT_EXTENDED_LIMIT_INFORMATION.BasicLimitInformation.LimitFlags
            byte[] limits = new byte[IntPtr.Size == 8 ? 144 : 112];
            BitConverter.GetBytes(0x2000).CopyTo(limits, 16);
            Check(SetInformationJobObject(job, 9, limits, limits.Length));
            bool capture = !String.IsNullOrEmpty(log);
            using (var file = capture ? new FileStream(log, FileMode.CreateNew, FileAccess.Write,
                        FileShare.Read | FileShare.Inheritable) : null) {
                if (capture) {
                    si.flags = 0x100; // STARTF_USESTDHANDLES, no interactive input
                    si.output = si.error = file.SafeFileHandle.DangerousGetHandle();
                }
                var line = new StringBuilder("\"" + exe + "\" " + args);
                Check(CreateProcess(exe, line, IntPtr.Zero, IntPtr.Zero, capture,
                    4 | (capture ? 0x08000000 : 0), IntPtr.Zero, cwd, ref si, out child));
            }
            Check(AssignProcessToJobObject(job, child.process));
            Root = Process.GetProcessById(child.pid);
            var handle = Root.Handle; // Keep the exit code even for a very short script.
            Check(ResumeThread(child.thread) != uint.MaxValue);
        } catch {
            if (child.process != IntPtr.Zero) TerminateProcess(child.process, 1);
            Dispose();
            throw;
        } finally {
            if (child.thread != IntPtr.Zero) CloseHandle(child.thread);
            if (child.process != IntPtr.Zero) CloseHandle(child.process);
        }
    }
    public void Dispose() {
        if (job != IntPtr.Zero) { CloseHandle(job); job = IntPtr.Zero; }
        if (Root != null) { Root.WaitForExit(); Root.Dispose(); Root = null; }
    }
}
'@
    } finally { $env:TEMP = $oldTemp; $env:TMP = $oldTmp }
}
