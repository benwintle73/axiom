#!/bin/bash
# Rents one Windows computer in your own Amazon account to export the game, and lets the builder give it work. Paste into AWS CloudShell:  start.sh KEY      To remove everything:  start.sh KEY stop
# One r7i.xlarge (4 cores, 32 GB) with a 220 GB disk, about US$0.45 an hour. It deletes itself, disk included, when the work is done, and after 30 hours whatever happens.
set -euo pipefail; trap 'echo; echo "It stopped before the end. Please send Claude a photo of this window."' ERR; export AWS_DEFAULT_REGION=us-east-1 AWS_PAGER=; T=${1:-}; [[ $T =~ ^[0-9a-f]{32}$ ]] || { echo "The key at the end of the line is missing. Copy the whole line again."; exit 1; }
B=mercer-build-$(printf %s "$T" | sha256sum | cut -c1-20); R=mercer-build; mine() { aws ec2 describe-instances --filters Name=tag:Name,Values=$R Name=instance-state-name,Values=pending,running,stopping,stopped --query 'Reservations[].Instances[].InstanceId' --output text; }
if [ "${2:-}" = stop ]; then for i in $(mine); do aws ec2 terminate-instances --instance-ids $i > /dev/null; echo "Removed $i"; done; aws s3 rb s3://$B --force > /dev/null 2>&1 || true; echo "Everything is off. Nothing more is charged."; exit 0; fi
I=$(mine); P=$HOME/.mercer-password
if [ -z "$I" ]; then
  echo "1 of 4  A place for the files"
  aws s3api head-bucket --bucket $B > /dev/null 2>&1 || aws s3api create-bucket --bucket $B > /dev/null
  aws s3api put-public-access-block --bucket $B --public-access-block-configuration BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=false,RestrictPublicBuckets=false
  for n in 1 2 3 4 5 6; do aws s3api put-bucket-policy --bucket $B --policy "{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Principal\":\"*\",\"Action\":[\"s3:GetObject\",\"s3:PutObject\"],\"Resource\":\"arn:aws:s3:::$B/$T/*\",\"Condition\":{\"Bool\":{\"aws:SecureTransport\":\"true\"}}}]}" 2>/tmp/e && break; sleep 5; [ $n = 6 ] && { cat /tmp/e; exit 1; }; done
  aws s3api put-bucket-lifecycle-configuration --bucket $B --lifecycle-configuration '{"Rules":[{"ID":"tidy","Status":"Enabled","Filter":{"Prefix":""},"Expiration":{"Days":7},"AbortIncompleteMultipartUpload":{"DaysAfterInitiation":1}}]}' > /dev/null
  echo "2 of 4  Letting you see its screen"
  aws iam get-role --role-name $R > /dev/null 2>&1 || aws iam create-role --role-name $R --assume-role-policy-document '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Service":"ec2.amazonaws.com"},"Action":"sts:AssumeRole"}]}' > /dev/null
  aws iam attach-role-policy --role-name $R --policy-arn arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore
  aws iam get-instance-profile --instance-profile-name $R > /dev/null 2>&1 || { aws iam create-instance-profile --instance-profile-name $R > /dev/null; aws iam add-role-to-instance-profile --instance-profile-name $R --role-name $R; }
  V=$(aws ec2 describe-vpcs --filters Name=is-default,Values=true --query 'Vpcs[0].VpcId' --output text); [ "$V" != None ] || V=$(aws ec2 create-default-vpc --query Vpc.VpcId --output text)
  G=$(aws ec2 describe-security-groups --filters Name=group-name,Values=$R Name=vpc-id,Values=$V --query 'SecurityGroups[0].GroupId' --output text); [ "$G" != None ] || G=$(aws ec2 create-security-group --group-name $R --description "nothing may come in" --vpc-id $V --query GroupId --output text)
  echo "3 of 4  The Windows computer"
  W="Mr$(openssl rand -hex 6)-K7"; (umask 077; echo "$W" > $P)
  A=$(aws ssm get-parameter --name /aws/service/ami-windows-latest/Windows_Server-2022-English-Full-Base --query Parameter.Value --output text)
  cat > /tmp/user-data <<'U'
