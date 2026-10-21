import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {taxonomyIndex} from '../web/js/taxonomy-model.js';
import {buildAtlas} from '../web/js/taxonomy-atlas-model.js';

const read = path => JSON.parse(fs.readFileSync(new URL('../' + path, import.meta.url), 'utf8'));
const taxonomies = read('data/taxonomies.json');
const registry = read('data/taxonomy_model_assignments.json');
const assets = new Map(read('data/taxonomy_model_assets.json').assets.map(asset => [asset.id, asset]));
const assignments = new Map(registry.assignments.map(row => [row.class_id, row]));
const recipes = new Map(registry.recipes.map(row => [row.id, row]));
const row = id => {
  const value = assignments.get(id);
  assert.ok(value, 'Explicit illustration decision for ' + id);
  return value;
};
const components = id => recipes.get(row(id).recipe_id)?.components || [];
const ids = id => components(id).flatMap(value => value.asset_id ? [value.asset_id] : []);
const primitive = (id, name) => components(id).some(value => value.primitive === name);
const banned = id => components(id).some(value => value.asset_id === 'red-cross' || value.primitive === 'cross');
const animal = code => 'eurostat:animals:' + code;

test('the three requested original schemes have exactly one explicit decision per node, including unused classes', () => {
  const scope = ['capri', 'jrc', 'eurostat_animals'];
  assert.deepEqual(registry.scope, scope);
  const nodes = scope.flatMap(scheme => taxonomies.schemes[scheme].nodes);
  assert.equal(assignments.size, registry.assignments.length, 'No duplicate class decisions');
  assert.deepEqual([...assignments.keys()].sort(), nodes.map(node => node.id).sort());
  for (const node of nodes) {
    const decision = row(node.id);
    assert.equal(decision.kind === 'structural', node.kind !== 'class', node.id);
    assert.ok(decision.note.de.trim() && decision.note.en.trim(), 'Bilingual reason for ' + node.id);
    assert.equal(decision.recipe_id === null, ['unavailable', 'structural'].includes(decision.kind), node.id);
  }
  for (const node of taxonomies.schemes.jrc_csp.nodes) assert.ok(!assignments.has(node.id), 'CSP is outside the requested model scope');
});

test('illustration decisions use complete original identities, including the unusual JRC codes', () => {
  assert.ok(row('jrc:012').recipe_id, 'Original organic-conversion code has a leading zero');
  assert.ok(row('jrc:A65X').recipe_id, 'Original group-housing code is retained');
  assert.equal(row('jrc:W14X').kind, 'structural', 'Unverified irrigation grouping is not promoted into a class');
  assert.ok(!assignments.has('jrc:O12'));
  assert.ok(!assignments.has('capri:MAIZ'));
  assert.ok(!assignments.has('A4100'));
});

test('all current recipes and new models are used while replaced source files retain their licence records', () => {
  const usedRecipes = new Set([...registry.assignments, ...registry.overview_assignments].map(value => value.recipe_id).filter(Boolean));
  assert.deepEqual([...usedRecipes].sort(), [...recipes.keys()].sort(), 'No unused recipe inventory');
  const usedAssets = new Set(registry.recipes.flatMap(value => value.components.flatMap(component => component.asset_id ? [component.asset_id] : [])));
  for (const id of usedAssets) assert.ok(assets.has(id), 'Known, attributed source model: ' + id);
  // Existing model files remain in the project after an explicitly requested replacement.
  // Their licence records must remain available even though the current views no longer use them.
  const retainedSourceCredits = ['apple','egg','grapes','orange','pear','tomato'];
  assert.deepEqual([...assets.keys()].filter(id => !usedAssets.has(id)).sort(), retainedSourceCredits, 'Only replaced existing source files remain unused');
  for (const id of ['heart','rice','wine','grapes-selected','tomato-selected','egg-selected','red-meat','poultry-meat','cereal-other','apple-selected','pear-selected','citrus-orange','citrus-lime','citrus-lemon','flowers','tobacco-cigarette','watercourse','umbrella','pond','farm-grass-plot']) {
    assert.ok(usedAssets.has(id), 'Every newly downloaded model serves a current view: ' + id);
  }
});

