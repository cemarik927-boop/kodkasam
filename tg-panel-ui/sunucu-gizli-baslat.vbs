Set shell = CreateObject("WScript.Shell")
If WScript.Arguments.Count < 2 Then WScript.Quit 1
pythonExe = WScript.Arguments(0)
serverFile = WScript.Arguments(1)
command = Chr(34) & pythonExe & Chr(34) & " " & Chr(34) & serverFile & Chr(34)
shell.Run command, 0, False
