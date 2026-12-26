// Which chapter is being written out, and where to. CHAPTER=0 node tools/shot.mjs tools/unreal/export.mjs --chapter 0 --q high; without CHAPTER it is chapter 1, in the folder it always had
const BASE = '/tmp/claude-0/s/231039325608/scratchpad/';
export const CH = +(process.env.CHAPTER ?? 1), D = process.env.UE_DIR || BASE + (CH === 1 ? 'unreal/' : `ue${CH}/`), LIB = process.env.UE_LIB || BASE + 'unreal/npm/package/examples/jsm/exporters/GLTFExporter.js';