test('existing nineteen animal illustrations remain the registered source models for their own classes', () => {
  const expected = {
    A4100:'sheep', A4200:'goat', A3100:'pig', A6710:'bee', A2500:'highlandcow',
    A2510:'calf', A2300F:'holsteincow', A5210:'duck', A5220:'goose', A5310:'quail',
    A5130:'chick', A5120:'rooster', A6210:'doe', A3200:'boar', A6122:'rat',
    A1100:'quaternius-horse', A2300:'quaternius-cow', A6220:'quaternius-llama', A6320:'quaternius-pug',
  };
  for (const [code, asset] of Object.entries(expected)) {
    assert.deepEqual(ids(animal(code)), code === 'A2300F' ? [asset, 'milk'] : [asset], code);
    assert.equal(assets.get(asset)?.legacy, true, 'Preserved original record for ' + asset);
  }
});

test('broad animal groups remain explicitly representative and do not narrow class membership', () => {
  for (const code of ['A0000','A0010','A0011','A0020','A1000','A2000','A3000','A4000','A5000','A6200','A6220','A6300','A6400','A6600','A6700']) {
    assert.equal(row(animal(code)).kind, 'representative', code);
  }
  assert.deepEqual(ids(animal('A0020')), ['highlandcow','pig','sheep','goat']);
  assert.ok(!ids(animal('A0011')).includes('doe'), 'No automatic game inclusion in grazing livestock');
  assert.ok(!ids(animal('A0010X1000')).includes('quaternius-horse'), 'Excluded equids remain absent');
});

test('buffalo and equine hybrids never borrow biologically different species', () => {
  const forbidden = new Set(['highlandcow','holsteincow','quaternius-cow','bull','calf','quaternius-horse','donkey']);
  for (const code of ['A2400','A2410','A2410_ORG','A2420','A2421','A1220','A1230']) {
    for (const asset of ids(animal(code))) assert.ok(!forbidden.has(asset), code + ' cannot use ' + asset);
  }
  for (const asset of ids('capri:regio_row:BUFF')) assert.ok(!forbidden.has(asset));
});

test('male bovines, heifers, hens and breeding boars do not use contradictory sex or species models', () => {
  for (const code of ['A2100','A2120','A2130','A2140','A2140A']) {
    for (const wrong of ['quaternius-cow','holsteincow']) assert.ok(!ids(animal(code)).includes(wrong), code);
  }
  for (const code of ['A2200','A2220','A2230']) {
    assert.ok(!ids(animal(code)).includes('quaternius-cow'), 'Calved cow does not establish a heifer: ' + code);
  }
  for (const code of ['A5110','A5110O','A5110OH','A5110ONH']) {
    assert.ok(ids(animal(code)).includes('hen'));
    assert.ok(!ids(animal(code)).includes('rooster'));
    assert.ok(!ids(animal(code)).includes('chick'));
  }
  for (const classId of [animal('A3133'), 'capri:regio_row:BOAR']) assert.ok(!ids(classId).includes('boar'), 'Wild boar is not a domestic breeding boar');
});

test('young-animal illustrations keep actual species and qualify unmodelled age or production traits', () => {
  for (const [code, species] of [['A5211P','duck'],['A5221P','goose'],['A5231P','turkey']]) {
    assert.ok(ids(animal(code)).includes(species));
    assert.ok(!ids(animal(code)).includes('chick'), 'A chicken chick is not a different bird species');
    assert.equal(row(animal(code)).kind, 'symbolic', 'Poultry-meat addition is an explicit production symbol');
    assert.match(row(animal(code)).note.en, /not chick age|not poult age|not show chick age/);
  }
  assert.ok(ids(animal('A3110')).includes('piglet'));
  assert.ok(ids(animal('A4121')).includes('lamb'));
});

test('generic hamster, gerbil and spiny mouse models cannot specialise exact species', () => {
  for (const code of ['A6125','A6126']) assert.ok(!ids(animal(code)).includes('hamster'), code);
  assert.ok(!ids(animal('A6128')).includes('gerbil'));
  assert.ok(!ids(animal('A6121')).includes('mouse'), 'Cairo Spiny Mouse is not Mus musculus');
  assert.ok(!ids(animal('A6111')).includes('hare'), 'Hare is not a breeding rabbit');
  for (const code of ['A6410','A6420','A6432','A6433','A6440']) {
    assert.ok(!ids(animal(code)).includes('baboon'));
    assert.ok(!ids(animal(code)).includes('squirrel-monkey'));
  }
});

