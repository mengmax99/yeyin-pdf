param(
    [string]$User = "max-zzz99",
    [string]$RepoPath = "yeyin-pdf"
)

$ErrorActionPreference = "Stop"

$secure = Read-Host "Gitee access token (input hidden)" -AsSecureString
$ptr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure)
$token = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($ptr)
[Runtime.InteropServices.Marshal]::ZeroFreeBSTR($ptr)

$me = Invoke-RestMethod -Uri "https://gitee.com/api/v5/user?access_token=$token" -Method Get
$User = $me.login
if (-not $User) { throw "Gitee token is invalid or cannot read the account." }
Write-Host "Gitee account: $User"

$cnName = "$([char]0x9875)$([char]0x9690) PDF"
$body = @{
    name = "Yeyin PDF $cnName"
    path = $RepoPath
    description = "Yeyin PDF $cnName - local-first PDF mosaic, redaction and watermark tool"
    private = $false
    auto_init = $false
} | ConvertTo-Json -Compress
$bodyBytes = [Text.Encoding]::UTF8.GetBytes($body)

try {
    Invoke-RestMethod -Method Post -Uri "https://gitee.com/api/v5/user/repos?access_token=$token" -Body $bodyBytes -ContentType "application/json; charset=utf-8" | Out-Null
    Write-Host "Created https://gitee.com/$User/$RepoPath"
} catch {
    Write-Host "Repository create skipped: $($_.Exception.Message)"
}

git remote remove gitee 2>$null
git remote add gitee "https://gitee.com/$User/$RepoPath.git"

$pushUrl = "https://${User}:${token}@gitee.com/${User}/${RepoPath}.git"
git -c credential.helper= push "$pushUrl" main
git -c credential.helper= push "$pushUrl" --tags

$token = $null
[GC]::Collect()
