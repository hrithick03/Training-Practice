param(
    [Parameter(Mandatory = $true)]
    [string]$AppName,

    [Parameter(Mandatory = $true)]
    [string]$ImageName,

    [int]$Port = 8000,
    [string]$ResourceGroup = "student-rg",
    [string]$EnvironmentName = "student-env",
    [string]$Location = "centralindia"
)

$subscriptionId = "00000000-0000-0000-0000-000000000001"
$baseUrl = "http://localhost:4577/subscriptions/$subscriptionId"

# 1. Create Resource Group (if not exists)
Write-Host "Ensuring Resource Group '$ResourceGroup' exists..."
$rgBody = @{ location = $Location } | ConvertTo-Json
Invoke-RestMethod -Method Put `
    -Uri "$baseUrl/resourcegroups/$ResourceGroup?api-version=2021-04-01" `
    -ContentType "application/json" `
    -Body $rgBody | Out-Null

# 2. Create Managed Environment (if not exists)
Write-Host "Ensuring Managed Environment '$EnvironmentName' exists..."
$envBody = @{ location = $Location; properties = @{} } | ConvertTo-Json -Depth 5
Invoke-RestMethod -Method Put `
    -Uri "$baseUrl/resourceGroups/$ResourceGroup/providers/Microsoft.App/managedEnvironments/$EnvironmentName?api-version=2023-05-01" `
    -ContentType "application/json" `
    -Body $envBody | Out-Null

# 3. Deploy Container App
Write-Host "Deploying Container App '$AppName' with image '$ImageName'..."
$environmentId = "/subscriptions/$subscriptionId/resourceGroups/$ResourceGroup/providers/Microsoft.App/managedEnvironments/$EnvironmentName"

$appBody = @{
    location = $Location
    properties = @{
        environmentId = $environmentId
        configuration = @{
            activeRevisionsMode = "Single"
            ingress = @{
                external = $true
                targetPort = $Port
                transport = "auto"
            }
        }
        template = @{
            containers = @(
                @{
                    name = $AppName
                    image = $ImageName
                    resources = @{
                        cpu = 0.5
                        memory = "1.0Gi"
                    }
                }
            )
        }
    }
} | ConvertTo-Json -Depth 10

$result = Invoke-RestMethod -Method Put `
    -Uri "$baseUrl/resourceGroups/$ResourceGroup/providers/Microsoft.App/containerApps/$AppName?api-version=2023-05-01" `
    -ContentType "application/json" `
    -Body $appBody

Write-Host "`nDeployed! Status:" $result.properties.runningStatus
Write-Host "Run 'docker ps' in WSL to see the assigned localhost port."