test('explicitly excluding classes omit the excluded animals', () => {
  assert.ok(!ids(animal('A6720')).includes('bee'));
  for (const wrong of ['hen','rooster','chick']) assert.ok(!ids(animal('A5000X5100')).includes(wrong));
  for (const wrong of ['hen','chick']) assert.ok(!ids(animal('A5000X5110O_5140')).includes(wrong));
  for (const wrong of ['ostrich','rabbit','hare','bee','aphid','cat','quaternius-pug']) assert.ok(!ids(animal('A6900A')).includes(wrong));
});

test('all unambiguous pesticide bans carry an upright visible prohibition sign', () => {
  for (const code of ['P21X','P211','P212','P213','P214','P215','P216','W11']) {
    const id = 'jrc:' + code;
    assert.ok(ids(id).includes('spray-bottle'), id);
    assert.ok(banned(id), id);
    for (const sign of components(id).filter(value => value.asset_id === 'red-cross')) {
      assert.ok(Math.abs(sign.rotation?.[0] - Math.PI / 2) < .00001, 'Source sign lies horizontal; upright rotation required');
      assert.equal(sign.rotation?.[2], 0, 'Another 45 degrees would turn the source X into a plus');
    }
  }
  assert.ok(primitive('jrc:P211','leaf'));
  assert.ok(ids('jrc:P213').includes('aphid'));
});

test('positive control and partial restrictions are not rendered as blanket chemical prohibitions', () => {
  for (const code of ['P11','P12','P3X','P31','P2X','P22','P23','P24','E112']) assert.equal(banned('jrc:' + code), false, code);
  assert.ok(ids('jrc:P11').includes('lacewing'));
  assert.ok(ids('jrc:P12').includes('farm-hoe'));
  for (const code of ['P2X','P22','P24']) assert.ok(primitive('jrc:' + code,'limit'));
  assert.ok(primitive('jrc:P23','clock'));
});

test('burning and conversion bans put the X on the prohibited action rather than on the protected vegetation', () => {
  for (const [id, actionName, vegetationId] of [['jrc:S24','flame','wheat'], ['jrc:G26','arrow','grass']]) {
    const values = components(id);
    const sign = values.find(value => value.asset_id === 'red-cross');
    const action = values.find(value => value.primitive === actionName);
    const vegetation = values.find(value => value.asset_id === vegetationId);
    const x = value => value.position?.[0] ?? 0;
    assert.ok(Math.abs(x(sign)-x(action)) < Math.abs(x(sign)-x(vegetation)), 'The source-viewer regression must not turn ' + id + ' into a vegetation ban');
  }
});

test('fertiliser bans, positive applications and manure processing remain different visual meanings', () => {
  for (const code of ['F11X','F111','F112','F113','F114','F115','F116','W12X','W121','W122','W123','W124','W125','W126']) {
    assert.ok(banned('jrc:' + code), code);
  }
  for (const code of ['F42X','F421','F422','F431','F432','F435','F436']) {
    assert.equal(banned('jrc:' + code), false, code);
    assert.ok(primitive('jrc:' + code,'check'), code);
  }
  for (const code of ['M1X','M11X','M114','M115','M13X','M133']) assert.ok(primitive('jrc:' + code,'tank'));
  for (const id of ['jrc:F113','jrc:F421','capri:database_item:MANN']) {
    for (const asset of ids(id)) assert.ok(!['pig','hen','sheep','highlandcow'].includes(asset), 'Dung origin is not livestock keeping');
  }
});

test('brown slurry and blue water can coexist without a global water-colour change', () => {
  const waters = components('jrc:W126').filter(value => value.asset_id === 'water');
  assert.equal(waters.length,1, 'Slurry keeps its own material model');
  assert.equal(waters.filter(value => value.material?.color === '#69513a').length,1);
  assert.equal(waters.filter(value => !value.material?.color).length,0);
  const brown = waters.find(value => value.material?.color === '#69513a');
  const blue = components('jrc:W126').find(value => value.asset_id === 'watercourse');
  assert.ok(blue && blue.placement === 'ground', 'The actual watercourse includes its original banks');
  const sign = components('jrc:W126').find(value => value.asset_id === 'red-cross');
  assert.ok(sign.scale < brown.scale, 'The prohibition must leave the slurry material recognisable');
  assert.ok(Math.abs(sign.position[0]-brown.position[0]) < Math.abs(sign.position[0]-blue.position[0]), 'The prohibition targets slurry, not the watercourse');
  assert.ok(components('jrc:F422').some(value => value.asset_id === 'water' && value.material?.color === '#69513a'));
  assert.ok(components('capri:database_item:WATR').every(value => !value.material?.color));
});

