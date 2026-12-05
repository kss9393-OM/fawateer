; مثبّت فواتيري (يُبنى على لينكس بـ makensis دون wine). على وندوز يُستخدم electron-builder مباشرة.
Unicode true
ManifestDPIAware true
SetCompressor /SOLID lzma
!include "MUI2.nsh"
!include "x64.nsh"
!define APPNAME "Fawateer"
!define APPDISPLAY "فواتيري"
!ifndef VERSION
  !define VERSION "1.3.0"
!endif
!define UNINSTKEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\Fawateer"
Name "${APPDISPLAY}"
OutFile "${OUTFILE}"
InstallDir "$PROGRAMFILES64\Fawateer"
InstallDirRegKey HKLM "Software\Fawateer" "InstallDir"
RequestExecutionLevel admin
VIProductVersion "${VERSION}.0"
VIAddVersionKey "ProductName" "Fawateer"
VIAddVersionKey "FileDescription" "Fawateer Setup"
VIAddVersionKey "FileVersion" "${VERSION}"
VIAddVersionKey "CompanyName" "Fawateer"
VIAddVersionKey "LegalCopyright" "Fawateer"
!define MUI_ICON "icon.ico"
!define MUI_UNICON "icon.ico"
!define MUI_ABORTWARNING
!define MUI_FINISHPAGE_RUN "$INSTDIR\Fawateer.exe"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "Arabic"
!insertmacro MUI_LANGUAGE "English"

Function .onInit
  ${IfNot} ${RunningX64}
    MessageBox MB_ICONSTOP "يتطلب البرنامج نسخة وندوز 64-بت."
    Abort
  ${EndIf}
  SetRegView 64
  nsExec::Exec 'taskkill /F /IM Fawateer.exe'
FunctionEnd

Section "Install"
  SetShellVarContext all
  SetOutPath "$INSTDIR"
  File /r "${SRCDIR}\*.*"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  CreateShortcut "$DESKTOP\${APPDISPLAY}.lnk" "$INSTDIR\Fawateer.exe"
  CreateDirectory "$SMPROGRAMS\${APPDISPLAY}"
  CreateShortcut "$SMPROGRAMS\${APPDISPLAY}\${APPDISPLAY}.lnk" "$INSTDIR\Fawateer.exe"
  CreateShortcut "$SMPROGRAMS\${APPDISPLAY}\إزالة ${APPDISPLAY}.lnk" "$INSTDIR\Uninstall.exe"
  WriteRegStr HKLM "Software\Fawateer" "InstallDir" "$INSTDIR"
  WriteRegStr HKLM "${UNINSTKEY}" "DisplayName" "${APPDISPLAY}"
  WriteRegStr HKLM "${UNINSTKEY}" "DisplayVersion" "${VERSION}"
  WriteRegStr HKLM "${UNINSTKEY}" "Publisher" "Fawateer"
  WriteRegStr HKLM "${UNINSTKEY}" "DisplayIcon" "$INSTDIR\Fawateer.exe"
  WriteRegStr HKLM "${UNINSTKEY}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
  WriteRegStr HKLM "${UNINSTKEY}" "InstallLocation" "$INSTDIR"
  WriteRegDWORD HKLM "${UNINSTKEY}" "NoModify" 1
  WriteRegDWORD HKLM "${UNINSTKEY}" "NoRepair" 1
  ; جدار الحماية: السماح للهاتف بالاتصال بخادم المزامنة (المنفذ 47821)
  nsExec::Exec 'netsh advfirewall firewall delete rule name="Fawateer Sync"'
  nsExec::Exec 'netsh advfirewall firewall add rule name="Fawateer Sync" dir=in action=allow protocol=TCP localport=47821 profile=any'
SectionEnd

Section "Uninstall"
  SetShellVarContext all
  SetRegView 64
  nsExec::Exec 'taskkill /F /IM Fawateer.exe'
  nsExec::Exec 'netsh advfirewall firewall delete rule name="Fawateer Sync"'
  Delete "$DESKTOP\${APPDISPLAY}.lnk"
  RMDir /r "$SMPROGRAMS\${APPDISPLAY}"
  RMDir /r "$INSTDIR"
  DeleteRegKey HKLM "${UNINSTKEY}"
  DeleteRegKey HKLM "Software\Fawateer"
SectionEnd
