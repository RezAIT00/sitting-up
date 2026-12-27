// Run CHECK's eye clearance test against the same exports as ?new=1.
// This redirect applies only inside this process. Shared files stay untouched.
import path from "node:path"
import {fileURLToPath} from "node:url"
import fs from "node:fs"
const dir = fileURLToPath(new URL("../../game/assets/rooms/", import.meta.url))
const baked = path.join(dir, "index.json"), fresh = path.join(dir, "index_new.json")
const original = fs.readFileSync
const bytes = original(fresh)
const rooms = JSON.parse(bytes)
for (const room of ["closet", "bath", "sewing", "landing", "nana"]) {
    const name = (rooms.rooms || rooms)[room]?.file
    if (!name || !fs.existsSync(path.join(dir, name))) throw Error("Missing " + room)
    console.log(room, name, fs.statSync(path.join(dir, name)).mtime.toISOString())
}
fs.readFileSync = function(file, ...args) {
    if (typeof file === "string" && path.resolve(file) === baked)
        return args[0] ? bytes.toString("utf8") : bytes
    return original.call(this, file, ...args)
}
await import("../../tools/robot/head.mjs")