test('time limits and rule alternatives use qualified notes rather than invented copies of facts', () => {
  assert.equal(row('jrc:F213').recipe_id,row('jrc:F214').recipe_id);
  assert.equal(row('jrc:F216').recipe_id,row('jrc:F217').recipe_id);
  assert.doesNotMatch(recipes.get(row('jrc:F217').recipe_id).label.de,/6|24/, 'Shared illustration must not label 24 h as 6 h');
  assert.match(row('jrc:G29').note.de,/Alternativen/);
  assert.match(row('jrc:F211').note.de,/Alternativen/);
  for (const decision of registry.assignments) {
    assert.deepEqual(Object.keys(decision).sort(),['class_id','kind','note','recipe_id'], 'No duplicate rule/fact/quantity contracts');
  }
});

test('prohibitions, obligations and partial scope in grassland/water management stay distinguishable', () => {
  for (const code of ['G25','G26','W141','W171','S12','S24','A42','A561']) assert.ok(banned('jrc:' + code), code);
  for (const code of ['G21','G29','W133','W134','W174']) {
    assert.ok(primitive('jrc:' + code,'check'), code);
    assert.equal(banned('jrc:' + code),false, code);
  }
  for (const code of ['G12','G28','W142','W144','W172']) {
    assert.ok(primitive('jrc:' + code,'limit'), code);
    assert.equal(banned('jrc:' + code),false, code);
  }
  assert.equal(banned('jrc:A41'),false,'Pain avoidance during a permitted procedure is not a mutilation ban');
  assert.ok(ids('jrc:W127').includes('farm-fence'));
  assert.ok(ids('jrc:W127').includes('watercourse'));
});

test('CAPRI code collisions preserve independent animal, activity, product and input meanings', () => {
  assert.ok(ids('capri:regio_row:MILK').includes('milk'));
  assert.ok(!ids('capri:regio_row:MILK').includes('holsteincow'));
  assert.ok(ids('capri:spel_activity:MILK').includes('holsteincow'));
  assert.ok(ids('capri:spel_activity:BEEF').includes('bull'));
  assert.ok(ids('capri:database_item:BEEF').includes('red-meat'));
  assert.ok(ids('capri:regio_row:EGGS').includes('egg-selected'));
  assert.ok(!ids('capri:regio_row:EGGS').includes('hen'));
  assert.ok(ids('capri:spel_activity:EGGS').includes('hen'));
  assert.ok(ids('capri:regio_row:SUGA').includes('beet'));
  assert.ok(!ids('capri:database_item:SUGA').includes('beet'));
  assert.ok(primitive('capri:database_item:SUGA','granules'));
  assert.ok(primitive('capri:database_item:IPHA','bottle'));
  assert.ok(!primitive('capri:input_allocation:IPHA','bottle'));
});

test('botanical illustrations distinguish crops, products and honest generic symbols', () => {
  for (const id of ['capri:regio_row:RICE','capri:database_item:SOYA']) {
    assert.ok(!ids(id).includes('wheat'), 'Rice products and soybeans have their own explicit symbols');
    assert.equal(row(id).kind,'symbolic');
  }
  for (const id of ['capri:spel_activity:PARI','capri:supply_activity:BARL','capri:spel_activity:RYE','capri:spel_activity:OATS']) {
    assert.ok(ids(id).includes('wheat'), 'The user deliberately selected a generic cereal ear');
    assert.equal(row(id).kind, 'symbolic');
    assert.match(row(id).note.en, /stylised|cereal symbol/);
    assert.match(row(id).note.en, /not a botanical|not a botanically/);
  }
  assert.equal(row('capri:supply_activity:SUGB').kind,'symbolic');
  assert.match(row('capri:supply_activity:SUGB').note.de,/keine botanisch genaue Zuckerrübe/);
  assert.ok(ids('capri:landuse:BLWO').includes('farm-oak'));
  assert.ok(!ids('capri:landuse:BLWO').includes('pine'));
  assert.ok(ids('capri:landuse:COWO').includes('pine'));
  assert.ok(!ids('capri:landuse:COWO').includes('farm-oak'));
  for (const id of ['capri:spel_activity:OVEG','capri:supply_activity:OVEG','capri:database_item:OVEG']) {
    assert.ok(!ids(id).includes('tomato-selected'), 'Separately listed tomatoes are not the residual vegetable example');
    assert.ok(!ids(id).includes('vegetable-patch'), 'Mixed patch includes excluded tomatoes');
  }
});

