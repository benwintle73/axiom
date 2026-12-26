// node lock.mjs MERCER_FOLDER : locks Unreal's index files (without them the big ones cannot be read). The code comes from the file named in CODE_FILE and is written nowhere
import fs from 'fs'; import path from 'path'; import { seal } from '../app/lock.js';
const M = process.argv[2], code = fs.readFileSync(process.env.CODE_FILE || '', 'utf8').replace(/\s/g, ''); if (code.length < 4) throw new Error('no code'); const D = 'picture/Street/Content/Paks', f = fs.readdirSync(path.join(M, D)).filter(f => /\.(utoc|pak)$/.test(f)), big = f.filter(x => fs.statSync(path.join(M, D, x)).size > 1.5e9);
if (!f.length || big.length) throw new Error(big.length ? 'too big to lock whole: ' + big : 'nothing to lock'); await seal(M, f.map(x => D + '/' + x), code); console.log('locked', f.length, 'files');