<powershell>
net user Administrator '@W@'
New-Item -ItemType Directory -Force C:\m | Out-Null
@'
$u = '@U@'; $ProgressPreference = 'SilentlyContinue'; [Net.ServicePointManager]::SecurityProtocol = 'Tls12'
$k = New-Object Security.Cryptography.RSACryptoServiceProvider; $k.FromXmlString('<RSAKeyValue><Modulus>5cVuxGyu6fmaWz1IsuXgCeOepUd/hu34B5uuE06jpNjgehXHBUWP6J8yHizuDJJU82LcQaaPmAeuxMbhY6z6WPxlTTZBvsjMyrgRIZHdBl8jJ5ToEUadWAvCPvJjInWeBLFG6nK4Fh8tDI67bQaln363P3uAQ0BV9IuY7eYgtkAi6DcU4ho7sVAfG3uKxB5/wGahlpbM+hmP/rw1E+S1Ct5w9lHhPO98wtCYE5KJsYmlCuJtyLcQzlGMC5Hh7w8InaHhwclTDS9SnFgvGlA5k9FLuiZ36Zyh3PqYNid7nXR2mCUeViyj8Qqskf/K7k6aLUYMueDkSVWNGa+eB7c3nQ==</Modulus><Exponent>AQAB</Exponent></RSAKeyValue>')
function Put($n, $f) { try { Invoke-WebRequest -UseBasicParsing -Method Put -Uri "$u/$n" -InFile $f -ContentType 'text/plain' -TimeoutSec 120 | Out-Null } catch { } }
$n = 1; if (Test-Path C:\m\n) { $n = [int](Get-Content C:\m\n) }
"up $(Get-Date -Format o) $env:COMPUTERNAME next $n" | Out-File -Encoding ascii C:\m\hello.txt; Put 'hello.txt' C:\m\hello.txt
while ($true) {
  try { $r = Invoke-WebRequest -UseBasicParsing -Uri "$u/cmd/$n" -TimeoutSec 30; $t = $r.Content; if ($t -is [byte[]]) { $t = [Text.Encoding]::ASCII.GetString($t) } } catch { Start-Sleep 6; continue }
  $s, $b = $t.Trim() -split '\s+'; $ok = $false
  try { $ok = $k.VerifyData([Text.Encoding]::ASCII.GetBytes("${n}:$b"), 'SHA256', [Convert]::FromBase64String($s)) } catch { }
  if (-not $ok) { Start-Sleep 20; continue }
  Set-Content C:\m\n ($n + 1); [IO.File]::WriteAllBytes("C:\m\c$n.ps1", [Convert]::FromBase64String($b))
  $p = Start-Process powershell -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File C:\m\c$n.ps1" -PassThru -WindowStyle Hidden -RedirectStandardOutput "C:\m\o$n.txt" -RedirectStandardError "C:\m\e$n.txt"; $h = $p.Handle
  $d = $p.WaitForExit(600000); $x = 'still running'; if ($d) { $x = $p.ExitCode }
  try { (Get-Content -Raw "C:\m\o$n.txt" -ErrorAction SilentlyContinue), (Get-Content -Raw "C:\m\e$n.txt" -ErrorAction SilentlyContinue), "EXIT $x" | Out-File -Encoding utf8 "C:\m\r$n.txt" } catch { "EXIT $x (output in use)" | Out-File -Encoding utf8 "C:\m\r$n.txt" }
  Put "out/$n" "C:\m\r$n.txt"; $n++
}
'@ | Out-File -Encoding utf8 C:\m\agent.ps1
$a = New-ScheduledTaskAction -Execute powershell -Argument '-NoProfile -ExecutionPolicy Bypass -File C:\m\agent.ps1'
$o = New-ScheduledTaskSettingsSet -ExecutionTimeLimit 0 -RestartCount 999 -RestartInterval (New-TimeSpan -Minutes 1)
Register-ScheduledTask agent -Action $a -Trigger (New-ScheduledTaskTrigger -AtStartup) -User SYSTEM -RunLevel Highest -Settings $o -Force; Start-ScheduledTask agent
$e = New-ScheduledTaskAction -Execute shutdown -Argument '/s /f /t 60'
Register-ScheduledTask end -Action $e -Trigger (New-ScheduledTaskTrigger -Once -At (Get-Date).AddHours(30)) -User SYSTEM -RunLevel Highest -Settings (New-ScheduledTaskSettingsSet -StartWhenAvailable) -Force
</powershell>
U
  sed -i "s|@W@|$W|g; s|@U@|https://$B.s3.amazonaws.com/$T|g" /tmp/user-data
  for k in 1 2 3 4 5 6 7 8; do for t in r7i.xlarge r6i.xlarge m7i.xlarge; do I=$(aws ec2 run-instances --image-id $A --instance-type $t --iam-instance-profile Name=$R --network-interfaces "DeviceIndex=0,AssociatePublicIpAddress=true,Groups=$G" --user-data file:///tmp/user-data --metadata-options HttpTokens=required --instance-initiated-shutdown-behavior terminate --block-device-mappings 'DeviceName=/dev/sda1,Ebs={VolumeSize=220,VolumeType=gp3,Throughput=250,DeleteOnTermination=true}' --tag-specifications "ResourceType=instance,Tags=[{Key=Name,Value=$R}]" --query 'Instances[0].InstanceId' --output text 2>/tmp/e) && break 2; I=; grep -qE "Invalid IAM|InvalidParameterValue.*[Pp]rofile" /tmp/e && break; done; sleep 6; done; rm -f /tmp/user-data
  [ -n "$I" ] || { echo; echo "Amazon said no. Please send a photo of this:"; cat /tmp/e; exit 1; }
fi
echo "4 of 4  Waiting until Windows is up (about 5 minutes)"; for i in $(seq 80); do [ "$(aws ssm describe-instance-information --filters Key=InstanceIds,Values=$I --query 'InstanceInformationList[0].PingStatus' --output text 2>/dev/null)" = Online ] && break; printf .; sleep 8; done
echo; echo; echo "  DONE. The computer is running."; echo; echo "  Computer:  $I"; echo "  User name: Administrator"; echo "  Password:  $(cat $P 2>/dev/null || echo '(made in another window)')"; echo; echo "  Keep this window open, and tell Claude: it is running."; echo
