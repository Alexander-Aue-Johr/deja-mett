import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';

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

test('all referenced source models and all delivered recipes are actually used', () => {
  const usedRecipes = new Set(registry.assignments.map(value => value.recipe_id).filter(Boolean));
  assert.deepEqual([...usedRecipes].sort(), [...recipes.keys()].sort(), 'No unused recipe inventory');
  const usedAssets = new Set(registry.recipes.flatMap(value => value.components.flatMap(component => component.asset_id ? [component.asset_id] : [])));
  assert.deepEqual([...usedAssets].sort(), [...assets.keys()].sort(), 'No unnecessary model downloads');
});

test('existing nineteen animal illustrations remain the registered source models for their own classes', () => {
  const expected = {
    A4100:'sheep', A4200:'goat', A3100:'pig', A6710:'bee', A2500:'highlandcow',
    A2510:'calf', A2300F:'holsteincow', A5210:'duck', A5220:'goose', A5310:'quail',
    A5130:'chick', A5120:'rooster', A6210:'doe', A3200:'boar', A6122:'rat',
    A1100:'quaternius-horse', A2300:'quaternius-cow', A6220:'quaternius-llama', A6320:'quaternius-pug',
  };
  for (const [code, asset] of Object.entries(expected)) {
    assert.deepEqual(ids(animal(code)), [asset], code);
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
    assert.equal(row(animal(code)).kind, 'representative');
    assert.match(row(animal(code)).note.en, /not chick age|not poult age/);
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
  assert.equal(waters.length,2);
  assert.equal(waters.filter(value => value.material?.color === '#69513a').length,1);
  assert.equal(waters.filter(value => !value.material?.color).length,1);
  const brown = waters.find(value => value.material?.color === '#69513a');
  const blue = waters.find(value => !value.material?.color);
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
  assert.ok(ids('jrc:W127').includes('water'));
});

test('CAPRI code collisions preserve independent animal, activity, product and input meanings', () => {
  assert.ok(ids('capri:regio_row:MILK').includes('milk'));
  assert.ok(!ids('capri:regio_row:MILK').includes('holsteincow'));
  assert.ok(ids('capri:spel_activity:MILK').includes('holsteincow'));
  assert.ok(ids('capri:spel_activity:BEEF').includes('bull'));
  assert.ok(primitive('capri:database_item:BEEF','document'));
  assert.ok(ids('capri:regio_row:EGGS').includes('egg'));
  assert.ok(!ids('capri:regio_row:EGGS').includes('hen'));
  assert.ok(ids('capri:spel_activity:EGGS').includes('hen'));
  assert.ok(ids('capri:regio_row:SUGA').includes('beet'));
  assert.ok(!ids('capri:database_item:SUGA').includes('beet'));
  assert.ok(primitive('capri:database_item:SUGA','granules'));
  assert.ok(primitive('capri:database_item:IPHA','bottle'));
  assert.ok(!primitive('capri:input_allocation:IPHA','bottle'));
});

test('botanical illustrations distinguish crops, products and honest generic symbols', () => {
  for (const id of ['capri:regio_row:RICE','capri:spel_activity:PARI','capri:supply_activity:BARL','capri:database_item:SOYA']) {
    assert.ok(!ids(id).includes('wheat'), 'Wheat is not a different cereal or soybean');
    assert.equal(row(id).kind,'symbolic');
  }
  assert.equal(row('capri:supply_activity:SUGB').kind,'symbolic');
  assert.match(row('capri:supply_activity:SUGB').note.de,/keine botanisch genaue Zuckerrübe/);
  assert.ok(ids('capri:landuse:BLWO').includes('farm-oak'));
  assert.ok(!ids('capri:landuse:BLWO').includes('pine'));
  assert.ok(ids('capri:landuse:COWO').includes('pine'));
  assert.ok(!ids('capri:landuse:COWO').includes('farm-oak'));
  for (const id of ['capri:spel_activity:OVEG','capri:supply_activity:OVEG','capri:database_item:OVEG']) {
    assert.ok(!ids(id).includes('tomato'), 'Separately listed tomatoes are not the residual vegetable example');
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
