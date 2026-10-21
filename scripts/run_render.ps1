# Keeps Windows awake while rendering, renders the remaining frames, then builds the MP4.
$sig = '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint esFlags);'
$k = Add-Type -MemberDefinition $sig -Name Power -Namespace Win32 -PassThru
$k::SetThreadExecutionState([uint32]"0x80000001") | Out-Null   # ES_CONTINUOUS | ES_SYSTEM_REQUIRED
$B = 'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe'
$R = 'C:\Users\disha\movie\renders'
Get-ChildItem "$R\test1\frame_*.png" | Where-Object { $_.Length -lt 1000 } | Remove-Item -Force
& $B --background 'C:\Users\disha\movie\scenes\test1_politician.blend' --python 'C:\Users\disha\movie\scripts\render_all.py' *> "$R\render_log.txt"
& $B --background --python 'C:\Users\disha\movie\scripts\make_mp4.py' *> "$R\mp4_log.txt"
$k::SetThreadExecutionState([uint32]"0x80000000") | Out-Null