test('CAPRI technical activity groups do not acquire meaning from code prefixes or their member lists', () => {
  for (const node of taxonomies.schemes.capri.nodes.filter(value => value.kind === 'class' && value.namespace === 'activity_group')) {
    assert.equal(row(node.id).kind,'symbolic');
    assert.deepEqual(ids(node.id),[],node.id);
    assert.ok(primitive(node.id,'document'),node.id);
    assert.match(row(node.id).note.de,/keine zusätzliche fachliche Klassenbedeutung/);
  }
});

test('rejected models are absent and corrected rabbit orientation remains an instance transform', () => {
  for (const asset of assets.values()) assert.doesNotMatch(asset.source_url,/irZjWFARyl/, 'Rejected Quaternius Bunny');
  assert.ok(!assets.has('newt'),'Rejected upright cartoon newt is not shipped');
  for (const recipe of registry.recipes) for (const component of recipe.components.filter(value => value.asset_id === 'rabbit')) {
    assert.ok(Math.abs(component.rotation?.[0] + Math.PI/2) < 1e-9, 'Original rabbit is Z-up; turn into Y-up without editing source bytes');
  }
});

const quantityCues = (id, type) => components(id).filter(component => component.primitive === type);
const solid = cues => cues.filter(cue => (cue.material?.opacity ?? 1) === 1).length;
const translucent = cues => cues.filter(cue => cue.material?.opacity > 0 && cue.material.opacity < 1).length;

test('piglet thresholds use the requested same source with distinct relative sizes and ten-kg weight units', () => {
  for (const [small, range] of [
    ['capri:regio_row:PIG1','capri:regio_row:PIG2'],
    [animal('A3110'),animal('A3131')],
  ]) {
    const smallPiglet = components(small).find(component => component.asset_id === 'piglet');
    const rangePiglet = components(range).find(component => component.asset_id === 'piglet');
    assert.ok(smallPiglet && rangePiglet);
    assert.ok(smallPiglet.scale < rangePiglet.scale);
    assert.equal(quantityCues(small,'weight').length,2);
    assert.equal(solid(quantityCues(small,'weight')),2);
    assert.equal(quantityCues(range,'weight').length,5);
    assert.equal(solid(quantityCues(range,'weight')),2);
    assert.equal(translucent(quantityCues(range,'weight')),3);
    assert.match(recipes.get(row(range).recipe_id).legend.de, /1 Gewicht = 10 kg/);
    assert.match(recipes.get(row(range).recipe_id).legend.de, /„Unter“, „über“ und „ab“/);
  }
  for (const [code, count, minimum] of [['A3132',5,5],['A3132X',8,5],['A3132Y',11,8],['A3132Z',11,11]]) {
    const cues=quantityCues(animal(code),'weight');
    assert.equal(cues.length,count,code);
    assert.equal(solid(cues),minimum,code);
    assert.equal(new Set(cues.map(cue=>JSON.stringify(cue.position))).size,count, 'Distinct icon positions: '+code);
    assert.ok(new Set(cues.map(cue=>cue.position[2])).size>1 || count<=5, 'Long quantities wrap into ground rows');
    assert.ok(cues.every(cue=>cue.placement==='surface'&&cue.position[1]===0), 'Quantities stand on the same surface rather than a vertical staircase');
  }
  assert.equal(quantityCues(animal('A3110_3130'),'weight').length,0,'A subgroup limit is not applied to the entire pig aggregate');
  assert.match(row(animal('A3110_3130')).note.en,/only to the piglet subgroup/);
});

