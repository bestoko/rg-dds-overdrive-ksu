$ErrorActionPreference='Stop'
$PSNativeCommandUseErrorActionPreference=$true
Set-Location $PSScriptRoot
New-Item -ItemType Directory -Force out | Out-Null
$sdk=if($env:ANDROID_HOME){$env:ANDROID_HOME}else{(Resolve-Path '../../dds-sdk').Path}
$b="$sdk/build-tools/35.0.0"
$a="$sdk/platforms/android-36/android.jar"
javac -encoding UTF-8 --release 11 -cp $a -d out Panel.java
jar cf out/classes.jar -C out io
& "$b/d8.bat" --min-api 31 --lib $a --output out out/classes.jar
& "$b/aapt.exe" package -f -M AndroidManifest.xml -I $a -A assets -F out/base.apk
Push-Location out
try { & "$b/aapt.exe" add base.apk classes.dex } finally { Pop-Location }
& "$b/zipalign.exe" -f 4 out/base.apk out/aligned.apk
$k="$HOME/.android/rgdds-panel.jks"
if(!(Test-Path $k)){keytool -genkeypair -keystore $k -storepass android -keypass android -alias panel -keyalg RSA -dname CN=Toko -validity 10000}
& "$b/apksigner.bat" sign --ks $k --ks-pass pass:android --out ../module/panel.apk out/aligned.apk
& "$b/apksigner.bat" verify ../module/panel.apk

