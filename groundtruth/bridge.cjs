// Run only with the reviewed TEMPU checkout. No desktop or agent services.
const fs = require("node:fs"), path = require("node:path");
const [, , root, dir] = process.argv;
const {blank, applyPlan, valid} = require(path.resolve(root, "Web/song.js"));
const midi = require(path.resolve(root, "Web/midi.js"));
const plan = JSON.parse(fs.readFileSync(path.join(dir,"plan.json"),"utf8"));
const song = applyPlan(blank(),plan,null);
valid(song);
const bytes = Buffer.from(midi(song));
fs.writeFileSync(path.join(dir,"notes.mid"),bytes);
fs.writeFileSync(path.join(dir,"session.json"),JSON.stringify(song));
const same = {};
for (const [key,value] of Object.entries({mute:true,solo:true,reverse:true,gain:0,
    volume:[[0,0]],clips:[[0,song.bars*4,0,0,0,0]], rate:2})) {
  const edited = applyPlan(song,{message:"probe",edits:[{track:1,[key]:value}]},null);
  valid(edited);
  same[key] = bytes.equals(Buffer.from(midi(edited)));
}
fs.writeFileSync(path.join(dir,"unchanged.json"),JSON.stringify(same));