test('year limits and ranges have one clock per year and explicit exclusive-boundary legends', () => {
  const limits = [
    [animal('A1110'),1,1], [animal('A1120'),3,1], [animal('A1130'),3,3],
    [animal('A2020'),2,1], [animal('A2120'),2,1], [animal('A2220'),2,1],
    [animal('A2030'),2,2], ['capri:regio_row:BUL2',2,1],
    ['capri:regio_row:H2SL',2,1], ['capri:regio_row:BUL3',2,2],
    ['jrc:R131',5,5], ['jrc:R132',5,5],
  ];
  for (const [id,total,min] of limits) {
    const cues=quantityCues(id,'clock');
    assert.equal(cues.length,total,id);assert.equal(solid(cues),min,id);
    assert.equal(translucent(cues),total-min,id);
    assert.match(recipes.get(row(id).recipe_id).legend.en,/1 clock = 1 year/);
    assert.match(recipes.get(row(id).recipe_id).legend.en,/exact meaning/);
  }
  // All actual numeric year labels are explicitly covered; quantities in an irrigation rate are not ages.
  for (const scheme of ['capri','eurostat_animals']) for (const node of taxonomies.schemes[scheme].nodes) {
    if (node.kind !== 'class' || !/\byears?\b/i.test(node.original_label || '')) continue;
    assert.ok(quantityCues(node.id,'clock').length, node.id);
    assert.ok(recipes.get(row(node.id).recipe_id).legend, node.id);
  }
  assert.equal(quantityCues('jrc:W142','clock').length,0);
  for (const code of ['A5211P','A5221P','A5231P']) assert.equal(quantityCues(animal(code),'clock').length,0,'No invented one-year age for a chick');
});

test('farrowing and breeding family motifs preserve existing and possible offspring as different meanings', () => {
  for (const id of ['capri:regio_row:GILT','capri:regio_row:SOW1']) {
    assert.equal(ids(id).filter(asset=>asset==='pig').length,1,id);
    assert.ok(ids(id).filter(asset=>asset==='piglet').length>=3,id);
    assert.match(row(id).note.en,/explicitly stated farrowing status/);
  }
  for (const id of ['capri:regio_row:BOAR','capri:spel_activity:PIGL','capri:supply_activity:SOWS',animal('A3133'),animal('A3120_3133')]) {
    assert.equal(ids(id).filter(asset=>asset==='pig').length,2,id);
    assert.ok(ids(id).filter(asset=>asset==='piglet').length>=3,id);
    assert.ok(components(id).filter(component=>component.asset_id==='heart').every(component=>component.motion==='rise'));
    assert.match(row(id).note.en,/possible offspring/);
    assert.ok(!ids(id).includes('boar'),'Domestic breeding boar is not a wild boar');
  }
  for (const id of ['capri:regio_row:SOWM','capri:regio_row:GILM',animal('A3120LA'),animal('A3120KA')]) assert.ok(!ids(id).includes('piglet'), id);
  const heifer='capri:regio_row:H3BR';
  assert.ok(ids(heifer).includes('heart')&&ids(heifer).includes('calf'));
  assert.equal(row(heifer).kind,'symbolic');
  assert.match(row(heifer).note.en,/does not assert that the heifer has already calved/);
});

test('meat production uses meat symbols without changing species or implying excluded production', () => {
  for (const id of ['capri:spel_activity:BEEF','capri:spel_activity:PORK','capri:spel_activity:MUTT','capri:database_item:BEEF','capri:database_item:PORK','capri:database_item:SGMT',animal('A2000D'),animal('A2010B'),animal('A4121P')]) {
    assert.ok(ids(id).includes('red-meat'),id);
    assert.ok(!ids(id).includes('poultry-meat'),id);
  }
  for (const [code,species] of [['A5140','hen'],['A5211P','duck'],['A5221P','goose'],['A5231P','turkey'],['A5130P','chick']]) {
    assert.ok(ids(animal(code)).includes(species),code);
    assert.ok(ids(animal(code)).includes('poultry-meat'),code);
    assert.ok(!ids(animal(code)).includes('red-meat'),code);
    assert.match(row(animal(code)).note.en,/not as a replacement species/);
  }
  for (const code of ['A2000E','A2010C','A2020C','A2030C','A2220C','A2230C','A5000X5110O_5140','A6300']) {
    assert.ok(!ids(animal(code)).some(id=>['red-meat','poultry-meat'].includes(id)),code);
  }
  assert.ok(ids(animal('A5130M')).includes('egg-selected'),'Mixed meat/laying breeds retain both production directions');
  for (const id of [animal('A2300F'),animal('A2300F_ORG'),'capri:regio_row:DCOW','capri:spel_activity:MILK','capri:supply_activity:DCOW','capri:supply_activity:SHGM',animal('A4110KC'),animal('A4210F')]) assert.ok(ids(id).includes('milk'),id);
});

