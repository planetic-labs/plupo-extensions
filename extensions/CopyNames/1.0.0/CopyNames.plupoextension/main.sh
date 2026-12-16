#!/bin/sh
exec /usr/bin/osascript -l JavaScript -e '
ObjC.import("Foundation")
const data = $.NSFileHandle.fileHandleWithStandardInput.readDataToEndOfFile
const request = JSON.parse($.NSString.alloc.initWithDataEncoding(data, $.NSUTF8StringEncoding).js)
const app = Application.currentApplication()
app.includeStandardAdditions = true
app.setTheClipboardTo(request.items.map(i => i.path.split("/").pop()).join("\\n"))
JSON.stringify({status: "success", items: []})
'
