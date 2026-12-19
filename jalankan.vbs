' Membuat ulang & memasang wallpaper tanpa jendela hitam.
' Dipanggil oleh Task Scheduler (lihat pasang-jadwal.ps1). Butuh "uv" (https://docs.astral.sh/uv/).
Set sh = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")
dir = fso.GetParentFolderName(WScript.ScriptFullName)
sh.CurrentDirectory = dir

' Cari uv: lewat PATH dulu, kalau tidak ada coba lokasi bawaan winget / installer resmi.
uv = "uv"
If sh.Run("cmd /c where uv >nul 2>nul", 0, True) <> 0 Then
    home = sh.ExpandEnvironmentStrings("%USERPROFILE%")
    cand = home & "\.local\bin\uv.exe"
    If fso.FileExists(cand) Then uv = cand
    pk = sh.ExpandEnvironmentStrings("%LOCALAPPDATA%") & "\Microsoft\WinGet\Packages"
    If fso.FolderExists(pk) Then
        For Each f In fso.GetFolder(pk).SubFolders
            If InStr(f.Name, "astral-sh.uv") = 1 And fso.FileExists(f.Path & "\uv.exe") Then uv = f.Path & "\uv.exe"
        Next
    End If
End If

sh.Run """" & uv & """ run --python 3.12 --with pillow """ & dir & "\buat_wallpaper.py""", 0, True