test('selected plants and product replacements are consistent across all namespaces', () => {
  const replaced=new Set(['apple','pear','grapes','tomato','egg','orange']);
  for (const recipe of registry.recipes) for (const component of recipe.components) assert.ok(!replaced.has(component.asset_id),recipe.id);
  assert.deepEqual(ids('capri:regio_row:ORAN'),['citrus-orange'],'An orange class is not expanded into all citrus fruit');
  assert.deepEqual(ids('capri:regio_row:LEMN'),['citrus-lemon']);
  assert.deepEqual(new Set(ids('capri:regio_row:CITR')),new Set(['citrus-orange','citrus-lime','citrus-lemon']));
  assert.ok(ids('capri:regio_row:FLOW').includes('flowers'));
  assert.ok(ids('capri:regio_row:SUNF').includes('sunflower'),'Replacing generic flowers does not replace sunflower crops');
  assert.ok(ids('capri:regio_row:TOBA').includes('tobacco-cigarette'));
  assert.ok(primitive('capri:regio_row:TOBA','leaf'));
  assert.ok(ids('capri:regio_row:WINE').includes('wine'));
  assert.ok(ids('capri:regio_row:RICE').includes('rice'));
  assert.ok(ids('capri:database_item:RICE').includes('rice'));
  assert.ok(ids('capri:spel_activity:PARI').includes('farm-wet-plot'));
  assert.ok(ids('jrc:W16').includes('farm-wet-plot'));
  assert.ok(ids('jrc:W16').includes('wheat') && ids('jrc:W16').includes('water'));
  assert.ok(!primitive('jrc:W16','seed'),'Paddy-water management uses the same requested grain symbol as paddy cropping');
  assert.match(row('jrc:W16').note.en,/not a botanically exact rice plant/);
  for (const id of ['capri:spel_activity:OCER','capri:supply_activity:OCER','capri:database_item:OCER']) {
    assert.ok(ids(id).includes('cereal-other'));
    assert.match(row(id).note.en,/neither wheat membership/);
  }
});

test('farm plots replace flat board floors and self-grounded source scenes suppress only the artificial stand', () => {
  for (const recipe of registry.recipes) {
    assert.ok(!recipe.components.some(component=>['plot','soil'].includes(component.primitive)),recipe.id);
    assert.ok(recipe.components.filter(component=>component.placement==='ground').length<=1,recipe.id);
    for (const c of recipe.components.filter(component=>component.placement==='ground')) {
      assert.ok(c.asset_id,recipe.id);
      assert.ok(!c.material?.color,'Original farm/river/pond texture is preserved: '+recipe.id);
    }
  }
  for (const id of ['jrc:S1X','jrc:S11','jrc:S12','capri:landuse:ARAO']) {
    assert.ok(components(id).some(c=>c.asset_id==='farm-plot'&&c.placement==='ground'),id);
  }
  for (const id of ['jrc:G1X','jrc:G11','jrc:G12','jrc:G13X']) {
    assert.ok(components(id).some(c=>c.asset_id==='farm-grass-plot'&&c.placement==='ground'),id);
    assert.ok(ids(id).filter(id=>id==='grass').length>=3,id);
  }
  for (const id of ['jrc:L13X','jrc:L131','jrc:L132']) {
    assert.ok(components(id).some(c=>c.asset_id==='pond'&&c.placement==='ground'));
    assert.ok(!ids(id).some(id=>id.startsWith('farm-')));
  }
  assert.ok(components('capri:spel_activity:OCER').some(c=>c.asset_id==='farm-plot'&&c.placement==='ground'),'Wheat-field asset has stalks but no source floor');
  assert.equal(components('capri:spel_activity:OCER').find(c=>c.asset_id==='cereal-other').placement,'surface','The stalks stand on the separate farm plot and are not themselves ground');
});

test('watercourse and cover motifs preserve material context, exceptions and seasonal differences', () => {
  for (const id of ['jrc:W11','jrc:W121','jrc:W126','jrc:W127','jrc:W133','jrc:L125','jrc:L126']) {
    assert.ok(ids(id).includes('watercourse'),id);
    assert.ok(components(id).some(c=>c.asset_id==='watercourse'&&c.placement==='ground'),id);
  }
  for (const id of ['jrc:P21X','jrc:P22','jrc:P24','jrc:F11X','jrc:F14']) assert.ok(!ids(id).includes('watercourse'),'Outside-watercourse context is not turned into a stream: '+id);
  for (const id of ['jrc:S2X','jrc:S23X','jrc:S231','jrc:S232','jrc:S25']) {
    assert.ok(ids(id).includes('umbrella')&&ids(id).includes('farm-grass-plot'));
    assert.ok(ids(id).filter(id=>id==='grass').length>=3);
    assert.match(row(id).note.en,/not agricultural equipment/);
  }
  assert.ok(primitive('jrc:S231','sun'));
  assert.ok(!primitive('jrc:S231','snow'));
  assert.ok(primitive('jrc:S232','snow'));
  assert.ok(!primitive('jrc:S232','sun'));
  for (const id of ['jrc:S21X','jrc:S211']) {
    assert.ok(ids(id).includes('farm-plot'));
    assert.ok(!ids(id).includes('grass')&&!ids(id).includes('umbrella'),'Mulch residues are not a living cover crop');
    assert.ok(primitive(id,'leaf'));
    assert.match(row(id).note.en,/No living cover-crop stand/);
  }
});

