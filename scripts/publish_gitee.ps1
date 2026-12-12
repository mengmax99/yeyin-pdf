param(
    [string]$User = "max-zzz99",
    [string]$RepoPath = "yeyin-pdf",
    [string]$Tag = "v1.6.0"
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
$repo = $null
try {
    $repo = Invoke-RestMethod -Uri "$repoApi`?access_token=$token" -Method Get
    Write-Host "Repository exists: https://gitee.com/$User/$RepoPath"
} catch {
    $cnName = "$([char]0x9875)$([char]0x9690) PDF"
    $body = @{
        name = "Yeyin PDF $cnName"
        path = $RepoPath
        description = "Yeyin PDF $cnName - local-first PDF mosaic, redaction and watermark tool"
        private = $false
        auto_init = $false
    } | ConvertTo-Json -Compress
    $repo = Invoke-RestMethod -Method Post -Uri "https://gitee.com/api/v5/user/repos?access_token=$token" -Body ([Text.Encoding]::UTF8.GetBytes($body)) -ContentType "application/json; charset=utf-8"
    Write-Host "Created https://gitee.com/$User/$RepoPath"
}

if ($repo.private) {
    try {
        $patch = @{ name = $repo.name; private = $false } | ConvertTo-Json -Compress
        Invoke-RestMethod -Method Patch -Uri "$repoApi`?access_token=$token" -Body ([Text.Encoding]::UTF8.GetBytes($patch)) -ContentType "application/json; charset=utf-8" | Out-Null
        Write-Host "Repository is now public."
    } catch {
        Write-Host "Visibility update failed: $($_.Exception.Message)"
    }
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

$gh = "C:\Users\mengmax99\tools\gh-2.106.1\bin\gh.exe"
if (Test-Path $gh) {
    $token | & $gh secret set GITEE_TOKEN -R mengmax99/yeyin-pdf
    if ($LASTEXITCODE -eq 0) { Write-Host "Updated GitHub secret GITEE_TOKEN." }
}

$releaseApi = "https://gitee.com/api/v5/repos/$User/$RepoPath/releases"
$release = $null
try {
    $releases = @(Invoke-RestMethod -Uri "$releaseApi`?access_token=$token" -Method Get)
    $release = $releases | Where-Object { $_.tag_name -eq $Tag } | Select-Object -First 1
} catch {
    $release = $null
}

if (-not $release) {
    $body = @{
        tag_name = $Tag
        name = "Yeyin PDF $Tag"
        body = "Windows 便携版与 fnOS 安装包。Docker 离线镜像请从 GitHub Releases 下载：https://github.com/mengmax99/yeyin-pdf/releases"
        target_commitish = "main"
        prerelease = $false
    } | ConvertTo-Json -Compress
    $release = Invoke-RestMethod -Method Post -Uri "$releaseApi`?access_token=$token" -Body ([Text.Encoding]::UTF8.GetBytes($body)) -ContentType "application/json; charset=utf-8"
    Write-Host "Created release $Tag."
}

$existing = @($release.assets) | ForEach-Object { $_.name }
$uploadUrl = "https://gitee.com/api/v5/repos/$User/$RepoPath/releases/$($release.id)/attach_files?access_token=$token"
foreach ($path in @("dist/YeyinPDF-v1.6.0.exe", "pdfmosaic.fpk")) {
    if (-not (Test-Path $path)) {
        Write-Host "Skip missing $path"
        continue
    }
    $name = Split-Path $path -Leaf
    if ($existing -contains $name) {
        Write-Host "Asset already uploaded: $name"
        continue
    }
    & curl.exe -sS -X POST $uploadUrl -F "file=@$path"
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Upload failed: $name"
    } else {
        Write-Host "Uploaded $name"
    }
}

Write-Host "Release: https://gitee.com/$User/$RepoPath/releases/tag/$Tag"
$token = $null
[GC]::Collect()
