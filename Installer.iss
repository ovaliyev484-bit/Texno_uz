[Setup]
AppName=Malika AI
AppVersion=1.0
AppPublisher=Teacher Texno
AppPublisherURL=https://t.me/teacher_texno
DefaultDirName={autopf}\Malika AI
DefaultGroupName=Malika AI
DisableProgramGroupPage=yes
OutputBaseFilename=Malika_AI_Setup
SetupIconFile=static\Avatar.ico
Compression=lzma
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=admin
ArchitecturesInstallIn64BitMode=x64

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked
Name: "autostart"; Description: "Windows ishga tushganda Malika AI ni avtomatik ishga tushirish"; GroupDescription: "Avtostart"

[Files]
Source: "dist\Malika\Malika.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "dist\Malika\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Malika AI"; Filename: "{app}\Malika.exe"
Name: "{autodesktop}\Malika AI"; Filename: "{app}\Malika.exe"; Tasks: desktopicon
Name: "{userstartup}\Malika AI"; Filename: "{app}\Malika.exe"; Tasks: autostart

[Run]
Filename: "{app}\Malika.exe"; Description: "{cm:LaunchProgram,Malika AI}"; Flags: nowait postinstall skipifsilent