test('every actual overview panel has exactly one separate representative motif without new taxonomy classes', () => {
  const overview=registry.overview_assignments;
  const actual=[];
  for (const scheme of registry.scope) {
    const atlas=buildAtlas(taxonomyIndex(taxonomies,scheme));
    for (const panel of atlas.panels) actual.push(scheme+'|'+panel.id);
  }
  assert.equal(overview.length,31);
  assert.deepEqual(overview.map(row=>row.scheme+'|'+row.panel_id).sort(),actual.sort());
  for (const item of overview) {
    assert.ok(recipes.has(item.recipe_id));
    assert.ok(item.note.de&&item.note.en);
    assert.ok(!registry.assignments.some(row=>row.recipe_id===item.recipe_id),'Overview is not a class assignment');
    assert.ok(!item.scheme.includes('csp'));
  }
  const overviewComponents = id => recipes.get(overview.find(row=>row.panel_id===id).recipe_id).components;
  const manure=overviewComponents('jrc:MX');
  assert.ok(manure.some(c=>c.asset_id==='poop'));
  assert.ok(manure.some(c=>c.asset_id==='water'&&c.material?.color==='#69513a'));
  for (const id of ['jrc:ZX','eurostat:animals:view:other']) {
    const animals=overviewComponents(id).map(c=>c.asset_id).filter(Boolean);
    assert.ok(animals.includes('doe'));
    assert.ok(animals.length>=4);
  }
});

test('chosen source orientations keep grapes hanging and steaks resting on their broad side', () => {
  for (const recipe of registry.recipes) for (const c of recipe.components) {
    if (c.asset_id==='grapes-selected') assert.deepEqual(c.rotation,[-Math.PI/2,0,0],recipe.id);
    if (c.asset_id==='red-meat') assert.deepEqual(c.rotation,[0,0,Math.PI/2],recipe.id);
  }
});


test('quantity, family, dairy and meadow stand parts have explicit surface placement without grounding floating symbols', () => {
  for (const recipe of registry.recipes) {
    if (recipe.id.startsWith('quantity-')) for (const component of recipe.components) {
      if (component.asset_id && component.placement !== 'ground' || ['clock','weight'].includes(component.primitive)) {
        assert.equal(component.placement, 'surface', recipe.id);
        assert.equal(component.position[1], 0, recipe.id);
      }
    }
    for (const c of recipe.components.filter(c=>c.motion==='rise')) {
      assert.equal(c.placement, undefined, 'Rising hearts keep their deliberate floating animation');
    }
  }
  for (const id of ['capri:regio_row:GILT','capri:regio_row:H3BR',animal('A3133'),animal('A2300F'),'capri:supply_activity:SHGM',animal('A4210F')]) {
    for (const c of components(id).filter(c=>c.asset_id&&c.asset_id!=='heart')) assert.equal(c.placement,'surface',id);
  }
  for (const id of ['jrc:G1X','jrc:G11','jrc:G12','jrc:G13X','jrc:S231','jrc:S232','jrc:S14']) {
    for (const c of components(id).filter(c=>['sheep','grass','farm-hoe'].includes(c.asset_id))) assert.equal(c.placement,'surface',id);
  }
  for (const id of ['jrc:S21X','jrc:S211']) for (const c of components(id).filter(c=>c.primitive==='leaf')) {
    assert.equal(c.placement,'surface');
    assert.equal(c.rotation[1],0,'Leaf rotation stays in the horizontal plane');
  }
  for (const c of components('jrc:S232').filter(c=>['umbrella'].includes(c.asset_id)||['snow'].includes(c.primitive))) assert.equal(c.placement,undefined);
});
