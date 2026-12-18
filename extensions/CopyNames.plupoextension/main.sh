#!/bin/sh
exec /usr/bin/osascript -l JavaScript -e '
ObjC.import("Foundation")
const data = $.NSFileHandle.fileHandleWithStandardInput.readDataToEndOfFile
const request = JSON.parse($.NSString.alloc.initWithDataEncoding(data, $.NSUTF8StringEncoding).js)
const text = request.items.map(i => i.name).join("\n")
JSON.stringify({status: "success", items: [{type: "text", text: text}]})
'
