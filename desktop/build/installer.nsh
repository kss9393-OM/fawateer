; يسمح لجدار حماية وندوز باستقبال اتصال المزامنة من الهاتف (المنفذ 47821)
!macro customInstall
  nsExec::Exec 'netsh advfirewall firewall delete rule name="Fawateer Sync"'
  nsExec::Exec 'netsh advfirewall firewall add rule name="Fawateer Sync" dir=in action=allow protocol=TCP localport=47821 profile=any'
!macroend
!macro customUnInstall
  nsExec::Exec 'netsh advfirewall firewall delete rule name="Fawateer Sync"'
!macroend
