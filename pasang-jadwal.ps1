# Pasang jadwal Windows Task Scheduler: perbarui wallpaper saat login + setiap 45 menit.
# Jalankan sekali:  powershell -ExecutionPolicy Bypass -File .\pasang-jadwal.ps1
# Hapus jadwal:     powershell -ExecutionPolicy Bypass -File .\pasang-jadwal.ps1 -Hapus
param([switch]$Hapus)

$nama = "Sisa Waktu - wallpaper hitung mundur"
if ($Hapus) {
    Unregister-ScheduledTask -TaskName $nama -Confirm:$false
    "Jadwal '$nama' dihapus."
    return
}

$vbs = Join-Path $PSScriptRoot "jalankan.vbs"
$aksi = New-ScheduledTaskAction -Execute "wscript.exe" -Argument "`"$vbs`""
$saatLogin = New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME
$tiap45 = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Minutes 45)
$atur = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
        -ExecutionTimeLimit (New-TimeSpan -Minutes 10) -MultipleInstances IgnoreNew
Register-ScheduledTask -TaskName $nama -Action $aksi -Trigger $saatLogin, $tiap45 -Settings $atur `
        -Description "Perbarui wallpaper hitung mundur (saat login + tiap 45 menit)" -Force | Out-Null
Start-ScheduledTask -TaskName $nama
"Jadwal '$nama' terpasang dan sudah dijalankan sekali."
