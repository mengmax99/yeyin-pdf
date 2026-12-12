param(
    [string]$User = "max-zzz99",
    [string]$RepoPath = "yeyin-pdf"
)

$secure = Read-Host "Gitee access token (input hidden)" -AsSecureString
$ptr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure)
$token = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($ptr)
[Runtime.InteropServices.Marshal]::ZeroFreeBSTR($ptr)
if (-not $token) { throw "No token provided." }

$me = Invoke-RestMethod -Uri "https://gitee.com/api/v5/user?access_token=$token" -Method Get
$User = $me.login
if (-not $User) { throw "Gitee token is invalid or cannot read the account." }
Write-Host "Gitee account: $User"

$repoApi = "https://gitee.com/api/v5/repos/$User/$RepoPath"
$exists = $false
try {
    Invoke-RestMethod -Uri "$repoApi`?access_token=$token" -Method Get | Out-Null
    $exists = $true
    Write-Host "Repository exists: https://gitee.com/$User/$RepoPath"
} catch {
    $exists = $false
}

if (-not $exists) {
    $cnName = "$([char]0x9875)$([char]0x9690) PDF"
    $body = @{
        name = "Yeyin PDF $cnName"
        path = $RepoPath
        description = "Yeyin PDF $cnName - local-first PDF mosaic, redaction and watermark tool"
        private = $false
        auto_init = $false
    } | ConvertTo-Json -Compress
    $bodyBytes = [Text.Encoding]::UTF8.GetBytes($body)
    Invoke-RestMethod -Method Post -Uri "https://gitee.com/api/v5/user/repos?access_token=$token" -Body $bodyBytes -ContentType "application/json; charset=utf-8" | Out-Null
    Write-Host "Created https://gitee.com/$User/$RepoPath"
}

$remotes = @(git remote)
if ($remotes -contains "gitee") {
    git remote remove gitee | Out-Null
}
git remote add gitee "https://gitee.com/$User/$RepoPath.git"
if ($LASTEXITCODE -ne 0) { throw "git remote add failed." }

$pushUrl = "https://${User}:${token}@gitee.com/${User}/${RepoPath}.git"
git -c credential.helper= push "$pushUrl" main
if ($LASTEXITCODE -ne 0) { throw "git push main failed." }
git -c credential.helper= push "$pushUrl" --tags
if ($LASTEXITCODE -ne 0) { throw "git push tags failed." }

$token = $null
[GC]::Collect()
